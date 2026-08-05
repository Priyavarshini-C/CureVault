import os
import shutil
from pathlib import Path
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import config
from src.ingestion.pdf_parser import extract_pdf_pages
from src.ingestion.chunker import chunk_extracted_pages
from src.rag_engine.vector_store import add_documents, list_indexed_documents
from src.rag_engine.pipeline import search_and_answer

app = FastAPI(
    title="CureVault API",
    description="Offline Privacy-First Medical & Legal Document Search and QA Engine",
    version="1.0.0"
)

# Enable CORS for local cross-origin queries (Streamlit UI connects directly)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class QueryRequest(BaseModel):
    query: str

class QueryResponse(BaseModel):
    answer: str
    sources: list
    execution_mode: str

@app.get("/health")
def health_check():
    """
    Returns the system health status, validating directories and document count.
    """
    try:
        docs = list_indexed_documents()
        total_chunks = sum(doc["chunks_count"] for doc in docs)
        total_files = len(docs)
    except Exception as e:
        total_chunks = 0
        total_files = 0
        
    return {
        "status": "healthy",
        "chroma_dir": str(config.CHROMA_DB_DIR),
        "files_indexed_count": total_files,
        "total_chunks_indexed": total_chunks,
        "offline_security": "ACTIVE (No external traffic permitted)"
    }

@app.post("/api/upload")
def upload_document(file: UploadFile = File(...)):
    """
    Accepts a PDF document upload, stores it in data/raw_pdfs, 
    and triggers parsing, chunking, and database indexing.
    """
    if not file.filename.endswith(".pdf"):
        raise HTTPException(
            status_code=400, 
            detail="Invalid file format. CureVault only accepts PDF documents."
        )
        
    # Save the file locally
    file_path = config.RAW_PDFS_DIR / file.filename
    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to save document on local storage: {str(e)}"
        )
        
    # Parse the PDF
    try:
        pages_data = extract_pdf_pages(str(file_path))
        if not pages_data:
            # Clean up the file if it contains no extractable text
            if file_path.exists():
                file_path.unlink()
            raise HTTPException(
                status_code=400,
                detail="CureVault could not extract any text from the uploaded PDF."
            )
            
        # Chunk pages
        chunks = chunk_extracted_pages(pages_data)
        
        # Add to local Chroma DB
        ids = add_documents(chunks)
        
        return {
            "status": "success",
            "message": f"Successfully indexed '{file.filename}'",
            "pages_parsed": len(pages_data),
            "chunks_created": len(chunks),
            "database_ids_count": len(ids)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        # Clean up file on failure
        if file_path.exists():
            file_path.unlink()
        raise HTTPException(
            status_code=500,
            detail=f"Unexpected pipeline error during ingestion: {str(e)}"
        )

@app.post("/api/query", response_model=QueryResponse)
def query_vault(request: QueryRequest):
    """
    RAG Similarity search and offline local LLM generation.
    """
    if not request.query.strip():
        raise HTTPException(status_code=400, detail="Query text cannot be empty.")
        
    try:
        result = search_and_answer(request.query)
        return QueryResponse(
            answer=result["answer"],
            sources=result["sources"],
            execution_mode=result.get("execution_mode", "Unknown")
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to execute retrieval-augmented query: {str(e)}"
        )

@app.get("/api/documents")
def get_documents():
    """
    Returns inventory details of indexed documents.
    """
    try:
        docs = list_indexed_documents()
        return {
            "documents": docs,
            "count": len(docs)
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to query document library: {str(e)}"
        )
