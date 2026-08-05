import requests
import json
import logging
from typing import Dict, Any, List
from transformers import pipeline
import config
from src.rag_engine.vector_store import get_vector_store

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("CureVault.Pipeline")

_hf_pipeline = None

def get_fallback_pipeline():
    """
    Loads and caches the HuggingFace fallback pipeline (Flan-T5-small).
    """
    global _hf_pipeline
    if _hf_pipeline is None:
        logger.info(f"Initializing fallback HuggingFace model: {config.FALLBACK_MODEL_NAME}")
        try:
            # Flan-T5 is a text2text-generation model ideal for structured QA
            _hf_pipeline = pipeline(
                "text2text-generation",
                model=config.FALLBACK_MODEL_NAME,
                max_length=256,
                temperature=0.1
            )
        except Exception as e:
            logger.error(f"Failed to load HuggingFace pipeline: {e}")
            raise e
    return _hf_pipeline

def query_ollama(prompt: str) -> str:
    """
    Queries local Ollama instance with fallback to secondary model.
    """
    url = f"{config.OLLAMA_API_URL}/api/generate"
    
    # Try preferred model first
    for model_name in [config.OLLAMA_MODEL, config.OLLAMA_FALLBACK_MODEL]:
        payload = {
            "model": model_name,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.1
            }
        }
        try:
            logger.info(f"Attempting to query Ollama model '{model_name}'...")
            response = requests.post(url, json=payload, timeout=8)
            if response.status_code == 200:
                result_json = response.json()
                return result_json.get("response", "").strip()
        except requests.exceptions.RequestException as e:
            logger.warning(f"Ollama connection/query failed for model {model_name}: {e}")
            
    raise ConnectionError("Ollama service is unreachable or models are not installed.")

def query_huggingface_fallback(context: str, query: str) -> str:
    """
    Runs inference using a local HuggingFace Flan-T5 model.
    """
    hf_pipe = get_fallback_pipeline()
    # Format instruction prompt for Flan-T5
    input_text = f"Answer the question using the context. Question: {query} Context: {context}"
    logger.info("Running HuggingFace fallback pipeline...")
    result = hf_pipe(input_text)
    return result[0]["generated_text"].strip()

def query_heuristic_fallback(chunks: List[Any], query_text: str) -> str:
    """
    Strict offline heuristic matching that acts as a tertiary fallback if
    both Ollama and HuggingFace models are offline or fail to load.
    """
    logger.info("Executing Heuristic fallback extractor...")
    query_lower = query_text.lower()
    
    # Standard medical/legal terminology keyword search
    matched_sentences = []
    
    for doc in chunks:
        content = doc.page_content
        sentences = content.split(". ")
        for sentence in sentences:
            # Check if keyword overlap exists
            words = [w.strip(",.?!()\"") for w in query_lower.split() if len(w) > 3]
            if any(word in sentence.lower() for word in words):
                source_citation = f" [Source: {doc.metadata.get('source', 'Unknown')}, Page {doc.metadata.get('page', 1)}]"
                matched_sentences.append(sentence.strip() + source_citation)
                
    if matched_sentences:
        answer = "Heuristic Extractive Answer:\n" + "\n".join(set(matched_sentences[:3]))
        return answer
        
    return "Information not found in local vault. (Offline Heuristic Heuristic mode could not locate direct matches)"

def search_and_answer(query_text: str) -> Dict[str, Any]:
    """
    Searches the persistent Chroma vector store and answers the query using RAG.
    
    Args:
        query_text (str): Query search text.
        
    Returns:
        Dict[str, Any]: Dict containing "answer", "sources" list, and metadata.
    """
    store = get_vector_store()
    
    # 1. Similarity Search (Retrieve top 3 chunks)
    try:
        docs = store.similarity_search(query_text, k=3)
    except Exception as e:
        logger.error(f"Error during similarity search: {e}")
        return {
            "answer": "System Error: Chroma database query failed.",
            "sources": []
        }
        
    if not docs:
        return {
            "answer": "Information not found in local vault.",
            "sources": []
        }
        
    # Format sources for frontend verification
    sources = []
    for doc in docs:
        sources.append({
            "file": doc.metadata.get("source", "Unknown"),
            "page": doc.metadata.get("page", 1),
            "text_snippet": doc.page_content,
            "file_path": doc.metadata.get("file_path", "")
        })
        
    # 2. Formulate RAG Prompt
    context_str = ""
    for idx, doc in enumerate(docs):
        context_str += f"[Source: {doc.metadata.get('source')}, Page: {doc.metadata.get('page')}]\n"
        context_str += f"{doc.page_content}\n\n"
        
    rag_prompt = (
        "Answer the question ONLY using the provided context. "
        "If the answer is not in the context, say 'Information not found in local vault.' "
        "Include page citations in your answer.\n\n"
        f"Context:\n{context_str}\n"
        f"Question: {query_text}\n"
        "Answer:"
    )
    
    # 3. Dynamic RAG execution pipeline
    execution_mode = "Ollama"
    try:
        answer = query_ollama(rag_prompt)
    except Exception as ollama_error:
        logger.warning(f"Ollama execution failed. Switching to HuggingFace fallback. Reason: {ollama_error}")
        execution_mode = "HuggingFace Local Pipeline"
        try:
            # Format clean context block
            flat_context = " ".join([doc.page_content for doc in docs])
            answer = query_huggingface_fallback(flat_context, query_text)
            
            # Append automatic citations
            citations = []
            for doc in docs:
                citations.append(f"[{doc.metadata.get('source')}, Page {doc.metadata.get('page')}]")
            answer += f"\n\n(Generated locally using HuggingFace. Citations: {', '.join(set(citations))})"
            
        except Exception as hf_error:
            logger.error(f"HuggingFace pipeline failed. Switching to Offline Heuristic Heuristic. Reason: {hf_error}")
            execution_mode = "Offline Heuristic Heuristic"
            answer = query_heuristic_fallback(docs, query_text)
            
    return {
        "answer": answer,
        "sources": sources,
        "execution_mode": execution_mode
    }
