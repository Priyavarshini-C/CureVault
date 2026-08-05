from typing import List, Dict, Any
from langchain_chroma import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_core.documents import Document
import config

# Global cache for embeddings and vector store to avoid reinitialization
_embeddings = None
_vector_store = None

def get_embeddings() -> HuggingFaceEmbeddings:
    """
    Initializes and returns the HuggingFace embeddings model locally.
    """
    global _embeddings
    if _embeddings is None:
        # Standard huggingface local embeddings
        _embeddings = HuggingFaceEmbeddings(
            model_name=config.EMBEDDING_MODEL_NAME,
            model_kwargs={'device': 'cpu'},  # default to cpu for max compatibility
            encode_kwargs={'normalize_embeddings': True}
        )
    return _embeddings

def get_vector_store() -> Chroma:
    """
    Initializes and returns the local Chroma DB instance.
    """
    global _vector_store
    if _vector_store is None:
        embeddings = get_embeddings()
        _vector_store = Chroma(
            collection_name=config.CHROMA_COLLECTION_NAME,
            embedding_function=embeddings,
            persist_directory=str(config.CHROMA_DB_DIR)
        )
    return _vector_store

def add_documents(documents: List[Document]) -> List[str]:
    """
    Adds a list of LangChain Document objects to ChromaDB.
    """
    if not documents:
        return []
    store = get_vector_store()
    ids = store.add_documents(documents)
    return ids

def list_indexed_documents() -> List[Dict[str, Any]]:
    """
    Queries ChromaDB to list all unique files that have been indexed,
    along with their page counts and total chunks.
    """
    store = get_vector_store()
    try:
        # Fetch all metadata from Chroma
        data = store.get(include=["metadatas"])
    except Exception as e:
        print(f"Error querying Chroma DB: {e}")
        return []
        
    metadatas = data.get("metadatas", [])
    if not metadatas:
        return []
        
    docs_dict = {}
    for meta in metadatas:
        if not meta:
            continue
        source = meta.get("source", "Unknown")
        page = meta.get("page", 1)
        file_path = meta.get("file_path", "")
        
        if source not in docs_dict:
            docs_dict[source] = {
                "file_name": source,
                "file_path": file_path,
                "chunks_count": 0,
                "pages": set()
            }
        docs_dict[source]["chunks_count"] += 1
        docs_dict[source]["pages"].add(page)
        
    result = []
    for source, info in docs_dict.items():
        result.append({
            "file_name": info["file_name"],
            "file_path": info["file_path"],
            "chunks_count": info["chunks_count"],
            "pages_count": len(info["pages"])
        })
    return result
