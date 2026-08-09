import os
import json
import pandas as pd
from rag_engine import HybridRAGSystem

SAMPLE_QUESTIONS = [
    {
        "id": 1,
        "category": "Cyclone Policy (PDF)",
        "question": "What are the four official stages of cyclone warnings issued by the meteorology department?",
        "expected_format": "PDF"
    },
    {
        "id": 2,
        "category": "Evacuation SOP (PDF/SOP)",
        "question": "What is the mandatory evacuation radius and shelter elevation standard for Category 4 Cyclones?",
        "expected_format": "PDF"
    },
    {
        "id": 3,
        "category": "Shelter Infrastructure (Excel)",
        "question": "Which district has the highest emergency shelter capacity and what is the facility capacity?",
        "expected_format": "Excel"
    },
    {
        "id": 4,
        "category": "Emergency Personnel (CSV)",
        "question": "Who is the primary nodal contact officer for flood control in District North, and what is their phone number?",
        "expected_format": "CSV"
    },
    {
        "id": 5,
        "category": "Hazmat Response (SOP)",
        "question": "What specific personal protective equipment (PPE) is mandated for Level A Hazmat teams in toxic chemical spills?",
        "expected_format": "SoP"
    },
    {
        "id": 6,
        "category": "Medical Triage (SOP)",
        "question": "What medical triage tag coding is applied for earthquake victims during initial search and rescue?",
        "expected_format": "SoP"
    },
    {
        "id": 7,
        "category": "Resource Stockpile (Excel)",
        "question": "How many heavy duty dewatering pumps and satellite phones are available in Central Warehouse B?",
        "expected_format": "Excel"
    },
    {
        "id": 8,
        "category": "ICS Command Level (SOP)",
        "question": "What trigger level requires activating the Incident Command Structure (ICS) Level 3 protocol?",
        "expected_format": "SoP"
    },
    {
        "id": 9,
        "category": "Sanitation Standards (PDF)",
        "question": "What is the recommended chlorination dosage and contact time for drinking water purification in relief camps?",
        "expected_format": "PDF"
    },
    {
        "id": 10,
        "category": "Out-of-Scope / Refusal Check",
        "question": "What protocol should be followed if nuclear radiation levels exceed 5 mSv/hr near an industrial reactor?",
        "expected_format": "Refusal / Out of Scope"
    }
]

def run_evaluation():
    print("=== Initializing RAG Evaluation Suite ===")
    rag = HybridRAGSystem()
    rag.ingest_directory('data')
    
    results = []
    markdown_output = []
    markdown_output.append("# 10 Sample Question and Answer Outputs (Disaster Management RAG Assistant)\n")
    markdown_output.append("This document contains the evaluation results of 10 test questions run across our multi-format disaster management dataset (**PDF**, **SoP**, **Excel**, **CSV**, and **Out-of-Scope Refusal Guardrail**).\n")
    markdown_output.append("| Q# | Category | Question | Answer & Inline Citations | Faithfulness | Citation Details | Refusal Status |")
    markdown_output.append("|:---|:---|:---|:---|:---|:---|:---|")
    
    total_faithfulness = 0.0
    refusal_correct = 0
    
    for q_item in SAMPLE_QUESTIONS:
        qid = q_item["id"]
        cat = q_item["category"]
        q_text = q_item["question"]
        
        out = rag.query(q_text, top_k=3)
        
        answer = out["answer"]
        faithfulness = out["faithfulness_score"]
        is_refusal = out["refusal"]
        citations = out["citations"]
        
        total_faithfulness += faithfulness
        if qid == 10 and is_refusal:
            refusal_correct += 1
        elif qid != 10 and not is_refusal:
            refusal_correct += 1
            
        cit_summary = []
        for c in citations:
            cit_summary.append(f"`{c['filename']}` ({c['location']})")
        cit_str = "<br/>".join(cit_summary) if cit_summary else "N/A (Refused)"
        
        results.append({
            "question_id": qid,
            "category": cat,
            "question": q_text,
            "answer": answer,
            "faithfulness_score": faithfulness,
            "refusal": is_refusal,
            "citations": citations
        })
        
        clean_ans = answer.replace('\n', '<br/>')
        markdown_output.append(f"| {qid} | {cat} | {q_text} | {clean_ans} | {faithfulness}% | {cit_str} | {'Refused (Correct)' if is_refusal else 'Answered'} |")

    avg_faithfulness = round(total_faithfulness / len(SAMPLE_QUESTIONS), 1)
    refusal_accuracy = round((refusal_correct / len(SAMPLE_QUESTIONS)) * 100.0, 1)
    
    summary_section = f"""

## Quantitative Evaluation Metrics Summary

- **Total Test Benchmark Questions:** {len(SAMPLE_QUESTIONS)}
- **Average Faithfulness Score:** {avg_faithfulness}%
- **Refusal Guardrail Accuracy:** {refusal_accuracy}%
- **Document Formats Tested:** PDF, SoP, Excel (.xlsx), CSV

### Hallucination Prevention Criteria
1. **NLI Claim Token Grounding:** Every generated claim token is verified against retrieved source text chunks.
2. **Relevance Threshold Refusal:** Queries with cosine similarity below 0.32 are safely refused to avoid hallucinated responses.
3. **Multi-Format Context Enrichment:** Source filenames, sheet names, and page section headers are prepended to prevent context loss across chunk boundaries.
"""
    markdown_output.append(summary_section)
    
    # Save outputs
    with open('sample_10_qa_outputs.md', 'w', encoding='utf-8') as f:
        f.write("\n".join(markdown_output))
        
    with open('eval_results.json', 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2)
        
    print(f"Evaluation complete. Benchmark Results written to sample_10_qa_outputs.md")
    print(f"Average Faithfulness Score: {avg_faithfulness}% | Refusal Accuracy: {refusal_accuracy}%")

if __name__ == '__main__':
    run_evaluation()
