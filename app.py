import os
import json
import streamlit as st
import pandas as pd
from rag_engine import HybridRAGSystem, MultiFormatLoader

# Streamlit Page Configuration
st.set_page_config(
    page_title="Resilience RAG - Disaster Management Assistant",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for Modern Dark Glassmorphism Design
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap');
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }
    
    /* Global Container Styling */
    .main {
        background-color: #0F172A;
        color: #F8FAFC;
    }
    
    /* Header Gradient Banner */
    .header-banner {
        background: linear-gradient(135deg, #1E293B 0%, #0F172A 100%);
        border: 1px solid #334155;
        border-radius: 16px;
        padding: 24px;
        box-shadow: 0 10px 30px rgba(0,0,0,0.3);
        margin-bottom: 24px;
    }
    
    /* Metric Cards */
    .metric-card {
        background: rgba(30, 41, 59, 0.7);
        backdrop-filter: blur(10px);
        border: 1px solid #334155;
        border-radius: 12px;
        padding: 18px;
        text-align: center;
        transition: transform 0.2s ease, border-color 0.2s ease;
    }
    .metric-card:hover {
        transform: translateY(-2px);
        border-color: #38BDF8;
    }
    .metric-value {
        font-size: 28px;
        font-weight: 700;
        color: #38BDF8;
    }
    .metric-label {
        font-size: 13px;
        color: #94A3B8;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    
    /* Citation & Answer Cards */
    .answer-card {
        background: #1E293B;
        border-left: 4px solid #38BDF8;
        border-radius: 8px;
        padding: 20px;
        font-size: 15px;
        line-height: 1.6;
        margin-bottom: 20px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.2);
    }
    
    .citation-badge {
        display: inline-block;
        background: #0284C7;
        color: #FFFFFF;
        font-size: 11px;
        font-weight: 600;
        padding: 2px 8px;
        border-radius: 12px;
        margin-right: 6px;
    }
    
    .refusal-card {
        background: #450A0A;
        border-left: 4px solid #EF4444;
        border-radius: 8px;
        padding: 18px;
        color: #FCA5A5;
        font-size: 15px;
    }
    
    .faithfulness-card {
        background: rgba(15, 23, 42, 0.8);
        border: 1px solid #059669;
        border-radius: 10px;
        padding: 14px 18px;
        color: #34D399;
        font-size: 14px;
        margin-top: 12px;
    }
    
    /* Footer */
    .footer {
        text-align: center;
        color: #64748B;
        font-size: 12px;
        margin-top: 40px;
        padding-top: 20px;
        border-top: 1px solid #334155;
    }
</style>
""", unsafe_allow_html=True)

# Initialize Session State RAG Engine
@st.cache_resource
def get_rag_system():
    rag = HybridRAGSystem()
    rag.ingest_directory('data')
    return rag

rag_system = get_rag_system()

# App Header
st.markdown("""
<div class="header-banner">
    <div style="display: flex; align-items: center; gap: 16px;">
        <span style="font-size: 40px;">🛡️</span>
        <div>
            <h1 style="margin: 0; font-size: 26px; color: #F8FAFC;">Disaster Management Guidelines RAG Assistant</h1>
            <p style="margin: 4px 0 0 0; color: #94A3B8; font-size: 14px;">
                Multi-Format Grounded Intelligence (PDF, SoP, Excel, CSV) with Hybrid Vector Search & Hallucination Guardrails
            </p>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

# Sidebar System Info & Controls
with st.sidebar:
    st.image("https://img.icons8.com/isometric-folders/100/disaster.png", width=60)
    st.title("System Specs")
    st.markdown("""
    - **Dense Index:** `all-MiniLM-L6-v2` (384-d)
    - **Sparse Index:** BM25 Okapi Keyword Search
    - **Fusion:** Reciprocal Rank Fusion (RRF $k=60$)
    - **Chunk Strategy:** Header-Preserving Sliding Window
    - **Supported Formats:** PDF, SoP, XLSX, CSV
    """)
    st.divider()
    
    st.subheader("Document Stats")
    st.write(f"📁 **Total Ingested Chunks:** `{len(rag_system.chunks)}`")
    
    files = list(set([c.source_file for c in rag_system.chunks]))
    for f in files:
        st.caption(f"• `{f}`")
        
    st.divider()
    st.caption("Developed for Resilience AIML Assignment Project 5")

# Navigation Tabs
tab1, tab2, tab3, tab4 = st.tabs([
    "💬 RAG Chatbot", 
    "📂 Ingestion Studio", 
    "📊 10 Q&A Benchmark", 
    "🧠 Architecture & Math"
])

# ================= TAB 1: RAG CHATBOT =================
with tab1:
    st.subheader("Ask Questions on Disaster Guidelines")
    st.caption("Answers are strictly grounded in ingested PDF, SOP, Excel, and CSV documents with exact section citations.")
    
    # Preset Question Buttons
    st.markdown("**Sample Quick Queries:**")
    col1, col2, col3, col4 = st.columns(4)
    preset_query = None
    if col1.button("⚡ Cyclone Warning Stages", use_container_width=True):
        preset_query = "What are the four official stages of cyclone warnings issued by the meteorology department?"
    if col2.button("🏭 Hazmat PPE Protocol", use_container_width=True):
        preset_query = "What specific personal protective equipment (PPE) is mandated for Hazmat search and rescue teams?"
    if col3.button("🏥 Shelter Capacity", use_container_width=True):
        preset_query = "Which district has the highest emergency shelter capacity and how many people can it accommodate?"
    if col4.button("🚫 Out-of-Scope Test", use_container_width=True):
        preset_query = "What protocol should be followed if nuclear radiation levels exceed 5 mSv/hr near a reactor?"
        
    query_input = st.text_input("Enter your query:", value=preset_query if preset_query else "", placeholder="e.g. Who is the primary nodal contact officer for flood control in District North?")
    
    if st.button("Submit Query", type="primary", use_container_width=True) or preset_query:
        if not query_input.strip():
            st.warning("Please enter a query.")
        else:
            with st.spinner("Retrieving relevant chunks & evaluating hallucination guardrails..."):
                res = rag_system.query(query_input.strip(), top_k=4)
                
            st.divider()
            
            if res["refusal"]:
                st.markdown(f"""
                <div class="refusal-card">
                    ⚠️ <b>Refusal Guardrail Triggered</b><br/>
                    {res['answer']}<br/><br/>
                    <small><i>Relevance Score ({res['confidence_score']}) fell below the mandatory grounding threshold (0.32).</i></small>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown("### Answer")
                st.markdown(f"""
                <div class="answer-card">
                    {res['answer']}
                </div>
                """, unsafe_allow_html=True)
                
                # Faithfulness Card
                st.markdown(f"""
                <div class="faithfulness-card">
                    <b>🛡️ Hallucination Check:</b> Faithfulness Score: <b>{res['faithfulness_score']}%</b><br/>
                    <small>{res['faithfulness_details']}</small>
                </div>
                """, unsafe_allow_html=True)
                
                st.divider()
                st.markdown("### 📌 Source Citations")
                
                cit_cols = st.columns(len(res["citations"]))
                for i, cit in enumerate(res["citations"]):
                    with cit_cols[i]:
                        st.markdown(f"**Source {cit['source_id']}**")
                        st.caption(f"📄 `{cit['filename']}`")
                        st.caption(f"📍 {cit['location']} | {cit['section']}")
                        st.caption(f"🎯 Cosine Sim: `{cit['cosine_sim']}` | RRF: `{cit['rrf_score']}`")
                        with st.expander("View Snippet"):
                            st.write(cit['text_snippet'])

            st.divider()
            with st.expander("🔍 Deep Technical Trace (Retrieved Chunks & RRF Scores)"):
                st.json(res["retrieved_chunks"])

# ================= TAB 2: INGESTION STUDIO =================
with tab2:
    st.subheader("Document Ingestion Studio")
    st.caption("Upload new PDF, SOP (markdown/text), Excel (.xlsx), or CSV files to dynamically expand the disaster management knowledge base.")
    
    uploaded_files = st.file_uploader(
        "Drag and drop disaster guidelines here", 
        type=["pdf", "md", "txt", "xlsx", "csv"], 
        accept_multiple_files=True
    )
    
    if uploaded_files:
        if st.button("Process & Re-Index Documents", type="primary"):
            for uf in uploaded_files:
                save_path = os.path.join("data", uf.name)
                with open(save_path, "wb") as f:
                    f.write(uf.getbuffer())
                st.success(f"Saved: `{uf.name}`")
                
            with st.spinner("Rebuilding Hybrid Vector & BM25 Indices..."):
                rag_system.ingest_directory('data')
            st.balloons()
            st.success(f"Successfully re-indexed knowledge base! Total Chunks: `{len(rag_system.chunks)}`")
            
    st.divider()
    st.subheader("Currently Loaded Datasets")
    
    data_df = []
    for c in rag_system.chunks:
        data_df.append({
            "Chunk ID": c.chunk_id,
            "Source File": c.source_file,
            "Type": c.file_type,
            "Section": c.section_header,
            "Location": c.page_or_sheet,
            "Text Snippet": c.text[:90] + "..."
        })
    st.dataframe(pd.DataFrame(data_df), use_container_width=True)

# ================= TAB 3: 10 Q&A BENCHMARK =================
with tab3:
    st.subheader("10 Sample Question & Answer Outputs Benchmark")
    st.caption("Official test suite validating RAG performance, exact citations, and hallucination checks across all 4 document formats.")
    
    if os.path.exists("sample_10_qa_outputs.md"):
        with open("sample_10_qa_outputs.md", "r", encoding="utf-8") as f:
            md_content = f.read()
        st.markdown(md_content, unsafe_allow_html=True)
    else:
        st.info("Run `python evaluate_rag.py` to generate evaluation results.")
        
    if st.button("🔄 Run Live Evaluation Benchmark", type="primary"):
        with st.spinner("Executing 10 evaluation test queries..."):
            import evaluate_rag
            evaluate_rag.run_evaluation()
        st.rerun()

# ================= TAB 4: ARCHITECTURE & MATH =================
with tab4:
    st.subheader("RAG System Architecture & Chunking Logic")
    
    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown("""
        ### 1. Multi-Format Chunking Logic
        - **PDF Parsing:** Page-level extraction with header heuristic detection.
        - **SOP Parsing:** Markdown header hierarchy (`#`, `##`, `###`) preservation with sliding windows (500 chars, 100 overlap).
        - **Excel Table Parsing:** Row-by-row natural language semantic synthesis (e.g. `District: East | Facility: Sunrise...`).
        - **CSV Directory Parsing:** Field-header key-value mapping per row chunk.
        - **Header Prepend Context:** Source file name, sheet/page location, and section titles are prepended to chunk text prior to embedding.
        """)
        
    with col_b:
        st.markdown("""
        ### 2. Hybrid Search & RRF Fusion
        - **Dense Embedding:** `sentence-transformers/all-MiniLM-L6-v2` (L2 normalized cosine similarity).
        - **Sparse BM25 Index:** Okapi BM25 keyword matching for domain acronyms (`NDMA`, `SOP-4`, `USAR`, `HAZMAT`).
        - **Reciprocal Rank Fusion (RRF):**
          $$RRF(d) = \\frac{1}{60 + r_{dense}(d)} + \\frac{1}{60 + r_{bm25}(d)}$$
        - **Hallucination Prevention:** Grounding system prompts, Cosine Similarity Refusal Guardrail threshold ($<0.32$), and NLI Claim Token Verification.
        """)

st.markdown("""
<div class="footer">
    Disaster Management RAG Assistant • Built with Streamlit, SentenceTransformers, FAISS & BM25 • Resilience AI/ML Assignment
</div>
""", unsafe_allow_html=True)
