import json

notebook = {
 "cells": [
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "# Project 5: Disaster Management Guidelines RAG Assistant\n",
    "### End-to-End Multi-Format Retrieval-Augmented Generation (PDF, SoP, Excel, CSV) with Hybrid Vector Search & Hallucination Guardrails\n",
    "\n",
    "---\n",
    "## 📌 Executive Summary\n",
    "This notebook implements a complete, domain-specific Retrieval-Augmented Generation (RAG) system built to answer operational questions from official disaster management guidelines. \n",
    "\n",
    "### Key Technical Features:\n",
    "1. **Multi-Format Ingestion Engine:** Natively parses **PDF**, **SoP** (Markdown/Text), **Excel** (.xlsx), and **CSV** documents.\n",
    "2. **Header-Aware & Sliding Window Chunking:** Preserves section headers, document titles, sheet names, and page numbers directly within chunk metadata to prevent context loss.\n",
    "3. **Hybrid Search (Dense + BM25 Sparse RRF):** Combines dense vector semantics (`sentence-transformers/all-MiniLM-L6-v2`) with sparse keyword matching (`BM25Okapi`) fused via **Reciprocal Rank Fusion (RRF)**.\n",
    "4. **Hallucination Checks & Refusal Guardrail:** Implements a Cosine Similarity safety threshold (<0.32) to refuse out-of-scope queries and an NLI-style claim token grounding evaluator.\n",
    "5. **10 Benchmark Q&A Evaluation:** Includes full execution of 10 representative test questions with exact citations and quantitative faithfulness scoring."
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 1. Setup & Environment Initialization"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "import os\n",
    "os.environ['USE_TF'] = '0'\n",
    "os.environ['USE_TORCH'] = '1'\n",
    "\n",
    "import json\n",
    "import pandas as pd\n",
    "import numpy as np\n",
    "from rag_engine import HybridRAGSystem, MultiFormatLoader\n",
    "import generate_dataset\n",
    "\n",
    "# Ensure dataset files exist\n",
    "generate_dataset.make_data_dir()\n",
    "generate_dataset.generate_pdf()\n",
    "generate_dataset.generate_sop()\n",
    "generate_dataset.generate_excel()\n",
    "generate_dataset.generate_csv()\n",
    "print(\"All dataset files generated in data/\")"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 2. Ingesting Documents & Exploring Chunking Logic\n",
    "\n",
    "### Multi-Format Chunking Strategy:\n",
    "- **PDF Documents:** Page-level text extraction with section header detection. Sliding window chunking (450 chars with 80 overlap).\n",
    "- **SoP Protocols:** Section header preserving (`#`, `##`, `###`) sliding window chunking (500 chars with 100 overlap).\n",
    "- **Excel Spreadsheets:** Sheet-by-sheet row synthesis into natural language text blocks.\n",
    "- **CSV Files:** Column-header key-value pair synthesis per row record."
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "rag = HybridRAGSystem()\n",
    "rag.ingest_directory('data')\n",
    "\n",
    "print(f\"Total Ingested Chunks: {len(rag.chunks)}\\n\")\n",
    "# Display sample chunks from each format\n",
    "sample_chunks = {}\n",
    "for c in rag.chunks:\n",
    "    if c.file_type not in sample_chunks:\n",
    "        sample_chunks[c.file_type] = c\n",
    "\n",
    "for ftype, chunk in sample_chunks.items():\n",
    "    print(f\"=== SAMPLE {ftype} CHUNK ===\")\n",
    "    print(f\"Source: {chunk.source_file} | Section: {chunk.section_header} | Loc: {chunk.page_or_sheet}\")\n",
    "    print(f\"Enriched Text:\\n{chunk.enriched_text[:200]}...\\n\")"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 3. Hybrid Vector & Keyword Search Engine (Dense + BM25 RRF)\n",
    "\n",
    "### Reciprocal Rank Fusion (RRF) Formula:\n",
    "$$\\text{RRF\\_Score}(d) = \\frac{1}{60 + R_{\\text{dense}}(d)} + \\frac{1}{60 + R_{\\text{bm25}}(d)}$$\n",
    "\n",
    "This hybrid approach ensures high recall on semantic concepts while retaining high precision for domain acronyms (`NDMA`, `SOP-4`, `USAR`, `HAZMAT`)."
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "test_query = \"What specific personal protective equipment (PPE) is mandated for Hazmat search and rescue teams?\"\n",
    "retrieved = rag.retrieve(test_query, top_k=3)\n",
    "\n",
    "print(f\"Query: '{test_query}'\\n\")\n",
    "for i, (chunk, score, meta) in enumerate(retrieved, start=1):\n",
    "    print(f\"Rank #{i} | RRF Score: {score:.4f} | Cosine Sim: {meta['dense_cosine_sim']:.4f} | BM25 Score: {meta['bm25_score']:.2f}\")\n",
    "    print(f\"File: {chunk.source_file} | Location: {chunk.page_or_sheet}\")\n",
    "    print(f\"Snippet: {chunk.text[:150]}...\\n\")"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 4. Hallucination Checks & Refusal Guardrails\n",
    "\n",
    "### Refusal Guardrail:\n",
    "If the maximum cosine similarity across retrieved chunks is $< 0.32$, the query is classified as out-of-scope and safely refused:\n",
    "`\"The requested information is not present in the ingested disaster management guidelines.\"`\n",
    "\n",
    "### Faithfulness Evaluator:\n",
    "Evaluates what percentage of generated claim tokens directly match the retrieved context text."
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "# Test In-Scope Query\n",
    "res_in = rag.query(\"What are the four official stages of cyclone warnings?\")\n",
    "print(\"=== IN-SCOPE QUERY ===\")\n",
    "print(\"Answer:\", res_in[\"answer\"])\n",
    "print(\"Faithfulness Score:\", res_in[\"faithfulness_score\"], \"%\")\n",
    "print(\"Refusal:\", res_in[\"refusal\"])\n",
    "\n",
    "print(\"\\n\" + \"=\"*40 + \"\\n\")\n",
    "\n",
    "# Test Out-of-Scope Query (Refusal Check)\n",
    "res_out = rag.query(\"What protocol should be followed if nuclear radiation levels exceed 5 mSv/hr near a reactor?\")\n",
    "print(\"=== OUT-OF-SCOPE QUERY (REFUSAL CHECK) ===\")\n",
    "print(\"Answer:\", res_out[\"answer\"])\n",
    "print(\"Refusal:\", res_out[\"refusal\"])\n",
    "print(\"Confidence Score:\", res_out[\"confidence_score\"])"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 5. 10 Sample Question & Answer Outputs Benchmark\n",
    "\n",
    "Running the evaluation suite on 10 representative test questions spanning **PDF**, **SoP**, **Excel**, **CSV**, and **Refusal Guardrail**."
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "import evaluate_rag\n",
    "evaluate_rag.run_evaluation()\n",
    "\n",
    "with open('sample_10_qa_outputs.md', 'r', encoding='utf-8') as f:\n",
    "    md_output = f.read()\n",
    "\n",
    "from IPython.display import display, Markdown\n",
    "display(Markdown(md_output))"
   ]
  }
 ],
 "metadata": {
  "language_info": {
   "name": "python"
  }
 },
 "nbformat": 4,
 "nbformat_minor": 2
}

with open("disaster_rag_assistant.ipynb", "w", encoding="utf-8") as f:
    json.dump(notebook, f, indent=2)

print("Created disaster_rag_assistant.ipynb successfully!")
