import pytest
import os
from pathlib import Path
from langchain_core.documents import Document
from src.ingestion.pdf_parser import extract_pdf_pages
from src.ingestion.chunker import chunk_extracted_pages
from src.rag_engine.vector_store import get_vector_store, add_documents, list_indexed_documents
from src.rag_engine.pipeline import search_and_answer
import config

@pytest.fixture(scope="session", autouse=True)
def setup_dirs():
    """Ensure data dirs exist before running tests."""
    config.RAW_PDFS_DIR.mkdir(parents=True, exist_ok=True)
    config.CHROMA_DB_DIR.mkdir(parents=True, exist_ok=True)

def test_chunker_logic():
    """
    Tests that text chunking properly splits input sentences while preserving metadata.
    """
    mock_pages = [
        {
            "text": "This is a sentence that is repeated to fill up space. " * 20,
            "page": 1,
            "file_name": "test_doc.pdf",
            "file_path": "/mock/test_doc.pdf"
        }
    ]
    
    # Run chunker with small chunk size to guarantee splits
    chunks = chunk_extracted_pages(mock_pages, chunk_size=100, chunk_overlap=20)
    
    assert len(chunks) > 1
    for chunk in chunks:
        assert isinstance(chunk, Document)
        assert chunk.metadata["source"] == "test_doc.pdf"
        assert chunk.metadata["page"] == 1
        assert chunk.metadata["file_path"] == "/mock/test_doc.pdf"
        assert len(chunk.page_content) <= 120 # slightly over chunk_size due to separators, but within limits

def test_vector_store_and_search():
    """
    Tests vector store initialization, insertion, retrieval and listing.
    """
    test_docs = [
        Document(
            page_content="The primary medication for Jane Doe is Lisinopril for high blood pressure.",
            metadata={"source": "test_medical.pdf", "page": 1, "file_path": "/mock/test_medical.pdf"}
        ),
        Document(
            page_content="The security deposit for the medical clinic lease is fifteen thousand dollars.",
            metadata={"source": "test_lease.pdf", "page": 2, "file_path": "/mock/test_lease.pdf"}
        )
    ]
    
    # 1. Test Ingestion
    ids = add_documents(test_docs)
    assert len(ids) == len(test_docs)
    
    # 2. Test Listing documents
    indexed = list_indexed_documents()
    sources = [doc["file_name"] for doc in indexed]
    assert "test_medical.pdf" in sources
    assert "test_lease.pdf" in sources
    
    # 3. Test Search pipeline
    result = search_and_answer("What is the security deposit for the clinic lease?")
    assert "answer" in result
    assert len(result["sources"]) > 0
    
    # Verify citations are present
    citation_sources = [s["file"] for s in result["sources"]]
    assert "test_lease.pdf" in citation_sources
