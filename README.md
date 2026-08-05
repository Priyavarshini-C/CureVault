# 🛡️ CureVault - Offline, Privacy-First AI Search Engine & Document Intelligence

CureVault is a 100% offline, privacy-first, air-gapped AI Search Engine and Document Intelligence tool designed for medical clinics and law firms. It indexes, parses, chunks, and answers natural language questions using local vector embeddings and local LLM execution. 

No external internet connection, no external API keys, and no data leaks.

---

## 🚀 Key Features

*   **100% Offline RAG:** All data indexing, vector database persistence, and text generation happen completely on your local machine.
*   **Structured PDF Ingestion:** Page-by-page PDF text extraction retaining metadata (document name, page number, file path) for absolute auditability.
*   **Local Vector Storage:** Uses SQLite-backed ChromaDB persistence with local HuggingFace embeddings (`sentence-transformers/all-MiniLM-L6-v2`).
*   **Tiered LLM Fallbacks:**
    1.  **Ollama (Primary):** Connects to a local Ollama instance (running `llama3.2` or `mistral`).
    2.  **Transformers (Secondary Fallback):** Auto-runs a local HuggingFace pipeline (`google/flan-t5-small`) if Ollama is unreachable.
    3.  **Extractive Heuristic (Tertiary Fallback):** Keyword-based extraction to guarantee system functionality even on low-spec air-gapped hardware.
*   **Dual-Column Fact Verification UI:** A sleek Streamlit dashboard that pairs the query console with a page-by-page document verification viewer.
*   **FastAPI REST Engine:** High-performance FastAPI server managing health status, document uploads, and conversational retrieval-augmented querying.

---

## 📁 Repository Structure

```text
curevault/
├── README.md
├── requirements.txt
├── config.py
├── generate_mock_data.py    # Generates realistic clinical and legal mock PDFs
├── data/
│   ├── raw_pdfs/             # Mock PDF storage directory
│   └── chroma_db/            # Local SQLite-backed ChromaDB vectors directory
├── src/
│   ├── __init__.py
│   ├── ingestion/
│   │   ├── __init__.py
│   │   ├── pdf_parser.py     # PDF parsing & text extraction
│   │   └── chunker.py        # Recursive text chunking with metadata
│   ├── rag_engine/
│   │   ├── __init__.py
│   │   ├── vector_store.py   # Local embeddings & database operations
│   │   └── pipeline.py       # Retrieval and local RAG fallback engine
│   └── api/
│       ├── __init__.py
│       └── app.py            # FastAPI REST backend service
├── ui/
│   └── main_dashboard.py     # Streamlit split-screen frontend interface
└── tests/
    └── test_pipeline.py      # Pytest automated sanity tests
```

---

## 🛠️ Setup & Installation

### 1. Install System Dependencies
Ensure you have Python 3.10+ installed on your local machine.

```bash
# Install the python packages
pip install -r requirements.txt
```

### 2. Optional: Install Ollama (For Llama3.2/Mistral)
If you want the highest quality generation, download and run [Ollama](https://ollama.com/) locally:
```bash
# Pull the target models
ollama pull llama3.2
ollama pull mistral
```
*(If Ollama is not installed or running, the system will fall back to local HuggingFace Transformers or Keyword extraction automatically).*

---

## 🏃 Running the Application

### 1. Generate Mock PDFs
Build the realistic clinical lab reports, commercial leases, and health summaries to search:
```bash
python generate_mock_data.py
```

### 2. Launch FastAPI REST Backend
Start the uvicorn server:
```bash
uvicorn src.api.app:app --port 8000 --reload
```

### 3. Launch Streamlit UI
In a separate terminal, start the dashboard:
```bash
streamlit run ui/main_dashboard.py --server.port 8501
```
Open your browser to `http://localhost:8501`.

---

## 🧪 Running Automated Tests

Verify that parsing, chunking, database ingestion, and retrieval function correctly:
```bash
pytest tests/
```
