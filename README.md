#  SecureDocs AI — OWASP-Based RAG Assistant

SecureDocs AI is a Retrieval-Augmented Generation (RAG) application designed to answer questions about web application and API security using official OWASP documentation.

Instead of relying exclusively on an LLM's pretrained knowledge, the application retrieves relevant information from a local document database and uses it to generate context-grounded answers with source references.

## Features

- **Document processing:** Extracts text from PDF and HTML documents.
- **Intelligent chunking:** Splits documents into overlapping text chunks while preserving metadata.
- **Semantic search:** Retrieves relevant passages using multilingual sentence embeddings.
- **Vector database:** Stores and searches document embeddings using ChromaDB.
- **AI-generated answers:** Uses Groq to generate answers based on retrieved context.
- **Source references:** Displays the documents and page numbers when available.
- **Multilingual support:** Handles questions in English and French.
- **Diagnostic mode:** Displays retrieved chunks and similarity distances.
- **Conversation history:** Keeps the conversation available during the current session.
- **Out-of-scope handling:** Refuses questions when the retrieved context is insufficient.

## Architecture

The application follows this RAG pipeline:

1. Document loading
2. Text extraction and preprocessing
3. Text chunking and metadata extraction
4. Embedding generation
5. Vector storage
6. Semantic retrieval (Top-K)
7. Prompt construction and context augmentation
8. LLM answer generation with source references

## Technologies

| Component | Technology |
|---|---|
| Programming language | Python |
| User interface | Streamlit |
| PDF extraction | PyMuPDF |
| HTML parsing | BeautifulSoup |
| Text chunking | LangChain Text Splitters |
| Embedding model | paraphrase-multilingual-MiniLM-L12-v2 |
| Vector database | ChromaDB |
| LLM API | Groq |
| Generation model | openai/gpt-oss-120b |

## Project Structure

```text
SecureDocs-RAG/
│
├── app.py
├── requirements.txt
├── README.md
├── .env                  # API credentials (not committed)
├── .gitignore
│
├── data/
│   ├── raw/              # Original OWASP documents
│   ├── processed/
│   └── chroma_db/        # Persistent vector database
│
├── src/
│   ├── loader.py
│   ├── chunker.py
│   ├── embeddings.py
│   ├── vector_store.py
│   └── generator.py
│
├── tests/
│   ├── __init__.py
│   └── test_rag.py
│
└── screenshots/
```

## Document Corpus

The knowledge base uses four official OWASP resources:

1. OWASP API Security Top 10 – 2019 (French PDF)
2. OWASP Authentication Cheat Sheet
3. OWASP REST Security Cheat Sheet
4. OWASP Password Storage Cheat Sheet

Original sources:

- https://api-security.owasp.org/editions/2019/fr/dist/owasp-api-security-top-10.pdf
- https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html
- https://cheatsheetseries.owasp.org/cheatsheets/REST_Security_Cheat_Sheet.html
- https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html

## Installation and Execution

### 1. Clone the repository

```bash
git clone https://github.com/aya-loghmari/SecureDocs-RAG.git
cd SecureDocs-RAG
```

### 2. Create and activate a virtual environment

Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-120b
```

Replace `your_groq_api_key` with your own API key.

### 5. Build the vector database

```powershell
python -m src.vector_store
```

This processes the documents and stores their embeddings in ChromaDB.

### 6. Launch the application

```powershell
streamlit run app.py
```

Open http://localhost:8501 in your browser.

## Evaluation

The project includes an initial evaluation suite covering:

| Test | Scenario | Expected behavior |
|---|---|---|
| T1 | Greeting | Friendly response without document retrieval |
| T2 | Password storage | Relevant answer with sources |
| T3 | REST API security (French) | Relevant answer in French |
| T4 | Authentication practices | Relevant answer with sources |
| T5 | Unrelated question | Refusal when context is insufficient |

Run the automated evaluation:

```powershell
python -m tests.test_rag
```

**Current evaluation result:** 4/4 automated tests passed. T1 was checked manually through the Streamlit interface.

## Security and Configuration

- API credentials are stored in environment variables.
- The `.env` file must never be committed to GitHub.
- The vector database is generated locally.
- Generated answers are constrained to the retrieved document context.

## Limitations

- Answer quality depends on the relevance and coverage of the document corpus.
- HTML sources do not currently provide page-number references.
- Retrieval and citation quality require further evaluation beyond the initial functional tests.
- The application requires an internet connection for Groq-based answer generation.

## Author

**Aya Loghmari**
