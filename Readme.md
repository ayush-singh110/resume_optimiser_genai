# 📄 Smart Resume Reviewer

An AI-powered Resume Optimization platform that analyzes resumes against a target job role and provides ATS-friendly recommendations using Retrieval-Augmented Generation (RAG), Large Language Models (LLMs), and semantic search. The application also integrates AWS cloud services to maintain version-controlled resume storage and analysis history.

---

## 🚀 Features

- 📄 Upload resumes in PDF format.
- 🤖 AI-powered resume analysis using Llama 3.1 via Groq.
- 🔍 Retrieval-Augmented Generation (RAG) for context-aware recommendations.
- 📊 Generates ATS compatibility score.
- 💡 Suggests missing keywords based on the target job role.
- ✍️ Provides section-wise improvement recommendations.
- 🔄 Rewrites weak resume bullet points into stronger, ATS-friendly versions.
- ☁️ Stores uploaded resume versions in Amazon S3.
- 🗂️ Maintains resume metadata and ATS history using Amazon DynamoDB.
- 📈 Supports version-controlled resume management for tracking improvements over time.

---

## 🏗️ Architecture

```text
                User
                  │
                  ▼
             Streamlit UI
                  │
                  ▼
         Upload Resume (PDF)
                  │
                  ▼
        Amazon S3 (Resume Storage)
                  │
                  ▼
            PDF Processing
                  │
                  ▼
      Recursive Text Chunking
                  │
                  ▼
      Nomic Embeddings (Ollama)
                  │
                  ▼
          FAISS Vector Store
                  │
                  ▼
     Retrieval-Augmented Generation
                  │
                  ▼
      Llama 3.1 (Groq API)
                  │
                  ▼
 ATS Score + Resume Suggestions
                  │
                  ▼
 Amazon DynamoDB (Metadata Storage)
```

---

## 🛠️ Tech Stack

### Frontend
- Streamlit

### Programming Language
- Python

### AI & LLM
- Groq API
- Llama 3.1 8B Instant
- LangChain

### Retrieval-Augmented Generation
- FAISS
- RecursiveCharacterTextSplitter
- Nomic Embeddings (Ollama)

### Document Processing
- PyPDFLoader

### Cloud Services
- Amazon S3
- Amazon DynamoDB
- AWS IAM

### Other Tools
- Boto3
- Python Dotenv

---

## ⚙️ How It Works

1. User uploads a resume in PDF format.
2. The resume is securely stored in Amazon S3.
3. A new version is automatically created for every uploaded resume.
4. The resume is processed using LangChain.
5. The document is split into semantic chunks.
6. Chunks are converted into vector embeddings using Nomic Embeddings.
7. FAISS retrieves the most relevant resume content.
8. Llama 3.1 analyzes the resume based on the target job role.
9. The application generates:
   - ATS Match Score
   - Missing Keywords
   - Resume Improvement Suggestions
   - Improved Resume Bullet Points
10. Resume metadata, including the S3 object key, ATS score, version, and upload timestamp, is stored in Amazon DynamoDB.

---

## ☁️ AWS Integration

### Amazon S3

Amazon S3 is used for persistent storage of uploaded resumes.

**Features**
- Secure cloud storage
- Version-controlled resume uploads
- Resume retrieval
- Highly durable storage

### Amazon DynamoDB

Amazon DynamoDB stores metadata for every uploaded resume.

Each record contains:

- User ID
- Resume Version
- Amazon S3 Object Key
- ATS Score
- Upload Timestamp

This enables:

- Resume version history
- ATS score tracking
- Historical analysis retrieval
- Resume comparison across versions

---

## 📂 Project Structure

```text
Resume-Reviewer/
│
├── app.py
├── requirements.txt
├── .env
├── README.md
└── assets/
```

---

## 📦 Installation

### Clone the repository

```bash
git clone https://github.com/your-username/resume-reviewer.git
```

### Navigate to the project directory

```bash
cd resume-reviewer
```

### Create a virtual environment

```bash
python -m venv venv
```

### Activate the environment

**Windows**

```bash
venv\Scripts\activate
```

**Linux/macOS**

```bash
source venv/bin/activate
```

### Install dependencies

```bash
pip install -r requirements.txt
```

---

## 🔑 Environment Variables

Create a `.env` file.

```env
OPENAI_API_KEY=your_groq_api_key

AWS_ACCESS_KEY_ID=your_access_key

AWS_SECRET_ACCESS_KEY=your_secret_key

AWS_DEFAULT_REGION=your_region

AWS_BUCKET_NAME=your_bucket_name
```

---

## ▶️ Run the Application

```bash
streamlit run app.py
```

---

## 📈 Future Enhancements


- Resume comparison across versions
- Job Description PDF upload
- Resume retrieval from previous versions
- Interactive ATS score dashboard
- Resume analytics dashboard

---

## 👨‍💻 Author

**Ayush Singh**

- LinkedIn: *(Add your LinkedIn profile)*
- GitHub: *(Add your GitHub profile)*

---

