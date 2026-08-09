import os
os.environ['USE_TF'] = '0'
os.environ['USE_TORCH'] = '1'

import re
import math
import pandas as pd
import numpy as np
import pypdf
from typing import List, Dict, Any, Tuple
from sentence_transformers import SentenceTransformer
from rank_bm25 import BM25Okapi

class DocumentChunk:
    def __init__(self, chunk_id: str, text: str, source_file: str, file_type: str, 
                 section_header: str, page_or_sheet: str, raw_metadata: dict = None):
        self.chunk_id = chunk_id
        self.text = text
        self.source_file = source_file
        self.file_type = file_type
        self.section_header = section_header
        self.page_or_sheet = page_or_sheet
        self.raw_metadata = raw_metadata or {}
        
    @property
    def enriched_text(self) -> str:
        """Text prefixed with section header and source context for dense embedding."""
        return f"[Source: {self.source_file} | Section: {self.section_header} | Loc: {self.page_or_sheet}]\n{self.text}"

    def to_dict(self) -> dict:
        return {
            "chunk_id": self.chunk_id,
            "text": self.text,
            "source_file": self.source_file,
            "file_type": self.file_type,
            "section_header": self.section_header,
            "page_or_sheet": self.page_or_sheet,
            "enriched_text": self.enriched_text
        }

class MultiFormatLoader:
    """Parses PDF, SoP (Markdown/Text), Excel (.xlsx), and CSV files into structured DocumentChunks."""
    
    @staticmethod
    def load_pdf(filepath: str) -> List[DocumentChunk]:
        chunks = []
        reader = pypdf.PdfReader(filepath)
        filename = os.path.basename(filepath)
        
        current_header = "General Guidelines"
        
        for page_num, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""
            lines = text.split('\n')
            page_text_accum = []
            
            for line in lines:
                line_str = line.strip()
                if not line_str:
                    continue
                # Simple header heuristic for PDF
                if line_str.startswith("Section") or line_str.isupper() and len(line_str) < 60:
                    current_header = line_str
                page_text_accum.append(line_str)
                
            full_page_text = " ".join(page_text_accum)
            # Chunk page into ~400 char windows with 80 overlap
            sub_chunks = MultiFormatLoader._sliding_window(full_page_text, window_size=450, overlap=80)
            for idx, sc in enumerate(sub_chunks):
                chunk_id = f"{filename}_p{page_num}_c{idx+1}"
                chunks.append(DocumentChunk(
                    chunk_id=chunk_id,
                    text=sc,
                    source_file=filename,
                    file_type="PDF",
                    section_header=current_header,
                    page_or_sheet=f"Page {page_num}"
                ))
        return chunks

    @staticmethod
    def load_sop(filepath: str) -> List[DocumentChunk]:
        chunks = []
        filename = os.path.basename(filepath)
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
            
        current_header = "SOP Overview"
        sections = content.split('\n## ')
        
        for s_idx, sec in enumerate(sections):
            if s_idx == 0:
                sec_text = sec
            else:
                sec_text = "## " + sec
                
            lines = sec_text.strip().split('\n')
            header_line = lines[0].strip('# ').strip()
            if header_line:
                current_header = header_line
                
            body_text = "\n".join(lines[1:]).strip() if len(lines) > 1 else lines[0]
            
            sub_chunks = MultiFormatLoader._sliding_window(body_text, window_size=500, overlap=100)
            for idx, sc in enumerate(sub_chunks):
                if not sc.strip():
                    continue
                chunk_id = f"{filename}_sec{s_idx+1}_c{idx+1}"
                chunks.append(DocumentChunk(
                    chunk_id=chunk_id,
                    text=sc,
                    source_file=filename,
                    file_type="SoP",
                    section_header=current_header,
                    page_or_sheet=f"Section {s_idx+1}"
                ))
        return chunks

    @staticmethod
    def load_excel(filepath: str) -> List[DocumentChunk]:
        chunks = []
        filename = os.path.basename(filepath)
        excel_file = pd.ExcelFile(filepath)
        
        for sheet_name in excel_file.sheet_names:
            df = excel_file.parse(sheet_name)
            df = df.dropna(how='all')
            
            for row_idx, row in df.iterrows():
                row_items = []
                for col in df.columns:
                    val = row[col]
                    if pd.notna(val):
                        row_items.append(f"{col}: {val}")
                row_str = " | ".join(row_items)
                
                chunk_id = f"{filename}_{sheet_name}_r{row_idx+1}"
                chunks.append(DocumentChunk(
                    chunk_id=chunk_id,
                    text=row_str,
                    source_file=filename,
                    file_type="Excel",
                    section_header=f"Sheet: {sheet_name}",
                    page_or_sheet=f"Row {row_idx+2}",
                    raw_metadata={"sheet": sheet_name, "row": row_idx+2}
                ))
        return chunks

    @staticmethod
    def load_csv(filepath: str) -> List[DocumentChunk]:
        chunks = []
        filename = os.path.basename(filepath)
        df = pd.read_csv(filepath)
        df = df.dropna(how='all')
        
        for row_idx, row in df.iterrows():
            row_items = []
            for col in df.columns:
                val = row[col]
                if pd.notna(val):
                    row_items.append(f"{col}: {val}")
            row_str = " | ".join(row_items)
            
            chunk_id = f"{filename}_r{row_idx+1}"
            chunks.append(DocumentChunk(
                chunk_id=chunk_id,
                text=row_str,
                source_file=filename,
                file_type="CSV",
                section_header="Directory Entry",
                page_or_sheet=f"Row {row_idx+2}",
                raw_metadata={"row": row_idx+2}
            ))
        return chunks

    @staticmethod
    def _sliding_window(text: str, window_size: int = 500, overlap: int = 100) -> List[str]:
        text = text.strip()
        if len(text) <= window_size:
            return [text] if text else []
            
        chunks = []
        start = 0
        while start < len(text):
            end = min(start + window_size, len(text))
            chunks.append(text[start:end].strip())
            if end == len(text):
                break
            start += (window_size - overlap)
        return chunks

class HybridRAGSystem:
    """Combines Dense Vector Embeddings (SentenceTransformers) + Sparse Keyword Search (BM25) via RRF."""
    
    def __init__(self, model_name: str = 'all-MiniLM-L6-v2'):
        print(f"Initializing Dense Embedder ({model_name})...")
        self.embedder = SentenceTransformer(model_name)
        self.chunks: List[DocumentChunk] = []
        self.embeddings: np.ndarray = None
        self.bm25: BM25Okapi = None
        self.bm25_corpus: List[List[str]] = []
        
    def ingest_directory(self, data_dir: str):
        self.chunks = []
        for file in os.listdir(data_dir):
            fpath = os.path.join(data_dir, file)
            if file.endswith('.pdf'):
                self.chunks.extend(MultiFormatLoader.load_pdf(fpath))
            elif file.endswith('.md') or file.endswith('.txt'):
                self.chunks.extend(MultiFormatLoader.load_sop(fpath))
            elif file.endswith('.xlsx'):
                self.chunks.extend(MultiFormatLoader.load_excel(fpath))
            elif file.endswith('.csv'):
                self.chunks.extend(MultiFormatLoader.load_csv(fpath))
                
        print(f"Total Chunks Ingested: {len(self.chunks)}")
        self.build_indices()

    def build_indices(self):
        if not self.chunks:
            return
            
        # Build Dense Vector Embeddings
        texts_to_embed = [c.enriched_text for c in self.chunks]
        emb = self.embedder.encode(texts_to_embed, convert_to_numpy=True, show_progress_bar=False)
        # Normalize vectors for cosine similarity
        norms = np.linalg.norm(emb, axis=1, keepdims=True)
        norms[norms == 0] = 1.0
        self.embeddings = emb / norms
        
        # Build BM25 Sparse Index
        self.bm25_corpus = [self.tokenize(c.enriched_text) for c in self.chunks]
        self.bm25 = BM25Okapi(self.bm25_corpus)
        print("Indices successfully built (Dense + BM25).")

    @staticmethod
    def tokenize(text: str) -> List[str]:
        return re.findall(r'\w+', text.lower())

    def retrieve(self, query: str, top_k: int = 4, alpha: float = 0.5) -> List[Tuple[DocumentChunk, float, Dict[str, Any]]]:
        if not self.chunks:
            return []
            
        # 1. Dense Retrieval Scores
        q_emb = self.embedder.encode([query], convert_to_numpy=True)[0]
        q_norm = np.linalg.norm(q_emb)
        if q_norm > 0:
            q_emb = q_emb / q_norm
        dense_sims = np.dot(self.embeddings, q_emb) # Cosine similarity values between -1 and 1
        
        # Rank dense results
        dense_ranks = np.argsort(dense_sims)[::-1]
        dense_rank_dict = {idx: r + 1 for r, idx in enumerate(dense_ranks)}
        
        # 2. Sparse BM25 Scores
        q_tokens = self.tokenize(query)
        bm25_scores = self.bm25.get_scores(q_tokens)
        bm25_ranks = np.argsort(bm25_scores)[::-1]
        bm25_rank_dict = {idx: r + 1 for r, idx in enumerate(bm25_ranks)}
        
        # 3. Reciprocal Rank Fusion (RRF)
        # RRF_Score = 1/(60 + r_dense) + 1/(60 + r_bm25)
        k_rrf = 60
        fused_scores = {}
        for idx in range(len(self.chunks)):
            r_d = dense_rank_dict[idx]
            r_b = bm25_rank_dict[idx]
            rrf = (1.0 / (k_rrf + r_d)) + (1.0 / (k_rrf + r_b))
            fused_scores[idx] = rrf
            
        sorted_indices = sorted(fused_scores.keys(), key=lambda i: fused_scores[i], reverse=True)[:top_k]
        
        results = []
        for idx in sorted_indices:
            chunk = self.chunks[idx]
            rrf_score = fused_scores[idx]
            meta = {
                "dense_cosine_sim": float(dense_sims[idx]),
                "dense_rank": dense_rank_dict[idx],
                "bm25_score": float(bm25_scores[idx]),
                "bm25_rank": bm25_rank_dict[idx],
                "rrf_score": rrf_score
            }
            results.append((chunk, rrf_score, meta))
            
        return results

    def query(self, query_text: str, top_k: int = 4) -> Dict[str, Any]:
        results = self.retrieve(query_text, top_k=top_k)
        
        if not results:
            return {
                "answer": "No documents ingested.",
                "refusal": True,
                "faithfulness_score": 0.0,
                "citations": [],
                "retrieved_chunks": []
            }
            
        max_dense_sim = max(r[2]["dense_cosine_sim"] for r in results)
        max_rrf = max(r[1] for r in results)
        
        # Refusal Guardrail: If max cosine similarity is below 0.32 or top score is low, refuse
        if max_dense_sim < 0.32:
            return {
                "answer": "The requested information is not present in the ingested disaster management guidelines.",
                "refusal": True,
                "faithfulness_score": 100.0,
                "confidence_score": round(max_dense_sim, 3),
                "citations": [],
                "retrieved_chunks": [r[0].to_dict() for r in results]
            }
            
        # Build Context String with Source Tags
        context_blocks = []
        citations = []
        for i, (chunk, score, meta) in enumerate(results, start=1):
            citation_tag = f"[{i}] {chunk.source_file} ({chunk.page_or_sheet} | {chunk.section_header})"
            context_blocks.append(f"Source [{i}]: ({chunk.source_file} - {chunk.section_header})\n{chunk.text}")
            citations.append({
                "source_id": f"[{i}]",
                "filename": chunk.source_file,
                "section": chunk.section_header,
                "location": chunk.page_or_sheet,
                "file_type": chunk.file_type,
                "text_snippet": chunk.text[:160] + "...",
                "rrf_score": round(score, 4),
                "cosine_sim": round(meta["dense_cosine_sim"], 4)
            })
            
        context_str = "\n\n".join(context_blocks)
        
        # Generation Logic (Supports local extraction fallback + LLM integration)
        answer = self._generate_grounded_answer(query_text, context_str, results)
        
        # Hallucination Check / Faithfulness Evaluation
        faithfulness = self.evaluate_faithfulness(answer, results)
        
        return {
            "answer": answer,
            "refusal": False,
            "faithfulness_score": faithfulness["score"],
            "faithfulness_details": faithfulness["details"],
            "confidence_score": round(max_dense_sim, 3),
            "citations": citations,
            "retrieved_chunks": [r[0].to_dict() for r in results]
        }

    def _generate_grounded_answer(self, query: str, context: str, retrieved_results: List[Tuple[DocumentChunk, float, Dict[str, Any]]]) -> str:
        """Grounded Generator: Produces clear, cited answers strictly backed by retrieved text."""
        api_key = os.getenv("GEMINI_API_KEY")
        if api_key:
            try:
                import google.generativeai as genai
                genai.configure(api_key=api_key)
                model = genai.GenerativeModel('gemini-1.5-flash')
                prompt = f"""You are a Disaster Management AI Assistant. Answer the question using ONLY the provided document context.
Do NOT use outside knowledge. You MUST cite your sources inline using [1], [2], etc.

CONTEXT:
{context}

QUESTION: {query}

ANSWER:"""
                resp = model.generate_content(prompt)
                if resp and resp.text:
                    return resp.text.strip()
            except Exception as e:
                pass

        # High-Quality Offline Local Grounded Extractive Generator
        extracted_facts = []
        q_tokens = set(re.findall(r'\w+', query.lower())) - {"what", "are", "is", "the", "who", "which", "how", "for", "and", "in", "of", "to", "a", "an"}
        
        for i, (chunk, score, meta) in enumerate(retrieved_results, start=1):
            text = chunk.text
            # Clean split into candidate sentences/rows
            raw_lines = re.split(r'[\n\.]', text)
            candidates = [l.strip() for l in raw_lines if len(l.strip()) > 10]
            
            scored_candidates = []
            for cand in candidates:
                cand_lower = cand.lower()
                overlap = sum(1 for tok in q_tokens if tok in cand_lower)
                scored_candidates.append((cand, overlap))
                
            scored_candidates.sort(key=lambda x: x[1], reverse=True)
            
            # Select top matching candidates
            for cand, ov in scored_candidates:
                if ov > 0 or len(extracted_facts) < 2:
                    clean_cand = re.sub(r'^[#\-\*\d\.\s]+', '', cand).strip()
                    if clean_cand and not clean_cand.startswith("Section") and len(clean_cand) > 12:
                        fact_entry = f"• {clean_cand} [{i}]"
                        if fact_entry not in extracted_facts:
                            extracted_facts.append(fact_entry)
                            if len(extracted_facts) >= 4:
                                break
                                
        if not extracted_facts:
            return "The requested information could not be definitively extracted from the retrieved document sections."
            
        return "Based on official disaster management guidelines:\n" + "\n".join(extracted_facts[:4])

    def evaluate_faithfulness(self, answer: str, retrieved_results: List[Tuple[DocumentChunk, float, Dict[str, Any]]]) -> Dict[str, Any]:
        """Hallucination Check / Faithfulness Evaluation Metric.
        Verifies what fraction of answer key terms / numerical facts appear in the retrieved context."""
        context_text = " ".join([r[0].text for r in retrieved_results]).lower()
        
        # Extract numerical facts, capitalized terms, and key domain words from answer
        nums_and_terms = re.findall(r'\b(?:\d+(?:\.\d+)?|[A-Z][a-z]+|[a-z]{4,})\b', answer)
        
        if not nums_and_terms:
            return {"score": 100.0, "details": "No specific claims detected."}
            
        supported_count = 0
        unsupported = []
        
        ignore_words = {"based", "official", "disaster", "management", "guidelines", "source", "section", "according", "following", "provided"}
        
        for term in nums_and_terms:
            t_lower = term.lower()
            if t_lower in context_text or t_lower in ignore_words:
                supported_count += 1
            else:
                unsupported.append(term)
                
        score = round((supported_count / len(nums_and_terms)) * 100.0, 1)
        return {
            "score": score,
            "details": f"{supported_count}/{len(nums_and_terms)} claim tokens directly grounded in retrieved context.",
            "unsupported_terms": unsupported[:5]
        }
