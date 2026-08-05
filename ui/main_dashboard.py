import streamlit as st
import requests
import os
from pathlib import Path

# Set Page Config
st.set_page_config(
    page_title="CureVault | Offline Document Intelligence",
    layout="wide",
    initial_sidebar_state="expanded"
)

# API Base URL
API_URL = os.getenv("CUREVAULT_API_URL", "http://localhost:8000")

# Custom Styling (Teal & Navy Premium Dark/Glassmorphic Style)
st.markdown(
    """
    <style>
    /* Main App Layout */
    .stApp {
        background-color: #0d1117;
        color: #c9d1d9;
        font-family: 'Inter', sans-serif;
    }
    
    /* Title & Header */
    .main-header {
        font-family: 'Outfit', sans-serif;
        background: linear-gradient(135deg, #1f2937, #111827);
        border-radius: 12px;
        padding: 24px;
        border: 1px solid #374151;
        margin-bottom: 24px;
        box-shadow: 0 4px 20px rgba(0,0,0,0.4);
    }
    .main-title {
        color: #06b6d4;
        font-size: 2.5rem;
        font-weight: 700;
        margin: 0 0 8px 0;
        display: flex;
        align-items: center;
        gap: 12px;
    }
    .subtitle {
        color: #9ca3af;
        font-size: 1.1rem;
        margin: 0;
    }
    
    /* Badges & Status */
    .badge-container {
        display: flex;
        gap: 12px;
        align-items: center;
        margin-top: 12px;
    }
    .security-badge {
        background-color: rgba(16, 185, 129, 0.15);
        color: #10b981;
        border: 1px solid rgba(16, 185, 129, 0.3);
        padding: 6px 12px;
        border-radius: 20px;
        font-size: 0.85rem;
        font-weight: 600;
        display: inline-flex;
        align-items: center;
        gap: 6px;
    }
    .pulse-dot {
        height: 8px;
        width: 8px;
        background-color: #10b981;
        border-radius: 50%;
        display: inline-block;
        box-shadow: 0 0 8px #10b981;
        animation: pulse 1.8s infinite;
    }
    @keyframes pulse {
        0% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.7); }
        70% { transform: scale(1); box-shadow: 0 0 0 6px rgba(16, 185, 129, 0); }
        100% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(16, 185, 129, 0); }
    }
    
    /* Columns & Panels */
    .panel-card {
        background-color: #161b22;
        border: 1px solid #30363d;
        border-radius: 12px;
        padding: 20px;
        min-height: 550px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.25);
    }
    .panel-header {
        font-size: 1.3rem;
        font-weight: 600;
        color: #e6edf3;
        border-bottom: 2px solid #30363d;
        padding-bottom: 10px;
        margin-bottom: 15px;
    }
    
    /* Citations / Accordions */
    .citation-card {
        background-color: #0d1117;
        border: 1px solid #30363d;
        border-left: 4px solid #06b6d4;
        border-radius: 8px;
        padding: 12px;
        margin-top: 10px;
        cursor: pointer;
        transition: transform 0.2s, background-color 0.2s;
    }
    .citation-card:hover {
        transform: translateY(-2px);
        background-color: #161b22;
    }
    .citation-meta {
        font-size: 0.85rem;
        color: #8b949e;
        display: flex;
        justify-content: space-between;
        margin-bottom: 6px;
    }
    .citation-title {
        color: #58a6ff;
        font-weight: 600;
    }
    
    /* Chat history message bubble */
    .chat-bubble-user {
        background-color: #21262d;
        border: 1px solid #30363d;
        border-radius: 12px 12px 0 12px;
        padding: 12px 16px;
        margin-bottom: 12px;
        align-self: flex-end;
        max-width: 80%;
    }
    .chat-bubble-ai {
        background-color: #1f2937;
        border: 1px solid #374151;
        border-left: 4px solid #06b6d4;
        border-radius: 12px 12px 12px 0;
        padding: 16px;
        margin-bottom: 16px;
        max-width: 90%;
    }
    .source-btn {
        background-color: #238636;
        color: white;
        border: none;
        padding: 4px 8px;
        border-radius: 4px;
        font-size: 0.8rem;
        cursor: pointer;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# Header HTML
st.markdown(
    """
    <div class="main-header">
        <h1 class="main-title">🛡️ CureVault</h1>
        <p class="subtitle">Offline, Privacy-First AI Search Engine & Document Intelligence</p>
        <div class="badge-container">
            <div class="security-badge">
                <span class="pulse-dot"></span>
                Air-Gapped / Offline Security Status: ACTIVE
            </div>
            <div class="security-badge" style="background-color: rgba(54, 162, 235, 0.15); color: #36a2eb; border: 1px solid rgba(54, 162, 235, 0.3)">
                Local Vector Search: ONLINE
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True
)

# Initialize Session State
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "selected_source" not in st.session_state:
    st.session_state.selected_source = None
if "search_input_val" not in st.session_state:
    st.session_state.search_input_val = ""

# Fetch stats and files
def get_system_stats():
    try:
        r = requests.get(f"{API_URL}/health", timeout=3)
        if r.status_code == 200:
            return r.json()
    except Exception:
        pass
    return None

def get_documents_list():
    try:
        r = requests.get(f"{API_URL}/api/documents", timeout=3)
        if r.status_code == 200:
            return r.json().get("documents", [])
    except Exception:
        pass
    return []

stats = get_system_stats()
docs_list = get_documents_list()

# Sidebar Setup
with st.sidebar:
    st.markdown("### 📥 Document Ingestion")
    uploaded_file = st.file_uploader("Upload Medical or Legal PDFs", type=["pdf"])
    if uploaded_file is not None:
        if st.button("Index Document", use_container_width=True):
            with st.spinner(f"Ingesting {uploaded_file.name}..."):
                try:
                    files = {"file": (uploaded_file.name, uploaded_file.getvalue(), "application/pdf")}
                    r = requests.post(f"{API_URL}/api/upload", files=files, timeout=60)
                    if r.status_code == 200:
                        res = r.json()
                        st.success(f"Indexed! {res.get('chunks_created')} chunks created.")
                        # Refresh documents list
                        st.rerun()
                    else:
                        st.error(f"Error: {r.json().get('detail')}")
                except Exception as e:
                    st.error(f"Failed to connect to API server: {e}")
                    
    st.markdown("---")
    
    st.markdown("### 📊 Vault Statistics")
    if stats:
        st.metric(label="Files Indexed", value=stats.get("files_indexed_count", 0))
        st.metric(label="Total Database Chunks", value=stats.get("total_chunks_indexed", 0))
    else:
        st.error("FastAPI Backend Server Offline. Run the server first!")
        
    st.markdown("---")
    st.markdown("### 🔍 Sample Vault Queries")
    quick_queries = [
        "What was John Doe's creatinine level in Jan 2026?",
        "What is the early termination clause in the clinic lease?",
        "Does Jane Smith have any drug allergies?",
    ]
    for q in quick_queries:
        if st.button(q, use_container_width=True):
            st.session_state.search_input_val = q
            st.rerun()

# Split Screen Dashboard
col1, col2 = st.columns([1.1, 0.9], gap="medium")

# Left Column - Chat & Query Interface
with col1:
    st.markdown('<div class="panel-header">🔍 Search & Prompt Interface</div>', unsafe_allow_html=True)
    
    # Search Input Form
    with st.form(key="search_form", clear_on_submit=False):
        user_query = st.text_input(
            "Query local documents:", 
            value=st.session_state.search_input_val,
            placeholder="Ask anything about John Doe, the lease agreement, or Jane Smith..."
        )
        submit_button = st.form_submit_button(label="Search Vault")
        
    if submit_button and user_query.strip():
        # Clear search input val so it doesn't get stuck on rerun
        st.session_state.search_input_val = ""
        
        with st.spinner("Retrieving facts and generating local response..."):
            try:
                r = requests.post(f"{API_URL}/api/query", json={"query": user_query}, timeout=30)
                if r.status_code == 200:
                    response_data = r.json()
                    answer = response_data.get("answer")
                    sources = response_data.get("sources", [])
                    exec_mode = response_data.get("execution_mode", "Local Model")
                    
                    # Store to history
                    st.session_state.chat_history.append({
                        "query": user_query,
                        "answer": answer,
                        "sources": sources,
                        "execution_mode": exec_mode
                    })
                    
                    # Automatically set the first source as active if any sources exist
                    if sources:
                        st.session_state.selected_source = sources[0]
                else:
                    st.error(f"Error: {r.json().get('detail')}")
            except Exception as e:
                st.error(f"Failed to query backend: {e}")

    # Display Query Results & History
    if st.session_state.chat_history:
        # Display latest answer first
        latest = st.session_state.chat_history[-1]
        
        st.markdown(f"#### 💡 Current Query: *{latest['query']}*")
        st.markdown(
            f"""
            <div class="chat-bubble-ai">
                <strong>Local AI Response:</strong><br>
                {latest['answer']}
                <div style="font-size: 0.75rem; color: #8b949e; margin-top: 8px; font-style: italic;">
                    Execution Mode: {latest['execution_mode']}
                </div>
            </div>
            """, 
            unsafe_allow_html=True
        )
        
        # Display Citations
        if latest["sources"]:
            st.markdown("##### 📍 Citations (Click to preview source in details window):")
            for idx, source in enumerate(latest["sources"]):
                file_name = source["file"]
                page = source["page"]
                snippet = source["text_snippet"]
                
                # Checkbox / Button to trigger Preview in Right Column
                btn_key = f"view_src_{idx}_{file_name}_{page}"
                if st.button(f"📄 Citation {idx+1}: {file_name} (Page {page})", key=btn_key):
                    st.session_state.selected_source = source
                    st.rerun()
        else:
            st.info("No citation sources found for this response.")
            
        st.markdown("---")
        
        # Historical Queries Accordion
        if len(st.session_state.chat_history) > 1:
            with st.expander("📚 Previous Queries in Session"):
                for item in reversed(st.session_state.chat_history[:-1]):
                    st.markdown(f"**Q:** {item['query']}")
                    st.markdown(f"**A:** {item['answer']}")
                    st.markdown("---")
    else:
        st.info("Ask a query above or click a quick-query on the sidebar to search the local document vault.")

# Right Column - Fact Verification & Source Viewer
with col2:
    st.markdown('<div class="panel-header">📑 Source Verification Viewer</div>', unsafe_allow_html=True)
    
    if st.session_state.selected_source:
        source = st.session_state.selected_source
        file_name = source["file"]
        page = source["page"]
        snippet = source["text_snippet"]
        file_path = source.get("file_path", "")
        
        st.markdown(
            f"""
            <div style="background-color: #1f242c; padding: 16px; border-radius: 8px; border: 1px solid #30363d; margin-bottom: 12px;">
                <h4 style="color: #06b6d4; margin: 0 0 8px 0;">Fact Check Box</h4>
                <table style="width: 100%; border-collapse: collapse; font-size: 0.9rem;">
                    <tr>
                        <td style="padding: 4px 0; color: #8b949e; width: 120px;">Document:</td>
                        <td style="padding: 4px 0; color: #e6edf3; font-weight: 600;">{file_name}</td>
                    </tr>
                    <tr>
                        <td style="padding: 4px 0; color: #8b949e;">Cited Page:</td>
                        <td style="padding: 4px 0; color: #e6edf3;">Page {page}</td>
                    </tr>
                    <tr>
                        <td style="padding: 4px 0; color: #8b949e;">Local Path:</td>
                        <td style="padding: 4px 0; color: #8b949e; font-size: 0.8rem; word-break: break-all;">{file_path}</td>
                    </tr>
                </table>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        st.markdown("##### 📝 Exact Text Snippet:")
        # Display the text snippet with customized background color and border
        st.markdown(
            f"""
            <div style="background-color: #0d1117; padding: 20px; border-radius: 8px; border-left: 4px solid #58a6ff; font-family: monospace; font-size: 0.95rem; line-height: 1.5; white-space: pre-wrap; color: #e6edf3;">
{snippet}
            </div>
            """,
            unsafe_allow_html=True
        )
        
        st.caption("Verification matches are extracted directly from the persistent SQLite-backed Chroma database.")
    else:
        st.markdown(
            """
            <div style="text-align: center; color: #8b949e; padding-top: 100px;">
                <h3>No Source Selected</h3>
                <p>Submit a query or click on a citation block to view the raw text snippet and document verification details.</p>
            </div>
            """,
            unsafe_allow_html=True
        )
