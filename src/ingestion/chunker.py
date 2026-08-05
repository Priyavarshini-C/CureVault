from typing import List, Dict, Any
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_core.documents import Document

def chunk_extracted_pages(
    pages_data: List[Dict[str, Any]], 
    chunk_size: int = 800, 
    chunk_overlap: int = 150
) -> List[Document]:
    """
    Chunks extracted page data into smaller, overlapping segments using 
    RecursiveCharacterTextSplitter, preserving source metadata.
    
    Args:
        pages_data (List[Dict[str, Any]]): Pages extracted from the parser.
        chunk_size (int): Max character count per chunk.
        chunk_overlap (int): Overlap size between chunks.
        
    Returns:
        List[Document]: List of LangChain Document objects ready for vector database ingestion.
    """
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", " ", ""]
    )
    
    documents = []
    
    for page in pages_data:
        text = page["text"]
        if not text.strip():
            continue
            
        chunks = splitter.split_text(text)
        for chunk in chunks:
            # Construct a LangChain Document with metadata
            doc = Document(
                page_content=chunk,
                metadata={
                    "source": page["file_name"],
                    "page": page["page"],
                    "file_path": page["file_path"]
                }
            )
            documents.append(doc)
            
    return documents
