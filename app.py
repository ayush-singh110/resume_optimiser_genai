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
load_dotenv()


os.environ["LANGCHAIN_TRACING_V2"]="true"
api_key=os.getenv("OPENAI_API_KEY")

##llm
llm=ChatGroq(api_key=api_key,model="llama-3.1-8b-instant")
##Title
st.title("Resume Optimizer using RAG")
st.markdown("Developed by Ayush Singh")



uploaded_file=st.file_uploader("Upload your Resume",type=["pdf"])

if uploaded_file:
    with tempfile.NamedTemporaryFile(delete=False,suffix=".pdf") as temp_file:
        temp_file.write(uploaded_file.read())
        temp_file_path=temp_file.name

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
            st.markdown(response['answer'])