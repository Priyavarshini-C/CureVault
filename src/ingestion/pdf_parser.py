import os
from pathlib import Path
from typing import List, Dict, Any
import pypdf

def extract_pdf_pages(file_path: str) -> List[Dict[str, Any]]:
    """
    Extracts text page-by-page from a PDF file.
    
    Args:
        file_path (str): Path to the PDF file.
        
    Returns:
        List[Dict[str, Any]]: A list of dictionaries containing text and page metadata:
            {
                "text": str,
                "page": int, (1-indexed)
                "file_name": str,
                "file_path": str
            }
    """
    path_obj = Path(file_path)
    if not path_obj.exists():
        raise FileNotFoundError(f"PDF file not found at: {file_path}")
        
    pages_data = []
    
    try:
        with open(path_obj, "rb") as f:
            reader = pypdf.PdfReader(f)
            num_pages = len(reader.pages)
            
            for page_idx in range(num_pages):
                page = reader.pages[page_idx]
                text = page.extract_text() or ""
                # Basic cleaning of whitespace
                text = "\n".join([line.strip() for line in text.splitlines() if line.strip()])
                
                pages_data.append({
                    "text": text,
                    "page": page_idx + 1,  # 1-indexed for reader display
                    "file_name": path_obj.name,
                    "file_path": str(path_obj.resolve())
                })
    except Exception as e:
        print(f"Error parsing PDF {file_path}: {e}")
        # Return empty list on failure instead of crashing the pipeline
        
    return pages_data
