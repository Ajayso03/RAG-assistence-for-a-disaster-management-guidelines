# 🛡️ Disaster Management Guidelines — RAG Assistant

> **A multi-format Retrieval-Augmented Generation (RAG) system for answering disaster-management questions using grounded information from PDFs, SOPs, Excel spreadsheets, and CSV directories.**

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-App-FF4B4B?logo=streamlit\&logoColor=white)](https://streamlit.io/)
[![RAG](https://img.shields.io/badge/AI-Retrieval--Augmented%20Generation-purple)](#-system-architecture)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](#-license)

## 📌 Overview

**Disaster Management Guidelines RAG Assistant** is an AI-powered question-answering application designed to make disaster-management guidelines and operational resources easier to search and understand.

Instead of relying entirely on an LLM's pre-trained knowledge, the system retrieves relevant information from a locally ingested knowledge base and uses that context to generate grounded answers.

The knowledge base supports multiple document formats:

* 📄 PDF disaster-management guidelines
* 📋 Markdown/Text Standard Operating Procedures (SOPs)
* 📊 Excel resource inventories
* 📇 CSV emergency contact directories

The system combines **semantic vector retrieval** with **keyword-based BM25 retrieval**, then merges the results using **Reciprocal Rank Fusion (RRF)**. Retrieved information is passed to a grounded generation layer that produces answers with source citations.

The application also includes a **retrieval confidence threshold and refusal mechanism** to avoid answering questions when sufficient supporting information cannot be found.

---

## 🎯 Problem Statement

Disaster-management information is often distributed across different documents and formats. During emergency planning or response operations, users may need to quickly find information such as:

* Cyclone warning stages
* Evacuation requirements
* Emergency shelter capacity
* Available disaster-response equipment
* Emergency contact information
* HAZMAT response procedures
* Medical triage protocols
* Incident Command Structure (ICS) activation levels
* Water purification and sanitation guidelines

Traditional keyword search can struggle with natural-language questions, while a standalone LLM can generate unsupported or hallucinated information.

This project addresses the problem by combining:

**Document Retrieval + Semantic Search + Keyword Search + LLM Generation + Citation + Refusal Guardrails**

---

# 🧠 Key Features

### 1. Multi-Format Document Ingestion

The system can process:

| Format         | Processing                      |
| -------------- | ------------------------------- |
| PDF            | Page-aware text extraction      |
| Markdown / TXT | Section-aware SOP parsing       |
| XLSX           | Sheet and row-based extraction  |
| CSV            | Row-based structured extraction |

Each piece of information is converted into a structured `DocumentChunk` containing metadata such as:

* Source filename
* File type
* Section/header
* Page or spreadsheet row
* Original text
* Chunk ID

This metadata is later used for source attribution and citations.

---

### 2. Hybrid Retrieval

The retrieval pipeline combines two complementary approaches.

#### Dense Semantic Retrieval

The system uses:

**`all-MiniLM-L6-v2`**

to convert document chunks and queries into vector embeddings.

This allows the system to identify semantically related information even when the wording of the query differs from the source document.

#### Sparse Keyword Retrieval

The system also uses:

**BM25 Okapi**

for traditional keyword-based retrieval.

This is particularly useful for queries containing:

* Technical terminology
* Names
* Numbers
* Equipment identifiers
* Acronyms
* Specific disaster-management terminology

---

### 3. Reciprocal Rank Fusion

The dense and sparse retrieval results are combined using **Reciprocal Rank Fusion (RRF)**.

The implementation uses:

```text
RRF Score =
1 / (60 + Dense Rank)
+
1 / (60 + BM25 Rank)
```

Using both retrieval approaches improves robustness compared with depending on semantic or keyword retrieval alone.

---

### 4. Grounded LLM Generation

When a Gemini API key is available, the system uses:

**Gemini 1.5 Flash**

to generate the final answer.

The generation prompt instructs the model to:

* Use only retrieved document context
* Avoid outside knowledge
* Provide inline citations
* Answer using the supplied sources

If the Gemini API is unavailable, the system falls back to a local extractive generation approach.

This makes the application usable even without depending entirely on an external LLM API.

---

### 5. Hallucination / Refusal Guardrail

One of the most important features of the system is its ability to **refuse unsupported questions**.

Before generating an answer, the system checks the semantic similarity of retrieved documents.

If the highest dense similarity is below the configured threshold, the system returns a refusal instead of attempting to generate an unsupported answer.

Example:

```text
The requested information is not present in the ingested
disaster management guidelines.
```

This is particularly important for safety-sensitive domains where confidently generating an unsupported answer can be worse than refusing to answer.

---

### 6. Source Citations

Answers contain citations pointing back to the retrieved documents.

Citation metadata includes:

* Source file
* Section
* Page / sheet / row
* File type
* Retrieval score
* Semantic similarity

This makes the generated response easier to verify against the original knowledge base.

---

### 7. Faithfulness Evaluation

The RAG pipeline includes a post-generation faithfulness evaluation.

The system evaluates the generated answer against the retrieved chunks and produces a faithfulness score along with supporting details.

This provides an additional layer for identifying potentially unsupported responses.

---

# 🏗️ System Architecture

```text
                    ┌──────────────────────┐
                    │      User Query      │
                    └──────────┬───────────┘
                               │
                               ▼
                    ┌──────────────────────┐
                    │    Query Processing  │
                    └──────────┬───────────┘
                               │
              ┌────────────────┴────────────────┐
              │                                 │
              ▼                                 ▼
   ┌─────────────────────┐          ┌─────────────────────┐
   │ Dense Retrieval     │          │ Sparse Retrieval    │
   │                     │          │                     │
   │ MiniLM Embeddings   │          │ BM25 Okapi          │
   │ Cosine Similarity   │          │ Keyword Matching    │
   └──────────┬──────────┘          └──────────┬──────────┘
              │                                 │
              └────────────────┬────────────────┘
                               ▼
                    ┌──────────────────────┐
                    │ Reciprocal Rank      │
                    │ Fusion (RRF)         │
                    └──────────┬───────────┘
                               │
                               ▼
                    ┌──────────────────────┐
                    │ Top-K Relevant       │
                    │ Document Chunks      │
                    └──────────┬───────────┘
                               │
                               ▼
                    ┌──────────────────────┐
                    │ Similarity /         │
                    │ Confidence Check     │
                    └──────────┬───────────┘
                               │
                    ┌──────────┴──────────┐
                    │                     │
              Low Confidence        Sufficient Context
                    │                     │
                    ▼                     ▼
             ┌─────────────┐     ┌─────────────────────┐
             │   REFUSE    │     │ Grounded Generation │
             └─────────────┘     │ Gemini / Local      │
                                 └──────────┬──────────┘
                                            │
                                            ▼
                                 ┌─────────────────────┐
                                 │ Faithfulness Check  │
                                 └──────────┬──────────┘
                                            │
                                            ▼
                                 ┌─────────────────────┐
                                 │ Answer + Citations  │
                                 └─────────────────────┘
```

---

# 📚 Knowledge Base

The repository contains a project-specific disaster-management knowledge base consisting of multiple information sources.

### Current resources include:

```text
data/
├── NDMA_National_Cyclone_Management_Guidelines.pdf
├── SOP_Disaster_Response_Protocol.md
├── Disaster_Resource_Inventory.xlsx
└── Emergency_Contacts_Directory.csv
```

The dataset covers areas such as:

* Cyclone warning and evacuation
* Emergency shelter infrastructure
* Disaster-response resources
* Emergency personnel
* HAZMAT response
* Earthquake search and rescue
* Medical triage
* Flood response
* Incident Command Structure
* Water purification and sanitation

The repository also contains a script for generating the project dataset:

```text
generate_dataset.py
```

---

# 📂 Project Structure

```text
RAG-assistence-for-a-disaster-management-guidelines/
│
├── data/
│   ├── NDMA_National_Cyclone_Management_Guidelines.pdf
│   ├── SOP_Disaster_Response_Protocol.md
│   ├── Disaster_Resource_Inventory.xlsx
│   └── Emergency_Contacts_Directory.csv
│
├── app.py
├── rag_engine.py
├── evaluate_rag.py
├── generate_dataset.py
├── build_notebook.py
│
├── disaster_rag_assistant.ipynb
├── eval_results.json
├── sample_10_qa_outputs.md
│
├── README.md
└── .gitignore
```

### Important Files

| File                           | Purpose                                   |
| ------------------------------ | ----------------------------------------- |
| `app.py`                       | Streamlit user interface                  |
| `rag_engine.py`                | Core RAG pipeline                         |
| `evaluate_rag.py`              | Evaluation and benchmark suite            |
| `generate_dataset.py`          | Generates the sample knowledge-base files |
| `build_notebook.py`            | Notebook generation utility               |
| `disaster_rag_assistant.ipynb` | Interactive project notebook              |
| `eval_results.json`            | Stored evaluation results                 |
| `sample_10_qa_outputs.md`      | Sample benchmark questions and outputs    |

---

# ⚙️ Technology Stack

### Programming

* Python
* Pandas
* NumPy

### RAG / NLP

* Retrieval-Augmented Generation
* Sentence Transformers
* `all-MiniLM-L6-v2`
* BM25 Okapi
* Reciprocal Rank Fusion
* Cosine Similarity

### LLM

* Google Gemini
* Gemini 1.5 Flash

### Document Processing

* PyPDF
* Pandas
* OpenPyXL

### Frontend

* Streamlit
* Custom CSS

### Evaluation

* Retrieval evaluation
* Faithfulness scoring
* Citation validation
* Out-of-scope refusal testing

---

# 🚀 Getting Started

## 1. Clone the Repository

```bash
git clone https://github.com/Ajayso03/RAG-assistence-for-a-disaster-management-guidelines.git

cd RAG-assistence-for-a-disaster-management-guidelines
```

---

## 2. Create a Virtual Environment

### Windows

```bash
python -m venv venv

venv\Scripts\activate
```

### Linux / macOS

```bash
python3 -m venv venv

source venv/bin/activate
```

---

## 3. Install Dependencies

Install the required Python packages:

```bash
pip install streamlit pandas numpy pypdf sentence-transformers rank-bm25 openpyxl reportlab google-generativeai
```

---

# 🔑 Gemini API Configuration

The application can use Gemini for grounded answer generation.

Create a Gemini API key and configure it as an environment variable.

### Windows PowerShell

```powershell
$env:GEMINI_API_KEY="YOUR_API_KEY"
```

### Windows CMD

```cmd
set GEMINI_API_KEY=YOUR_API_KEY
```

### Linux / macOS

```bash
export GEMINI_API_KEY="YOUR_API_KEY"
```

> **Never commit your API key to GitHub.**

If `GEMINI_API_KEY` is not available, the RAG engine can fall back to its local extractive answer-generation mechanism.

---

# ▶️ Running the Application

Start the Streamlit application with:

```bash
streamlit run app.py
```

The application will open in your browser.

---

# 🖥️ Application Interface

The Streamlit application contains four main sections:

### 💬 1. RAG Chatbot

Ask natural-language questions about the disaster-management knowledge base.

Example:

```text
What are the four stages of cyclone warnings?
```

```text
Which district has the highest emergency shelter capacity?
```

```text
What PPE is required for Level A HAZMAT response?
```

---

### 📂 2. Ingestion Studio

Provides visibility into the documents and chunks ingested by the RAG system.

The application displays document statistics and the sources being used by the retrieval pipeline.

---

### 📊 3. 10 Q&A Benchmark

Runs a predefined set of questions designed to test retrieval and answer generation across different document types.

The benchmark includes:

* PDF questions
* SOP questions
* Excel questions
* CSV questions
* Out-of-scope/refusal questions

---

### 🧠 4. Architecture & Math

Provides an interactive explanation of the retrieval architecture and mathematical components such as:

* Cosine similarity
* BM25
* Reciprocal Rank Fusion
* Retrieval scoring
* Confidence thresholds

---

# 🧪 Evaluation

The project includes a dedicated evaluation script:

```bash
python evaluate_rag.py
```

The evaluation suite contains **10 test questions** covering different retrieval scenarios.

Examples include:

| Category               | Example                             |
| ---------------------- | ----------------------------------- |
| Cyclone Policy         | Cyclone warning stages              |
| Evacuation SOP         | Evacuation radius                   |
| Shelter Infrastructure | Emergency shelter capacity          |
| Emergency Personnel    | Nodal contact information           |
| HAZMAT Response        | Required PPE                        |
| Medical Triage         | START triage coding                 |
| Resource Stockpile     | Equipment availability              |
| ICS                    | Level 3 activation                  |
| Sanitation             | Water purification                  |
| Refusal Test           | Unsupported nuclear-radiation query |

The evaluation records:

* Generated answer
* Faithfulness score
* Citation information
* Refusal status
* Retrieved documents

---

# 🔍 Example RAG Query Flow

Suppose the user asks:

```text
Which district has the highest emergency shelter capacity?
```

### Step 1 — Query Embedding

The question is converted into an embedding using:

```text
all-MiniLM-L6-v2
```

### Step 2 — Dense Retrieval

The query embedding is compared against the document embeddings using cosine similarity.

### Step 3 — BM25 Retrieval

The query is also processed using keyword-based BM25 retrieval.

### Step 4 — RRF Fusion

The dense and sparse rankings are combined.

### Step 5 — Context Construction

The highest-ranked document chunks are assembled into the context.

### Step 6 — Confidence Check

The system checks whether the retrieved information is sufficiently relevant.

### Step 7 — Grounded Generation

The LLM receives:

```text
Question
+
Retrieved Context
+
Citation Instructions
```

### Step 8 — Final Answer

The system returns an answer with source references.

---

# 🛡️ Safety and Hallucination Control

Because disaster-management information can be operationally sensitive, the system is designed around a **grounded-answer-first** approach.

The assistant:

* Does not intentionally rely on general model knowledge when generating grounded answers.
* Uses retrieved documents as the primary source of truth.
* Includes source citations.
* Calculates retrieval confidence.
* Refuses questions when sufficient supporting information is unavailable.
* Performs a post-generation faithfulness evaluation.

### Example

For an unsupported question:

```text
What protocol should be followed if nuclear radiation levels exceed
5 mSv/hr near an industrial reactor?
```

the system is expected to refuse rather than fabricate a disaster-management procedure.

---

# 📈 Why Hybrid Retrieval?

Using only semantic search can sometimes miss exact technical terms, identifiers, or numbers.

Using only keyword search can miss semantically related questions.

This project therefore combines both:

```text
Dense Retrieval
      +
BM25 Keyword Retrieval
      ↓
Reciprocal Rank Fusion
      ↓
Better Candidate Ranking
```

This makes the retrieval layer more robust for a mixture of natural-language questions and technical disaster-management queries.

---

# 🧩 Design Decisions

### Why `all-MiniLM-L6-v2`?

It provides a relatively lightweight sentence-embedding model suitable for local semantic retrieval while producing compact 384-dimensional embeddings.

### Why BM25?

BM25 provides strong lexical matching for exact terminology, names, numbers, and technical phrases.

### Why RRF?

RRF provides a simple way to combine rankings from different retrieval methods without requiring their raw scores to be directly comparable.

### Why citations?

Citations improve transparency and allow users to trace an answer back to the retrieved source.

### Why refusal?

A RAG system should not assume that every question has an answer in its knowledge base. Refusal reduces the risk of unsupported generation.

---

# 🔮 Future Improvements

Potential improvements include:

* [ ] Persistent vector database such as FAISS, Chroma, or Qdrant
* [ ] Cross-encoder reranking
* [ ] Better document-aware chunking
* [ ] Query rewriting
* [ ] Multi-query retrieval
* [ ] Hybrid retrieval score tuning
* [ ] RAGAS-based evaluation
* [ ] More comprehensive hallucination detection
* [ ] Multilingual disaster-management support
* [ ] Speech-based interaction
* [ ] Real-time emergency data integration
* [ ] Role-based access control
* [ ] Production deployment
* [ ] Automated document versioning
* [ ] More extensive evaluation datasets

---

# ⚠️ Important Disclaimer

This repository is a **technical demonstration and educational RAG project**.

The included disaster-management documents and datasets are intended for demonstrating document retrieval, grounded generation, citation, and evaluation techniques. They should **not be treated as authoritative emergency instructions or as a replacement for official guidance from relevant government authorities, emergency services, disaster-management agencies, or trained professionals.**

For real-world emergencies, always follow the latest instructions from the appropriate official authorities.

---

# 👨‍💻 Author

**Ajay Soren**

B.Tech — Computer Science & Engineering, BIT Sindri

### Connect

* GitHub: [@Ajayso03](https://github.com/Ajayso03)
* LinkedIn: [Ajay Soren](https://www.linkedin.com/in/ajay-soren-aba96b198/)

---

## ⭐ If You Find This Project Useful

Consider giving the repository a ⭐ on GitHub and feel free to explore, modify, and improve the RAG pipeline.

**Built with Python, RAG, Hybrid Retrieval, Gemini, and Streamlit.**
