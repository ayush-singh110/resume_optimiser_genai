import streamlit as st
import os
import tempfile
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import OllamaEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_classic.chains import create_retrieval_chain
from langchain_classic.chains.combine_documents import create_stuff_documents_chain
from langchain_core.prompts import ChatPromptTemplate
import boto3
from datetime import datetime
from boto3.dynamodb.conditions import Key
import re
load_dotenv()


os.environ["LANGCHAIN_TRACING_V2"]="true"
api_key=os.getenv("OPENAI_API_KEY")

aws_region = os.getenv("AWS_DEFAULT_REGION") or os.getenv("AWS_REGION") or "us-east-1"
aws_access_key_id = os.getenv("AWS_ACCESS_KEY_ID")
aws_secret_access_key = os.getenv("AWS_SECRET_ACCESS_KEY")
bucket_name = os.getenv("AWS_BUCKET_NAME")

session_kwargs = {"region_name": aws_region}
if aws_access_key_id and aws_secret_access_key:
    session_kwargs["aws_access_key_id"] = aws_access_key_id
    session_kwargs["aws_secret_access_key"] = aws_secret_access_key

session = boto3.Session(**session_kwargs)

# Create AWS clients
s3 = session.client("s3")
dynamodb = session.resource("dynamodb")
table = dynamodb.Table("resume_history")

##llm
llm=ChatGroq(api_key=api_key,model="llama-3.1-8b-instant")
##Title
st.title("Resume Optimizer using RAG")
st.markdown("Developed by Ayush Singh")



uploaded_file=st.file_uploader("Upload your Resume",type=["pdf"])


if uploaded_file:
    # Create S3 object key
    user_id = "guest"     # Later replace with logged-in user's ID
    response = table.query(
    KeyConditionExpression=Key("user_id").eq(user_id),
    ScanIndexForward=False,
    Limit=1
    )

    items = response["Items"]

    if items:
        version = int(items[0]["version"]) + 1
    else:
        version = 1          # Later fetch from RDS
    s3_key = f"users/{user_id}/resume_v{version}.pdf"

# Upload to S3
    uploaded_file.seek(0)

    s3.upload_fileobj(
        uploaded_file,
        bucket_name,
        s3_key
    )

    st.success("Resume uploaded to Amazon S3 successfully.")

# Download again from S3 for processing
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as temp_file:
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
        temp_file_path = temp_file.name
        temp_file.close()   # IMPORTANT

        s3.download_file(
            bucket_name,
            s3_key,
            temp_file_path
        )
        

        temp_file_path = temp_file.name

    docs=PyPDFLoader(temp_file_path).load()
    splittter=RecursiveCharacterTextSplitter(chunk_size=800,chunk_overlap=200)
    chunks=splittter.split_documents(docs)
    embeddings=OllamaEmbeddings(model="nomic-embed-text")
    vector_store=FAISS.from_documents(documents=chunks,embedding=embeddings)
    retriever=vector_store.as_retriever()
    role=st.text_input("Write the role")
    if not role:
        st.error("Please provide the role")
    else:
        template="""
        You are an expert resume reviewer and ATS optimization assistant.
        Use ONLY the retrieved resume context below to make suggestions.
        Do NOT invent skills, tools, or metrics.

        JOB ROLE:
        {input}

        TASK:
        1. Identify missing role-specific keywords
        2. Give section-wise improvement suggestions
        3. Rewrite weak resume bullets (before → after)
        4. Provide an ATS match score (0–100)

        CONTEXT:
        {context}
        """
        prompt=ChatPromptTemplate.from_messages(
            [
                ("system",template),
                ("human","{input}")
            ]
        )
        chain_doc=create_stuff_documents_chain(llm,prompt)
        chain=create_retrieval_chain(retriever,chain_doc)
        if st.button("Optimize Resume"):
            response=chain.invoke({"input":role})
            answer = response["answer"]

            st.markdown(answer)

            match = re.search(
                r"ATS\s*Match\s*Score\s*[:\-]?\s*(\d+)|ATS\s*Score\s*[:\-]?\s*(\d+)",
                answer,
                re.IGNORECASE
            )

            if match:
                ats_score = int(next(filter(None, match.groups())))
            else:
                ats_score = 0
            st.markdown(response['answer'])
            table.put_item(
                Item={
                    "user_id": user_id,
                    "version": version,
                    "s3_key": s3_key,
                    "ats_score": ats_score,
                    "uploaded_at": datetime.now().astimezone().isoformat()
                }
            )

            st.success("Metadata stored successfully in DynamoDB.")
            os.remove(temp_file_path)