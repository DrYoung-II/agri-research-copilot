# ============================================================
# AGRIRESEARCH COPILOT
# ============================================================
#
# A Local Generative AI Research Assistant for Animal Science
# in Sub-Saharan Africa
#
# Technology:
#   - Python
#   - Streamlit
#   - LangChain
#   - Ollama
#   - Llama 3.2
#   - Nomic Embed Text
#   - ChromaDB
#   - Pandas / NumPy / SciPy / Statsmodels
#   - Plotly
#
# Run:
#   streamlit run app.py
#
# ============================================================


# ============================================================
# 1. IMPORT LIBRARIES
# ============================================================

import os
import shutil
import hashlib
import base64
import datetime
import requests
from pathlib import Path

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

from scipy import stats

from langchain_ollama import ChatOllama, OllamaEmbeddings

from langchain_chroma import Chroma

# PyPDFLoader — still in langchain_community for now;
# suppress the sunset DeprecationWarning cleanly
import warnings
with warnings.catch_warnings():
    warnings.filterwarnings(
        "ignore",
        category=DeprecationWarning,
        module="langchain_community"
    )
    from langchain_community.document_loaders import PyPDFLoader

from langchain_text_splitters import RecursiveCharacterTextSplitter

from langchain_core.prompts import ChatPromptTemplate


# ============================================================
# 2. APPLICATION CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="AgriResearch Copilot — AI for African Animal Science",
    page_icon="🧬",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# 3. CONSTANTS
# ============================================================

LLM_MODEL       = "llama3.2"
EMBEDDING_MODEL = "nomic-embed-text"
CHROMA_DIRECTORY  = "chroma_db"
DOCUMENT_DIRECTORY = "documents"
CHUNK_SIZE    = 1000
CHUNK_OVERLAP = 150
TOP_K = 5
OLLAMA_URL = "http://localhost:11434"


# ============================================================
# 4. CREATE DIRECTORIES
# ============================================================

Path(DOCUMENT_DIRECTORY).mkdir(parents=True, exist_ok=True)
Path(CHROMA_DIRECTORY).mkdir(parents=True, exist_ok=True)


# ============================================================
# 5. OLLAMA CONNECTIVITY CHECK
# ============================================================

@st.cache_data(ttl=30)
def check_ollama_status():
    """
    Returns (online: bool, models: list[str]).
    Cached for 30 seconds to avoid hammering the API.
    """
    try:
        r = requests.get(
            f"{OLLAMA_URL}/api/tags",
            timeout=3
        )
        if r.status_code == 200:
            models = [
                m["name"]
                for m in r.json().get("models", [])
            ]
            return True, models
        return False, []
    except Exception:
        return False, []


# ============================================================
# 6. AGRICULTURAL THEME & CUSTOM CSS
# ============================================================

def get_image_base64(image_path):
    """
    Converts the background image to Base64 so that
    Streamlit can embed it directly in CSS.
    """
    if not os.path.exists(image_path):
        return None
    with open(image_path, "rb") as f:
        return base64.b64encode(f.read()).decode()


BACKGROUND_IMAGE = os.path.join("assets", "livestock_background.jpg")
background_base64 = get_image_base64(BACKGROUND_IMAGE)

if background_base64:
    bg_css = f"""
    .stApp {{
        background:
            linear-gradient(
                rgba(249, 250, 251, 0.93),
                rgba(249, 250, 251, 0.93)
            ),
            url("data:image/jpeg;base64,{background_base64}");
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
    }}
    """
else:
    bg_css = """
    .stApp {
        background: #f9fafb;
    }
    """

CUSTOM_CSS = f"""
<style>

/* =====================================================================
   GOOGLE FONT
   ===================================================================== */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

/* =====================================================================
   GLOBAL RESET
   ===================================================================== */

.stApp {{
    font-family: 'Inter', sans-serif !important;
    color: #374151;
    {{bg_css.replace('.stApp {{', '').replace('}}', '')}}
}}

/* Set default text color, but do not override specific components aggressively */
.stApp p, .stApp li, .stApp span, .stApp label {{
    font-family: 'Inter', sans-serif !important;
}}

/* Main content area */
.main .block-container {{
    padding-top: 2rem;
    padding-bottom: 4rem;
    max-width: 1200px;
}}

/* Headings */
.stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp h5, .stApp h6 {{
    color: #111827 !important;
    font-family: 'Inter', sans-serif !important;
    font-weight: 700 !important;
}}

/* Markdown default text */
.stMarkdown p, .stMarkdown li {{
    color: #374151 !important;
    line-height: 1.6;
}}

/* =====================================================================
   HERO BANNER
   ===================================================================== */

.hero {{
    background: linear-gradient(135deg, #14532D 0%, #166534 100%);
    padding: 48px 56px 40px;
    border-radius: 16px;
    margin-bottom: 32px;
    box-shadow: 0 10px 30px rgba(22, 101, 52, 0.15);
    color: #ffffff !important;
    position: relative;
    overflow: hidden;
}}

.hero * {{ color: #ffffff !important; }}

.hero-title {{
    font-size: 40px;
    font-weight: 700;
    letter-spacing: -1px;
    margin-bottom: 12px;
}}

.hero-subtitle {{
    font-size: 16px;
    opacity: 0.9;
    margin-bottom: 24px;
    font-weight: 400;
}}

.hero-tag {{
    display: inline-block;
    padding: 6px 16px;
    border-radius: 24px;
    background: rgba(255,255,255,0.1);
    border: 1px solid rgba(255,255,255,0.2);
    font-size: 13px;
    font-weight: 500;
    margin-right: 8px;
    margin-top: 8px;
    letter-spacing: 0.2px;
}}

/* =====================================================================
   INFO STRIP
   ===================================================================== */

.info-strip {{
    display: flex;
    align-items: center;
    gap: 24px;
    background: #ffffff;
    border: 1px solid #e5e7eb;
    border-radius: 12px;
    padding: 16px 28px;
    margin-bottom: 32px;
    flex-wrap: wrap;
    box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);
}}

.info-item {{
    display: flex;
    align-items: center;
    gap: 10px;
    font-size: 14px;
    color: #374151 !important;
}}

.info-dot {{
    width: 8px; height: 8px;
    border-radius: 50%;
    background: #16a34a;
    flex-shrink: 0;
}}

.info-dot.offline {{ background: #dc2626; }}

.info-label {{
    font-weight: 500;
    color: #6b7280 !important;
    margin-right: 4px;
}}

.info-value {{
    font-weight: 600;
    color: #111827 !important;
}}

.info-sep {{
    width: 1px;
    height: 24px;
    background: #e5e7eb;
}}

/* =====================================================================
   SECTION HEADINGS
   ===================================================================== */

.section-title {{
    color: #111827 !important;
    font-size: 22px;
    font-weight: 700;
    margin-top: 16px;
    margin-bottom: 8px;
    letter-spacing: -0.3px;
}}

.section-subtitle {{
    color: #4b5563 !important;
    font-size: 15px;
    margin-bottom: 24px;
    line-height: 1.6;
}}

/* =====================================================================
   STATUS BADGES
   ===================================================================== */

.status-badge {{
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 6px 14px;
    border-radius: 20px;
    font-size: 13px;
    font-weight: 600;
}}

.status-online {{
    background: #dcfce7;
    color: #166534 !important;
    border: 1px solid #bbf7d0;
}}

.status-offline {{
    background: #fee2e2;
    color: #991b1b !important;
    border: 1px solid #fecaca;
}}

/* =====================================================================
   UPLOAD WIDGET
   ===================================================================== */

[data-testid="stFileUploader"] {{
    background: #ffffff !important;
    border: 1px dashed #9ca3af !important;
    border-radius: 12px !important;
    padding: 12px 16px !important;
    box-shadow: 0 1px 3px rgba(0,0,0,0.02);
}}

[data-testid="stFileUploader"] section {{
    background: #ffffff !important;
    border: none !important;
}}

[data-testid="stFileUploaderDropzone"] {{
    background: #f8fafc !important;
    border: 1px dashed #cbd5e1 !important;
    border-radius: 8px !important;
}}

/* =====================================================================
   TEXT INPUTS & TEXT AREAS
   ===================================================================== */

.stTextInput > div > div,
.stTextArea > div > div {{
    background: #ffffff !important;
    border-radius: 8px !important;
}}

.stTextInput input,
.stTextArea textarea {{
    background: #ffffff !important;
    color: #111827 !important;
    border: 1px solid #d1d5db !important;
    border-radius: 8px !important;
    font-size: 14px !important;
    font-family: 'Inter', sans-serif !important;
    transition: border 0.2s ease, box-shadow 0.2s ease;
}}

.stTextInput input:focus,
.stTextArea textarea:focus {{
    border: 1px solid #166534 !important;
    box-shadow: 0 0 0 3px rgba(22, 101, 52, 0.1) !important;
    outline: none !important;
}}

.stTextInput label,
.stTextArea label {{
    color: #374151 !important;
    font-weight: 600 !important;
    font-size: 14px !important;
}}

/* =====================================================================
   SELECTBOX
   ===================================================================== */

.stSelectbox label {{
    color: #374151 !important;
    font-weight: 600 !important;
    font-size: 14px !important;
}}

.stSelectbox > div > div {{
    background: #ffffff !important;
    color: #111827 !important;
    border: 1px solid #d1d5db !important;
    border-radius: 8px !important;
}}

/* Dropdown options */
[data-baseweb="select"] [role="listbox"],
[data-baseweb="popover"] [role="listbox"] {{
    background: #ffffff !important;
    border: 1px solid #e5e7eb !important;
    border-radius: 8px !important;
    box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1) !important;
}}

[data-baseweb="select"] [role="option"],
[data-baseweb="popover"] [role="option"] {{
    background: #ffffff !important;
    color: #374151 !important;
}}

[data-baseweb="select"] [aria-selected="true"],
[data-baseweb="popover"] [aria-selected="true"] {{
    background: #f0fdf4 !important;
    color: #166534 !important;
    font-weight: 500 !important;
}}

/* =====================================================================
   BUTTONS
   ===================================================================== */

.stButton > button {{
    background: #166534 !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 8px !important;
    padding: 10px 24px !important;
    font-weight: 600 !important;
    font-size: 14px !important;
    transition: all 0.2s ease !important;
    box-shadow: 0 2px 4px rgba(22, 101, 52, 0.2) !important;
}}

.stButton > button:hover {{
    background: #14532D !important;
    transform: translateY(-1px) !important;
    box-shadow: 0 4px 6px rgba(22, 101, 52, 0.25) !important;
}}

.stButton > button * {{
    color: #ffffff !important;
}}

/* Download button */
[data-testid="stDownloadButton"] > button {{
    background: #1e293b !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
}}

[data-testid="stDownloadButton"] > button:hover {{
    background: #0f172a !important;
}}

/* =====================================================================
   TABS
   ===================================================================== */

[data-testid="stTabs"] {{
    background: transparent !important;
}}

button[data-baseweb="tab"] {{
    font-size: 14px !important;
    font-weight: 600 !important;
    color: #6b7280 !important;
    padding: 12px 20px !important;
    background: transparent !important;
}}

button[data-baseweb="tab"][aria-selected="true"] {{
    color: #166534 !important;
    border-bottom: 2px solid #166534 !important;
}}

[data-testid="stTabsContent"] {{
    background: transparent !important;
    padding-top: 24px !important;
}}

/* =====================================================================
   SIDEBAR
   ===================================================================== */

section[data-testid="stSidebar"] {{
    background: #ffffff !important;
    border-right: 1px solid #e5e7eb !important;
}}

section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3 {{
    color: #111827 !important;
}}

section[data-testid="stSidebar"] .stButton > button {{
    background: #ffffff !important;
    color: #ef4444 !important;
    border: 1px solid #fca5a5 !important;
    box-shadow: none !important;
}}

section[data-testid="stSidebar"] .stButton > button:hover {{
    background: #fef2f2 !important;
    border-color: #ef4444 !important;
}}
section[data-testid="stSidebar"] .stButton > button * {{
    color: #ef4444 !important;
}}


/* =====================================================================
   EXPANDERS
   ===================================================================== */

div[data-testid="stExpander"] {{
    background: #ffffff !important;
    border-radius: 8px !important;
    border: 1px solid #e5e7eb !important;
    box-shadow: 0 1px 2px rgba(0,0,0,0.02) !important;
}}

div[data-testid="stExpander"] summary {{
    color: #111827 !important;
    font-weight: 600 !important;
    padding: 12px 16px !important;
}}

div[data-testid="stExpander"] summary * {{
    color: #111827 !important;
}}

/* =====================================================================
   ALERTS / INFO
   ===================================================================== */

div[data-testid="stAlert"] {{
    border-radius: 8px !important;
    border: none !important;
}}
/* Fix alert text color contrast */
div[data-testid="stAlert"] * {{
    color: #1f2937 !important;
}}

/* =====================================================================
   DATAFRAMES
   ===================================================================== */

div[data-testid="stDataFrame"] {{
    border-radius: 8px !important;
    border: 1px solid #e5e7eb !important;
    background: #ffffff !important;
    box-shadow: 0 1px 3px rgba(0,0,0,0.05) !important;
}}

/* =====================================================================
   METRIC CARDS
   ===================================================================== */

div[data-testid="stMetric"] {{
    background: #ffffff !important;
    border-radius: 12px !important;
    padding: 20px !important;
    border: 1px solid #e5e7eb !important;
    border-left: 4px solid #166534 !important;
    box-shadow: 0 2px 4px rgba(0,0,0,0.04) !important;
}}

[data-testid="stMetricLabel"] * {{
    color: #6b7280 !important;
    font-size: 13px !important;
    font-weight: 500 !important;
}}

[data-testid="stMetricValue"] * {{
    color: #111827 !important;
    font-weight: 700 !important;
    font-size: 28px !important;
}}

/* =====================================================================
   FLOWCHART
   ===================================================================== */

.flow-chart {{
    display: flex;
    flex-direction: column;
    align-items: flex-start;
    margin: 16px 0 24px;
}}

.flow-step {{
    display: flex;
    align-items: center;
}}

.flow-box {{
    background: #ffffff;
    border: 1px solid #d1d5db;
    border-radius: 8px;
    padding: 12px 24px;
    font-size: 14px;
    font-weight: 600;
    color: #1f2937 !important;
    min-width: 260px;
    text-align: center;
    box-shadow: 0 2px 4px rgba(0,0,0,0.02);
}}

.flow-arrow {{
    font-size: 18px;
    color: #9ca3af !important;
    margin: 4px 0 4px 24px;
}}

/* =====================================================================
   FOOTER
   ===================================================================== */

.footer {{
    text-align: center;
    color: #6b7280 !important;
    font-size: 13px;
    padding: 32px 20px;
    margin-top: 48px;
    border-top: 1px solid #e5e7eb;
}}

.footer * {{ color: #6b7280 !important; }}

/* =====================================================================
   SPINNER
   ===================================================================== */

div[data-testid="stSpinner"] > div {{
    border-top-color: #166534 !important;
}}

/* =====================================================================
   CODE BLOCKS
   ===================================================================== */

.stCode, code {{
    background: #f1f5f9 !important;
    color: #0f172a !important;
    border-radius: 6px !important;
    padding: 2px 6px !important;
}}

</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


# ============================================================
# 7. SESSION STATE
# ============================================================

if "vectorstore"      not in st.session_state:
    st.session_state.vectorstore = None
if "documents_loaded" not in st.session_state:
    st.session_state.documents_loaded = False
if "uploaded_files"   not in st.session_state:
    st.session_state.uploaded_files = []
if "dataframe"        not in st.session_state:
    st.session_state.dataframe = None
if "last_answer"      not in st.session_state:
    st.session_state.last_answer = None
if "last_design"      not in st.session_state:
    st.session_state.last_design = None


# ============================================================
# 8. INITIALISE LOCAL LLM
# ============================================================

@st.cache_resource
def get_llm():
    """
    Connects LangChain to the locally running Llama 3.2
    model through Ollama.
    """
    return ChatOllama(model=LLM_MODEL, temperature=0)


# ============================================================
# 9. INITIALISE EMBEDDING MODEL
# ============================================================

@st.cache_resource
def get_embeddings():
    """
    Creates the Nomic Embed Text embedding model used
    by the RAG system to convert text into vectors.
    """
    return OllamaEmbeddings(model=EMBEDDING_MODEL)


# ============================================================
# 10. TEXT SPLITTER
# ============================================================

@st.cache_resource
def get_text_splitter():
    return RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP
    )


# ============================================================
# 11. FILE HASH
# ============================================================

def get_file_hash(file_bytes):
    """
    Creates a unique MD5 fingerprint for an uploaded file
    to prevent duplicate processing.
    """
    return hashlib.md5(file_bytes).hexdigest()


# ============================================================
# 12. LOAD PDF DOCUMENT
# ============================================================

def process_pdf(uploaded_file):
    """
    Saves an uploaded PDF locally and extracts its text
    using PyPDFLoader, enriching each page with metadata.
    """
    file_bytes = uploaded_file.getvalue()
    file_hash  = get_file_hash(file_bytes)
    filename   = uploaded_file.name
    safe_name  = f"{file_hash}_{filename}"
    file_path  = os.path.join(DOCUMENT_DIRECTORY, safe_name)

    with open(file_path, "wb") as f:
        f.write(file_bytes)

    loader    = PyPDFLoader(file_path)
    documents = loader.load()

    for doc in documents:
        doc.metadata["original_filename"] = filename
        doc.metadata["file_hash"]         = file_hash
        if "page" in doc.metadata:
            doc.metadata["page_number"] = doc.metadata["page"] + 1
        else:
            doc.metadata["page_number"] = "Unknown"

    return documents


# ============================================================
# 13. BUILD VECTOR DATABASE
# ============================================================

def build_vectorstore(documents):
    """
    Chunks documents, embeds them and stores them in
    a persistent ChromaDB vector store.
    """
    splitter   = get_text_splitter()
    chunks     = splitter.split_documents(documents)
    embeddings = get_embeddings()

    vectorstore = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=CHROMA_DIRECTORY,
        collection_name="agri_research"
    )
    return vectorstore, chunks


# ============================================================
# 14. LOAD EXISTING VECTOR DATABASE
# ============================================================

def load_existing_vectorstore():
    """
    Loads a previously persisted ChromaDB database if one
    exists on disk.
    """
    try:
        embeddings = get_embeddings()
        return Chroma(
            persist_directory=CHROMA_DIRECTORY,
            embedding_function=embeddings,
            collection_name="agri_research"
        )
    except Exception:
        return None


# ============================================================
# 15. RETRIEVER
# ============================================================

def get_retriever(vectorstore):
    """Returns a semantic-search retriever over the vector store."""
    return vectorstore.as_retriever(search_kwargs={"k": TOP_K})


# ============================================================
# 16. FORMAT DOCUMENT CONTEXT
# ============================================================

def format_documents(documents):
    """
    Converts retrieved LangChain document objects into a
    structured context block for the LLM prompt.
    """
    parts = []
    for i, doc in enumerate(documents):
        source = doc.metadata.get(
            "original_filename",
            doc.metadata.get("source", "Unknown source")
        )
        page    = doc.metadata.get("page_number", "Unknown")
        content = doc.page_content
        parts.append(
            f"\nSOURCE {i + 1}\n"
            f"Document: {source}\n"
            f"Page: {page}\n\n"
            f"Content:\n{content}\n"
        )
    return "\n\n".join(parts)


# ============================================================
# 17. RAG QUESTION ANSWERING
# ============================================================

def answer_research_question(question, vectorstore):
    """
    Full RAG pipeline:
      Question → Semantic retrieval → Relevant passages
      → Llama 3.2 → Evidence-grounded answer
    """
    if vectorstore is None:
        return "No scientific documents have been loaded yet.", []

    retriever = get_retriever(vectorstore)
    documents = retriever.invoke(question)

    if not documents:
        return (
            "I could not find relevant evidence in "
            "the uploaded literature.",
            []
        )

    context = format_documents(documents)
    llm     = get_llm()

    prompt = ChatPromptTemplate.from_template(
        """
You are AgriResearch Copilot — an evidence-grounded research
assistant specialising in:

- Animal science and animal breeding
- Quantitative genetics and genomics
- Livestock production systems
- Climate resilience and heat stress
- Indigenous and adapted livestock breeds
- Agricultural research in Sub-Saharan Africa

Your audience: MSc/PhD students, researchers, lecturers,
and animal scientists.

IMPORTANT RULES:
1. Use the supplied evidence as your primary source.
2. Do not invent scientific references or fabricate data.
3. If evidence is insufficient, clearly state this.
4. Distinguish established findings from interpretations.
5. Do not present correlation as causation.
6. Consider the Sub-Saharan African context throughout.
7. Explain technical concepts at postgraduate level.
8. Cite sources using [Source X] notation.
9. Do not fabricate page numbers or study findings.

SCIENTIFIC EVIDENCE:

{context}

RESEARCH QUESTION:

{question}

Respond using the following structure:

## Direct Answer

Give a concise, evidence-based answer.

## Scientific Explanation

Explain the underlying scientific reasoning.

## Relevance to Sub-Saharan Africa

Explain why the finding matters in African livestock systems.

## Research Implications

What does this mean for future research directions?

## Evidence Summary

List the sources that directly support the answer.
"""
    )

    response = llm.invoke(
        prompt.format(context=context, question=question)
    )

    return response.content, documents


# ============================================================
# 18. RESEARCH DESIGN ASSISTANT
# ============================================================

def generate_research_design(topic, location, species):
    """
    Uses Llama 3.2 to generate a structured postgraduate-level
    research framework for the given topic, location and species.
    """
    llm = get_llm()

    prompt = ChatPromptTemplate.from_template(
        """
You are an experienced academic researcher and postgraduate
supervisor specialising in:

- Animal Science and Animal Breeding
- Quantitative Genetics and Genomics
- Livestock Production and Management
- Climate-Smart Agriculture
- Agricultural Biotechnology

Your geographical focus is Sub-Saharan Africa.

Develop a scientifically responsible research framework.

IMPORTANT:
- Do not fabricate references.
- Do not claim that a hypothesis is already proven.
- Clearly distinguish suggestions from established evidence.
- Consider the practical realities of research in Sub-Saharan Africa.
- Avoid recommending unrealistic methods without justification.
- Explain your reasoning at every step.

SPECIES: {species}
LOCATION: {location}
RESEARCH TOPIC: {topic}

Provide a complete framework covering:

# 1. Background to the Problem
# 2. Research Problem Statement
# 3. Identified Knowledge Gap
# 4. Main Research Question
# 5. Specific Research Questions
# 6. General Objective
# 7. Specific Objectives
# 8. Testable Hypotheses
# 9. Key Variables
   (For each: name, type, suggested measurement method)
# 10. Proposed Study Design
# 11. Sampling Strategy and Considerations
# 12. Suggested Statistical Methods
# 13. Potential Confounding Factors
# 14. Anticipated Limitations
# 15. Potential Contribution to African Animal Science

---
*Note: This is a planning aid. The researcher must independently
verify all recommendations against published literature,
supervisory guidance, and ethical requirements.*
"""
    )

    response = llm.invoke(
        prompt.format(
            species=species,
            location=location,
            topic=topic
        )
    )

    return response.content


# ============================================================
# 19. DATA PROFILE
# ============================================================

def generate_data_profile(df):
    """Returns a summary dictionary of the uploaded dataset."""
    return {
        "rows":               df.shape[0],
        "columns":            df.shape[1],
        "missing_values":     df.isnull().sum(),
        "duplicates":         df.duplicated().sum(),
        "numeric_columns":    df.select_dtypes(include=np.number).columns.tolist(),
        "categorical_columns":df.select_dtypes(exclude=np.number).columns.tolist(),
    }


# ============================================================
# 20. AI DATASET INTERPRETATION
# ============================================================

def interpret_dataset(df, question):
    """
    Sends Python-computed statistics to Llama 3.2 for
    scientific interpretation.  The LLM interprets only;
    it does NOT recalculate.
    """
    llm        = get_llm()
    numeric_df = df.select_dtypes(include=np.number)

    if numeric_df.empty:
        return (
            "The dataset does not contain numerical variables "
            "suitable for this analysis."
        )

    description = numeric_df.describe().round(3)
    correlation = numeric_df.corr().round(3)
    missing     = (
        df.isnull()
          .sum()
          .sort_values(ascending=False)
          .head(20)
    )

    prompt = ChatPromptTemplate.from_template(
        """
You are a statistical research assistant specialising in
animal science and agricultural research in Sub-Saharan Africa.

A researcher has uploaded a dataset. You have been given
statistical results calculated by Python.

Do NOT recalculate the statistics yourself. Interpret the
supplied results scientifically and rigorously.

IMPORTANT:
- Do not claim causality from correlation.
- Identify important statistical limitations.
- Mention missing data where relevant.
- Distinguish statistical association from biological causation.
- Do not invent variables or numerical values.
- Recommend appropriate follow-up analyses where justified.

DATASET INFORMATION:
Rows:    {rows}
Columns: {columns}

NUMERICAL VARIABLES: {numeric_columns}

DESCRIPTIVE STATISTICS:
{description}

CORRELATION MATRIX:
{correlation}

MISSING VALUES (top 20):
{missing}

RESEARCHER'S QUESTION:
{question}

Provide:

## 1. Direct Interpretation

## 2. Important Statistical Patterns

## 3. Possible Biological Interpretation

## 4. Statistical and Data Limitations

## 5. Recommended Follow-up Analyses

## 6. Implications for Animal Science Research

---
*AI-assisted interpretation — must be validated by the researcher.*
"""
    )

    response = llm.invoke(
        prompt.format(
            rows=df.shape[0],
            columns=df.shape[1],
            numeric_columns=", ".join(numeric_df.columns),
            description=description.to_string(),
            correlation=correlation.to_string(),
            missing=missing.to_string(),
            question=question
        )
    )

    return response.content


# ============================================================
# 21. CORRELATION ANALYSIS
# ============================================================

def correlation_analysis(df):
    numeric_df = df.select_dtypes(include=np.number)
    if numeric_df.shape[1] < 2:
        return None
    return numeric_df.corr()


# ============================================================
# 22. OUTLIER DETECTION  (IQR method)
# ============================================================

def detect_outliers(df):
    numeric_df = df.select_dtypes(include=np.number)
    results = {}
    for col in numeric_df.columns:
        series = numeric_df[col].dropna()
        if len(series) < 4:
            results[col] = 0
            continue
        q1, q3 = series.quantile(0.25), series.quantile(0.75)
        iqr    = q3 - q1
        count  = ((series < q1 - 1.5 * iqr) | (series > q3 + 1.5 * iqr)).sum()
        results[col] = int(count)
    return pd.Series(results)


# ============================================================
# 23. SIDEBAR
# ============================================================

ollama_online, available_models = check_ollama_status()

with st.sidebar:

    st.markdown(
        """
        # 🧬 AgriResearch Copilot

        **Generative AI for Animal Science Research**

        &nbsp;

        🌍 &nbsp;Sub-Saharan Africa

        🐄 &nbsp;Livestock

        🧬 &nbsp;Genetics & Breeding

        🌡️ &nbsp;Climate Resilience

        📊 &nbsp;Agricultural Data
        """
    )

    st.divider()

    # ── Ollama status ───────────────────────────────────────
    st.markdown("### ⚙️ Local AI Configuration")

    if ollama_online:
        st.markdown(
            '<span class="status-badge status-online">'
            '🟢&nbsp;Ollama Online</span>',
            unsafe_allow_html=True
        )
    else:
        st.markdown(
            '<span class="status-badge status-offline">'
            '🔴&nbsp;Ollama Offline</span>',
            unsafe_allow_html=True
        )
        st.warning(
            "Ollama is not running. Start it with:\n\n"
            "`ollama serve`"
        )

    st.write(f"**LLM:** `{LLM_MODEL}`")
    st.write(f"**Embeddings:** `{EMBEDDING_MODEL}`")
    st.write("**Runtime:** Ollama (local)")
    st.write("**Privacy:** 100% local — no data leaves your device")

    if available_models:
        with st.expander("Available models"):
            for m in available_models:
                st.code(m, language=None)

    st.divider()

    # ── Knowledge base status ───────────────────────────────
    st.markdown("### 📚 Knowledge Base")

    if st.session_state.documents_loaded:
        st.success("🟢 Knowledge base is ready")
        if st.session_state.uploaded_files:
            with st.expander(
                f"{len(st.session_state.uploaded_files)} document(s) loaded"
            ):
                for fname in st.session_state.uploaded_files:
                    st.write(f"📄 {fname}")
    else:
        st.info("Upload PDFs in the Literature tab to build the knowledge base.")

    if st.button("🗑️ Clear Knowledge Base", use_container_width=True):
        try:
            if os.path.exists(CHROMA_DIRECTORY):
                shutil.rmtree(CHROMA_DIRECTORY)
            st.session_state.vectorstore     = None
            st.session_state.documents_loaded = False
            st.session_state.uploaded_files  = []
            st.success("Knowledge base cleared.")
            st.rerun()
        except Exception as e:
            st.error(f"Could not clear database: {e}")

    st.divider()

    st.markdown(
        """
        ### About

        AgriResearch Copilot demonstrates how
        Generative AI can support postgraduate
        research in animal science.

        It is a teaching and research-support
        prototype. AI outputs should always be
        independently verified.
        """
    )


# ============================================================
# 24. HERO HEADER
# ============================================================

st.markdown(
    """
    <div class="hero">
        <div class="hero-title">🧬 AgriResearch Copilot</div>
        <div class="hero-subtitle">
            Generative AI &nbsp;·&nbsp; Agricultural &amp; Animal Science Research
            &nbsp;·&nbsp; Sub-Saharan Africa
        </div>
        <div>
            <span class="hero-tag">🌍 Sub-Saharan Africa</span>
            <span class="hero-tag">🐄 Livestock</span>
            <span class="hero-tag">🧬 Genetics</span>
            <span class="hero-tag">📊 Data Science</span>
            <span class="hero-tag">🤖 Local AI</span>
            <span class="hero-tag">🔒 100% Private</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True
)


# ============================================================
# 25. INFO STRIP  (clean, minimal — replaces metric cards)
# ============================================================

kb_label = "Ready ✓" if st.session_state.documents_loaded else "Not loaded"
dot_class = "info-dot" if ollama_online else "info-dot offline"
ollama_status_text = "Online" if ollama_online else "Offline"

st.markdown(
    f"""
    <div class="info-strip">
        <div class="info-item">
            <div class="{dot_class}"></div>
            <span class="info-label">Ollama</span>
            <span class="info-value">{ollama_status_text}</span>
        </div>
        <div class="info-sep"></div>
        <div class="info-item">
            <span class="info-label">LLM</span>
            <span class="info-value">{LLM_MODEL}</span>
        </div>
        <div class="info-sep"></div>
        <div class="info-item">
            <span class="info-label">Embeddings</span>
            <span class="info-value">{EMBEDDING_MODEL}</span>
        </div>
        <div class="info-sep"></div>
        <div class="info-item">
            <span class="info-label">Knowledge Base</span>
            <span class="info-value">{kb_label}</span>
        </div>
        <div class="info-sep"></div>
        <div class="info-item">
            <span class="info-label">Privacy</span>
            <span class="info-value">100% Local</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True
)



# ============================================================
# 26. TABS
# ============================================================

tabs = st.tabs(
    [
        "📚 Literature Research",
        "🔬 Research Design",
        "📊 Data Analysis",
        "ℹ️ About the Project",
    ]
)


# ============================================================
# TAB 1 — LITERATURE RESEARCH
# ============================================================

with tabs[0]:

    st.markdown(
        '<div class="section-title">📚 Scientific Literature Assistant</div>',
        unsafe_allow_html=True
    )
    st.markdown(
        '<div class="section-subtitle">'
        'Upload peer-reviewed papers and ask evidence-grounded questions '
        'using Retrieval-Augmented Generation (RAG).'
        '</div>',
        unsafe_allow_html=True
    )

    # ── PDF upload ──────────────────────────────────────────
    uploaded_pdfs = st.file_uploader(
        "Upload scientific PDF papers",
        type=["pdf"],
        accept_multiple_files=True,
        key="pdf_uploader",
        help="Upload one or more peer-reviewed papers in PDF format."
    )

    if uploaded_pdfs:
        if st.button(
            "📥 Process Scientific Literature",
            type="primary",
            use_container_width=True
        ):
            with st.spinner(
                "📖 Extracting text, creating embeddings and "
                "building the knowledge base…"
            ):
                all_documents  = []
                processed_names = []

                for uploaded_file in uploaded_pdfs:
                    try:
                        documents = process_pdf(uploaded_file)
                        all_documents.extend(documents)
                        processed_names.append(uploaded_file.name)
                    except Exception as e:
                        st.error(
                            f"❌ Error processing **{uploaded_file.name}**: {e}"
                        )

                if all_documents:
                    try:
                        vectorstore, chunks = build_vectorstore(all_documents)
                        st.session_state.vectorstore      = vectorstore
                        st.session_state.documents_loaded = True
                        st.session_state.uploaded_files   = processed_names

                        st.success(
                            f"✅ Successfully processed **{len(processed_names)}** "
                            f"document(s) → **{len(chunks):,}** searchable text chunks."
                        )
                    except Exception as e:
                        st.error(f"❌ Error building vector database: {e}")

    # ── Load existing database on page load ─────────────────
    if (
        st.session_state.vectorstore is None
        and os.path.exists(CHROMA_DIRECTORY)
    ):
        existing = load_existing_vectorstore()
        if existing:
            st.session_state.vectorstore      = existing
            st.session_state.documents_loaded = True

    st.divider()

    # ── Knowledge base status ────────────────────────────────
    if st.session_state.documents_loaded:
        st.success("🟢 Scientific knowledge base is ready — ask your question below.")
    else:
        st.warning(
            "🟡 No knowledge base found. "
            "Upload scientific PDFs above to activate literature search."
        )

    st.divider()

    # ── Research question ────────────────────────────────────
    st.markdown("### 🔎 Ask a Research Question")

    question = st.text_area(
        "Research question",
        placeholder=(
            "Example: What physiological traits can be used "
            "to assess heat tolerance in indigenous cattle?"
        ),
        height=120,
        key="research_question"
    )

    if st.button(
        "🧠 Ask AgriResearch Copilot",
        type="primary",
        use_container_width=True,
        key="ask_btn"
    ):
        if not question.strip():
            st.warning("⚠️ Please enter a research question.")
        elif not st.session_state.documents_loaded:
            st.warning(
                "⚠️ Please upload and process scientific literature first."
            )
        elif not ollama_online:
            st.error(
                "❌ Ollama is not running. Start it with `ollama serve` "
                "then refresh this page."
            )
        else:
            with st.spinner(
                "🔎 Searching scientific evidence and generating response…"
            ):
                try:
                    answer, sources = answer_research_question(
                        question,
                        st.session_state.vectorstore
                    )
                    st.session_state.last_answer = {
                        "question": question,
                        "answer":   answer,
                        "sources":  sources,
                    }
                except Exception as e:
                    st.error(f"❌ An error occurred: {e}")

    # ── Display answer ───────────────────────────────────────
    if st.session_state.last_answer:
        data = st.session_state.last_answer

        st.markdown("---")
        st.markdown("## 🧠 AI Research Response")
        st.markdown(data["answer"])

        # Download button
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        download_text = (
            f"# AgriResearch Copilot — Literature Answer\n\n"
            f"**Question:** {data['question']}\n\n"
            f"**Generated:** {datetime.datetime.now().strftime('%d %B %Y %H:%M')}\n\n"
            f"---\n\n{data['answer']}"
        )
        st.download_button(
            label="⬇️ Download Answer (Markdown)",
            data=download_text,
            file_name=f"agri_answer_{timestamp}.md",
            mime="text/markdown"
        )

        if data["sources"]:
            st.divider()
            st.markdown("## 📚 Retrieved Evidence")
            for i, doc in enumerate(data["sources"]):
                source = doc.metadata.get(
                    "original_filename",
                    doc.metadata.get("source", "Unknown")
                )
                page = doc.metadata.get("page_number", "Unknown")
                with st.expander(
                    f"📄 Source {i + 1}: {source} — Page {page}"
                ):
                    st.markdown(doc.page_content)


# ============================================================
# TAB 2 — RESEARCH DESIGN
# ============================================================

with tabs[1]:

    st.markdown(
        '<div class="section-title">🔬 Postgraduate Research Design Assistant</div>',
        unsafe_allow_html=True
    )
    st.markdown(
        '<div class="section-subtitle">'
        'Generate a structured research framework — objectives, hypotheses, '
        'study design and statistical methods — tailored to your topic.'
        '</div>',
        unsafe_allow_html=True
    )

    col1, col2 = st.columns(2)

    with col1:
        species = st.selectbox(
            "🐄 Animal species",
            [
                "Cattle",
                "Goats",
                "Sheep",
                "Poultry",
                "Pigs",
                "Aquaculture species",
                "Other",
            ]
        )

    with col2:
        location = st.selectbox(
            "🌍 Study location",
            [
                "Nigeria",
                "Ghana",
                "Kenya",
                "Ethiopia",
                "Tanzania",
                "Senegal",
                "South Africa",
                "Uganda",
                "West Africa",
                "East Africa",
                "Southern Africa",
                "Sub-Saharan Africa",
                "Other",
            ]
        )

    topic = st.text_area(
        "📝 Proposed research topic",
        placeholder=(
            "Example: Genetic factors associated with heat tolerance "
            "in indigenous cattle in Northern Nigeria"
        ),
        height=150
    )

    if st.button(
        "🔬 Develop Research Framework",
        type="primary",
        use_container_width=True
    ):
        if not topic.strip():
            st.warning("⚠️ Please enter a research topic.")
        elif not ollama_online:
            st.error(
                "❌ Ollama is not running. Start it with `ollama serve`."
            )
        else:
            with st.spinner(
                "🔬 Developing postgraduate-level research framework…"
            ):
                try:
                    result = generate_research_design(
                        topic=topic,
                        location=location,
                        species=species
                    )
                    st.session_state.last_design = {
                        "topic":    topic,
                        "species":  species,
                        "location": location,
                        "result":   result,
                    }
                except Exception as e:
                    st.error(f"❌ Error generating research framework: {e}")

    # ── Display framework ────────────────────────────────────
    if st.session_state.last_design:
        data = st.session_state.last_design

        st.markdown("---")
        st.markdown("## 📋 Proposed Research Framework")
        st.markdown(data["result"])

        st.info(
            "**Researcher responsibility:** This framework is AI-generated. "
            "It should be critically evaluated and refined using scientific "
            "literature, supervisory guidance, ethical requirements and "
            "the realities of the proposed study context."
        )

        # Download
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_topic = data["topic"][:40].replace(" ", "_")
        download_text = (
            f"# AgriResearch Copilot — Research Framework\n\n"
            f"**Topic:** {data['topic']}\n"
            f"**Species:** {data['species']}\n"
            f"**Location:** {data['location']}\n"
            f"**Generated:** {datetime.datetime.now().strftime('%d %B %Y %H:%M')}\n\n"
            f"---\n\n{data['result']}"
        )
        st.download_button(
            label="⬇️ Download Framework (Markdown)",
            data=download_text,
            file_name=f"research_framework_{safe_topic}_{timestamp}.md",
            mime="text/markdown"
        )


# ============================================================
# TAB 3 — DATA ANALYSIS
# ============================================================

with tabs[2]:

    st.markdown(
        '<div class="section-title">📊 Agricultural Dataset Intelligence</div>',
        unsafe_allow_html=True
    )
    st.markdown(
        '<div class="section-subtitle">'
        'Upload a CSV dataset from an animal science, livestock, breeding, '
        'genetics or agricultural research project for automated analysis '
        'and AI-assisted scientific interpretation.'
        '</div>',
        unsafe_allow_html=True
    )

    csv_file = st.file_uploader(
        "Upload CSV dataset",
        type=["csv"],
        key="csv_uploader",
        help="Upload a comma-separated values file from your research project."
    )

    if csv_file:
        try:
            df = pd.read_csv(csv_file)
            st.session_state.dataframe = df
            st.success(
                f"✅ Dataset loaded: "
                f"**{df.shape[0]:,} rows × {df.shape[1]:,} columns**"
            )
        except Exception as e:
            st.error(f"❌ Could not read the CSV file: {e}")

    if st.session_state.dataframe is not None:

        df = st.session_state.dataframe
        numeric_df = df.select_dtypes(include=np.number)

        st.divider()

        # ── Overview metrics ─────────────────────────────────
        st.markdown("### 📋 Dataset Overview")

        mc1, mc2, mc3, mc4 = st.columns(4)
        with mc1:
            st.metric("Observations", f"{df.shape[0]:,}")
        with mc2:
            st.metric("Variables", f"{df.shape[1]:,}")
        with mc3:
            st.metric("Missing Values", f"{df.isnull().sum().sum():,}")
        with mc4:
            st.metric("Duplicate Rows", f"{df.duplicated().sum():,}")

        st.divider()

        # ── Preview ──────────────────────────────────────────
        st.markdown("### 👀 Dataset Preview")
        st.dataframe(df.head(20), use_container_width=True)

        # ── Variable info ────────────────────────────────────
        st.markdown("### 🧾 Variable Information")
        variable_info = pd.DataFrame({
            "Variable":      df.columns,
            "Data Type":     [str(d) for d in df.dtypes],
            "Missing":       [df[c].isnull().sum() for c in df.columns],
            "Unique Values": [df[c].nunique()       for c in df.columns],
        })
        st.dataframe(variable_info, use_container_width=True)

        st.divider()

        # ── Descriptive statistics ───────────────────────────
        st.markdown("### 📈 Descriptive Statistics")
        if not numeric_df.empty:
            st.dataframe(
                numeric_df.describe().T.round(3),
                use_container_width=True
            )
        else:
            st.info("No numerical variables detected in this dataset.")

        st.divider()

        # ── Missing values ───────────────────────────────────
        st.markdown("### ⚠️ Missing Values")
        missing_s = (
            df.isnull().sum().sort_values(ascending=False)
        )
        missing_s = missing_s[missing_s > 0]

        if missing_s.empty:
            st.success("✅ No missing values detected.")
        else:
            missing_display = (
                missing_s
                .reset_index()
                .rename(columns={"index": "Variable", 0: "Missing Values"})
            )
            missing_display.columns = ["Variable", "Missing Values"]
            missing_display["% Missing"] = (
                (missing_display["Missing Values"] / len(df) * 100)
                .round(1)
                .astype(str) + "%"
            )
            st.dataframe(missing_display, use_container_width=True)

            fig_missing = px.bar(
                missing_display,
                x="Variable",
                y="Missing Values",
                title="Missing Values by Variable",
                color="Missing Values",
                color_continuous_scale="Greens",
            )
            fig_missing.update_layout(showlegend=False)
            st.plotly_chart(fig_missing, use_container_width=True)

        st.divider()

        # ── Outlier detection ────────────────────────────────
        st.markdown("### 📌 Potential Outliers (IQR Method)")
        outliers = detect_outliers(df)
        if outliers is not None and not outliers.empty:
            outlier_display = (
                outliers
                .reset_index()
                .rename(columns={"index": "Variable", 0: "Potential Outliers"})
            )
            outlier_display.columns = ["Variable", "Potential Outliers"]
            outlier_display = outlier_display[
                outlier_display["Potential Outliers"] > 0
            ].sort_values("Potential Outliers", ascending=False)

            if outlier_display.empty:
                st.success("✅ No outliers detected in any numerical variable.")
            else:
                st.dataframe(outlier_display, use_container_width=True)
        else:
            st.info("No numerical variables available for outlier detection.")

        st.divider()

        # ── Correlation ──────────────────────────────────────
        st.markdown("### 🔗 Correlation Analysis")
        correlation = correlation_analysis(df)

        if correlation is not None:
            fig_corr = px.imshow(
                correlation,
                text_auto=".2f",
                aspect="auto",
                title="Pearson Correlation Matrix",
                color_continuous_scale="RdYlGn",
                zmin=-1, zmax=1,
            )
            fig_corr.update_layout(
                title_font_size=16,
                coloraxis_colorbar=dict(title="r"),
            )
            st.plotly_chart(fig_corr, use_container_width=True)

            with st.expander("View correlation table"):
                st.dataframe(
                    correlation.round(3),
                    use_container_width=True
                )
        else:
            st.info(
                "At least two numerical variables are required "
                "for correlation analysis."
            )

        st.divider()

        # ── Variable relationships ───────────────────────────
        st.markdown("### 📊 Explore Variable Relationships")
        numeric_columns = numeric_df.columns.tolist()

        if len(numeric_columns) >= 2:
            sc1, sc2, sc3 = st.columns([2, 2, 1])

            with sc1:
                x_variable = st.selectbox(
                    "X variable", numeric_columns, key="x_variable"
                )
            with sc2:
                y_variable = st.selectbox(
                    "Y variable",
                    [c for c in numeric_columns if c != x_variable],
                    key="y_variable"
                )
            with sc3:
                color_col = st.selectbox(
                    "Colour by",
                    ["None"] + df.select_dtypes(exclude=np.number).columns.tolist(),
                    key="color_col"
                )

            color_arg = None if color_col == "None" else color_col

            fig_scatter = px.scatter(
                df,
                x=x_variable,
                y=y_variable,
                color=color_arg,
                trendline="ols",
                title=f"{y_variable} vs {x_variable}",
                opacity=0.75,
                color_discrete_sequence=px.colors.qualitative.Set2,
            )
            fig_scatter.update_layout(title_font_size=16)
            st.plotly_chart(fig_scatter, use_container_width=True)

            # Distribution plots side by side
            st.markdown("#### Variable Distributions")
            dc1, dc2 = st.columns(2)
            with dc1:
                fig_x = px.histogram(
                    df, x=x_variable,
                    title=f"Distribution of {x_variable}",
                    color_discrete_sequence=["#1a7a40"],
                    marginal="box"
                )
                st.plotly_chart(fig_x, use_container_width=True)
            with dc2:
                fig_y = px.histogram(
                    df, y=y_variable,
                    title=f"Distribution of {y_variable}",
                    color_discrete_sequence=["#22a353"],
                    marginal="box",
                    orientation="h"
                )
                st.plotly_chart(fig_y, use_container_width=True)

        elif len(numeric_columns) == 1:
            st.info(
                "Only one numerical variable found. "
                "Upload a dataset with at least two numerical columns "
                "to explore relationships."
            )
        else:
            st.info("No numerical variables found for relationship analysis.")

        st.divider()

        # ── AI Dataset Interpretation ────────────────────────
        st.markdown("### 🧠 Ask AI to Interpret the Dataset")

        data_question = st.text_area(
            "What would you like to know about this dataset?",
            placeholder=(
                "Example: Which factors appear to be most strongly "
                "associated with milk yield in this dataset?"
            ),
            height=120,
            key="data_question"
        )

        if st.button(
            "🧠 Analyse Dataset with AI",
            type="primary",
            use_container_width=True
        ):
            if not data_question.strip():
                st.warning("⚠️ Please enter a data-analysis question.")
            elif not ollama_online:
                st.error("❌ Ollama is not running. Start it with `ollama serve`.")
            else:
                with st.spinner(
                    "⚙️ Computing statistics and generating scientific "
                    "interpretation…"
                ):
                    try:
                        result = interpret_dataset(df, data_question)
                        st.markdown("---")
                        st.markdown("## 📊 AI Interpretation")
                        st.markdown(result)

                        timestamp = datetime.datetime.now().strftime(
                            "%Y%m%d_%H%M%S"
                        )
                        st.download_button(
                            label="⬇️ Download Interpretation (Markdown)",
                            data=(
                                f"# AgriResearch Copilot — Dataset Interpretation\n\n"
                                f"**Question:** {data_question}\n\n"
                                f"**Generated:** "
                                f"{datetime.datetime.now().strftime('%d %B %Y %H:%M')}\n\n"
                                f"---\n\n{result}"
                            ),
                            file_name=f"data_interpretation_{timestamp}.md",
                            mime="text/markdown"
                        )
                    except Exception as e:
                        st.error(f"❌ Error interpreting dataset: {e}")


# ============================================================
# TAB 4 — ABOUT
# ============================================================

with tabs[3]:

    st.markdown("## 🌍 About AgriResearch Copilot")

    col_a, col_b = st.columns([3, 2])

    with col_a:
        st.markdown(
            """
            ### The Problem

            Agricultural research in Sub-Saharan Africa produces valuable
            scientific knowledge, but researchers often face challenges:

            - Fragmented and hard-to-access scientific literature
            - Difficulty synthesising large volumes of research
            - Limited access to computational and analytical support
            - Complex agricultural datasets with mixed data types
            - Translating statistical results into biological interpretation
            - Increasing complexity of climate and livestock research

            ### The Solution

            AgriResearch Copilot combines **local Generative AI** with
            **scientific literature retrieval** and **agricultural data science**
            to support researchers and postgraduate students.
            """
        )

    with col_b:
        st.markdown("### Technology Stack")
        tech_items = [
            ("🤖", "Llama 3.2", "Large Language Model"),
            ("🔍", "Nomic Embed Text", "Semantic Embeddings"),
            ("🗄️", "ChromaDB", "Vector Database"),
            ("⛓️", "LangChain", "AI Orchestration"),
            ("📊", "Pandas / SciPy", "Statistical Analysis"),
            ("📈", "Plotly", "Interactive Visualisation"),
            ("🛡️", "Ollama", "Local AI Runtime"),
            ("🌐", "Streamlit", "Web Interface"),
        ]
        for icon, name, role in tech_items:
            st.markdown(
                f"**{icon} {name}** — *{role}*"
            )

    st.divider()

    # ── Architecture flowcharts ──────────────────────────────
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### RAG Architecture")
        st.markdown(
            """
            <div class="flow-chart">
                <div class="flow-step"><div class="flow-box">📝 User Question</div></div>
                <div class="flow-arrow">↓</div>
                <div class="flow-step"><div class="flow-box">🔍 Semantic Search (ChromaDB)</div></div>
                <div class="flow-arrow">↓</div>
                <div class="flow-step"><div class="flow-box">📄 Relevant Scientific Passages</div></div>
                <div class="flow-arrow">↓</div>
                <div class="flow-step"><div class="flow-box">🤖 Llama 3.2 (Ollama)</div></div>
                <div class="flow-arrow">↓</div>
                <div class="flow-step"><div class="flow-box">✅ Evidence-Grounded Response</div></div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col2:
        st.markdown("### Data Analysis Architecture")
        st.markdown(
            """
            <div class="flow-chart">
                <div class="flow-step"><div class="flow-box">📂 Research Dataset (CSV)</div></div>
                <div class="flow-arrow">↓</div>
                <div class="flow-step"><div class="flow-box">⚙️ Python Statistical Analysis</div></div>
                <div class="flow-arrow">↓</div>
                <div class="flow-step"><div class="flow-box">📊 Computed Results</div></div>
                <div class="flow-arrow">↓</div>
                <div class="flow-step"><div class="flow-box">🤖 Llama 3.2 (interprets only)</div></div>
                <div class="flow-arrow">↓</div>
                <div class="flow-step"><div class="flow-box">🔬 Scientific Interpretation</div></div>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.divider()

    st.markdown("### Core Principle")
    st.info(
        "**The AI does not replace the researcher — it assists the researcher.**\n\n"
        "Numerical calculations are performed by Python-based analytical tools, "
        "not by the language model. Scientific claims must be verified against "
        "original literature, appropriate statistical methodology, and expert "
        "supervisory guidance."
    )

    st.divider()

    col3, col4 = st.columns(2)

    with col3:
        st.markdown("### Future Development")
        future_items = [
            "🧬 Genomic and SNP analysis",
            "🐄 Animal breeding value estimation",
            "🌡️ Climate-risk modelling",
            "🌱 Crop science integration",
            "🧪 Experimental design optimisation",
            "🤖 Agentic AI workflows",
            "📚 Advanced scientific RAG",
            "📈 Predictive ML modelling",
            "🧠 Domain-specific fine-tuning (LoRA/QLoRA)",
            "🌍 African agricultural knowledge graph",
        ]
        for item in future_items:
            st.markdown(f"- {item}")

    with col4:
        st.markdown("### Teaching Progression")
        st.markdown(
            """
            <div class="flow-chart">
                <div class="flow-step"><div class="flow-box">🤖 Local LLM</div></div>
                <div class="flow-arrow">↓</div>
                <div class="flow-step"><div class="flow-box">✍️ Prompt Engineering</div></div>
                <div class="flow-arrow">↓</div>
                <div class="flow-step"><div class="flow-box">🔢 Embeddings &amp; RAG</div></div>
                <div class="flow-arrow">↓</div>
                <div class="flow-step"><div class="flow-box">🛠️ Tool Calling &amp; Agents</div></div>
                <div class="flow-arrow">↓</div>
                <div class="flow-step"><div class="flow-box">🧠 Fine-tuning</div></div>
                <div class="flow-arrow">↓</div>
                <div class="flow-step"><div class="flow-box">🌍 Domain-specific AI</div></div>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.divider()

    st.warning(
        "**Research Ethics Notice** — This application is a research-support and "
        "educational prototype. AI-generated content should not be treated as "
        "authoritative scientific evidence without independent verification by "
        "qualified researchers."
    )


# ============================================================
# 27. FOOTER
# ============================================================

year = datetime.datetime.now().year

st.markdown(
    f"""
    <div class="footer">
        <strong>🧬 AgriResearch Copilot</strong><br>
        Generative AI &nbsp;·&nbsp; Agricultural Research &nbsp;·&nbsp;
        Animal Science &nbsp;·&nbsp; Data Science<br><br>
        Designed for researchers, postgraduate students, agricultural
        scientists and evidence-based decision-making in Africa.<br>
        <span style="opacity:0.6; font-size:12px;">
            Running locally with Ollama &nbsp;·&nbsp;
            100% private &nbsp;·&nbsp; {year}
        </span>
    </div>
    """,
    unsafe_allow_html=True
)