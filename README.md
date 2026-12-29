# RBI Regulatory Intelligence

An evidence-backed regulatory question-answering system built around the **RBI Digital Lending Directions, 2025**.

The system retrieves relevant regulatory provisions, generates structured answers with clause-level citations, considers the applicable date of provisions, and identifies when the supplied document does not contain enough information to answer a question.

## Problem

Regulatory documents are lengthy, interconnected, and often difficult to navigate. A conventional PDF chatbot may retrieve vaguely related passages, generate unsupported interpretations, or cite provisions that do not substantiate its answer.

This project aims to make regulatory information retrieval more reliable through:

- Clause-aware document parsing and chunking.
- Hybrid retrieval combining semantic and keyword search.
- Reciprocal Rank Fusion (RRF) and cross-encoder reranking.
- Parent-clause expansion to preserve regulatory context.
- Structured answer generation with citations.
- Citation validation against the original clause text.
- Insufficient-context handling to reduce unsupported answers.
- As-of-date awareness for regulatory commencement provisions.

## Current Scope

The current corpus contains the **RBI Digital Lending Directions, 2025**.

The system is designed to answer questions grounded in this document. It does not claim to cover every RBI regulation, circular, or master direction.

## Architecture

```mermaid
flowchart TD
    F1["Groq LLM Inference"] --> F2["Structured Pydantic Output"]
    F2 --> G1{"Citation Validation<br/>Check clause references<br/>and supporting-text matches"}

    G1 -- "Valid" --> H(["Citation-Validated Regulatory Response"])
    G1 -. "Invalid: retry generation<br/>(same retrieved context, limited retries)" .-> F1
```

### Flow
```mermaid
flowchart TD
    A["RBI Regulatory PDF"]
    B["PDF Extraction"]
    C["Clause Parsing"]
    D["Child Chunking"]

    E["Dense Embeddings"]
    F["BM25 Index"]

    G["Pinecone Search"]
    H["Keyword Search"]

    I["Reciprocal Rank Fusion (RRF)"]
    J["Cross-Encoder Reranking"]
    K["Parent Expansion"]
    L["Commencement Context"]
    M["Structured LLM Output"]
    N["Citation Validation"]
    O["Regulatory Answer"]
    P["Streamlit UI"]

    A --> B --> C --> D

    D --> E
    D --> F

    E --> G
    F --> H

    G --> I
    H --> I

    I --> J --> K --> L --> M --> N --> O --> P
```

## Retrieval Pipeline

### 1. Document Processing

The regulatory PDF is parsed into structured parent clauses using PyMuPDF.

The parsed clauses retain metadata such as:

- Document ID
- Chapter
- Clause number
- Heading
- Page information
- Clause text

### 2. Child Chunking

Parent clauses are divided into smaller child chunks, preserving their relationship with the original clause.

This allows retrieval to operate on smaller, more focused passages without losing the ability to recover the complete regulatory provision.

### 3. Hybrid Retrieval

Two retrieval methods are combined:

- **Dense retrieval:** Sentence Transformers with `BAAI/bge-small-en-v1.5`, using Pinecone.
- **Sparse retrieval:** BM25 using `rank_bm25`.

Their rankings are combined using Reciprocal Rank Fusion.

### 4. Reranking

A cross-encoder reranks the fused candidates:

`cross-encoder/ms-marco-MiniLM-L-6-v2`

This helps prioritize passages that are more relevant to the complete query.

### 5. Parent Expansion

Retrieved child chunks are mapped back to their complete parent clauses.

This preserves the surrounding regulatory language needed for accurate interpretation and citation.

## Answer Generation and Validation

The generation layer uses Groq with `openai/gpt-oss-120b` and Pydantic structured output.

The answer schema separates:

- **Answer:** Direct response to the question.
- **Regulatory requirements:** Explicit requirements extracted from the document.
- **Interpretation:** Contextual explanation supported by citations.
- **Insufficient context:** Indicates when the supplied evidence cannot establish the complete answer.

### Citation Validation

A separate validation layer checks:

1. Whether the cited document and clause exist in the retrieved context.
2. Whether the quoted supporting text appears in the corresponding clause.
3. Whether the supporting text remains valid after whitespace and case normalization.

This is a deterministic textual validation step, not a guarantee of semantic entailment. A citation can exist while still failing to substantiate a particular claim.

### Regulatory Date Awareness

The system includes commencement information from the directions when generating answers.

This allows the model to consider whether a provision is in force on the requested as-of date, rather than treating publication and commencement as interchangeable.

## Technology Stack

| Component | Technology |
|---|---|
| Language | Python |
| PDF extraction | PyMuPDF |
| Embeddings | Sentence Transformers |
| Embedding model | BAAI/bge-small-en-v1.5 |
| Vector database | Pinecone |
| Keyword retrieval | BM25 / rank_bm25 |
| Ranking fusion | Reciprocal Rank Fusion |
| Reranking | Cross-Encoder |
| LLM | Groq / openai/gpt-oss-120b |
| Structured output | Pydantic |
| Workflow orchestration | LangGraph |
| Interface | Streamlit |


## Evaluation

The project includes separate retrieval and answer evaluation benchmarks.

### Retrieval Evaluation

Evaluated three retrieval configurations on a manually annotated benchmark of **46 regulatory queries**:

1. Dense retrieval using BGE-small-en-v1.5.
2. Hybrid retrieval combining BM25 and dense retrieval using Reciprocal Rank Fusion (RRF).
3. Hybrid retrieval with cross-encoder reranking.

| Metric | Dense | Hybrid | Hybrid + Reranker |
|---|---:|---:|---:|
| Hit Rate@5 | 93.48% | 93.48% | **95.65%** |
| Recall@5 | 93.48% | 92.39% | **95.65%** |
| Precision@5 | 20.00% | 19.57% | **20.43%** |
| MRR@5 | 0.8841 | 0.8902 | **0.9283** |

**Observations:**
- Hybrid retrieval achieved comparable performance to dense retrieval, with marginally higher MRR but slightly lower recall.
- Cross-encoder reranking achieved the strongest overall results, improving Hit Rate@5 to 95.65% and MRR@5 to 0.9283.
- Query-level error analysis identified both candidate-generation misses and ranking failures.
- Two queries remained unresolved across all three configurations.

Detailed results are stored in `data/evaluation/retrieval_comparison.json`.

### Answer Evaluation

A separate 25-question benchmark evaluates generated answers against expected regulatory points.

The evaluation considers:
- Semantic coverage of expected points.
- Whether covered points are supported by retrieved context.
- Citation validity.

An LLM-based evaluator assesses semantic coverage, while citation validity is checked programmatically.

**Evaluation limitation:** These metrics measure selected aspects of system performance. They do not establish complete legal or regulatory correctness.

## Project Structure

```text
rbi-regulatory-intelli/
├── app.py
├── data/
│   ├── evaluation/
│   │   ├── answer_test.json
│   │   └── retrieval_test.json
│   ├── processed/
│   │   ├── child_chunks.json
│   │   ├── child_embeddings.npy
│   │   ├── clauses.json
│   │   ├── document_registry.json
│   │   ├── embeddings.npy
│   │   └── pages.json
│   └── raw/
│       └── RBI_digital_lending_direction_2025.PDF
├── src/
│   ├── evaluation/
│   │   ├── answer_metrics.py
│   │   ├── compare_retrieval.py
│   │   ├── evaluate_answers.py
│   │   ├── schemas.py
│   │   └── __init__.py
│   ├── generation/
│   │   ├── llm.py
│   │   ├── schemas.py
│   │   ├── validation.py
│   │   └── __init__.py
│   ├── graph/
│   │   ├── nodes.py
│   │   ├── state.py
│   │   ├── test_graph.py
│   │   └── workflow.py
│   ├── ingestion/
│   │   ├── child_chunker.py
│   │   ├── child_index.py
│   │   ├── embed_children.py
│   │   ├── extract.py
│   │   └── __init__.py
│   ├── parsing/
│   │   ├── parser.py
│   │   └── __init__.py
│   └── retrieval/
│       ├── child_bm25.py
│       ├── child_hybrid.py
│       ├── child_search.py
│       ├── parent_context.py
│       ├── reranker.py
│       └── __init__.py
├── README.md
└── requirements.txt
```

## Setup

### Prerequisites

- Python
- Pinecone account and API key
- Groq API key

### Installation

Clone the repository and create a virtual environment:

```bash
git clone <repository-url>
cd <repository-directory>

python -m venv .venv
```

Activate the environment:

**Linux / macOS**

```bash
source .venv/bin/activate
```

**Windows**

```bash
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### Environment Variables

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key
PINECONE_API_KEY=your_pinecone_api_key
```

Ensure the Pinecone indexes are configured with the embedding dimension and metric expected by the project.

### Run the Application

```bash
streamlit run app.py
```

## Limitations

- The current corpus is limited to the RBI Digital Lending Directions, 2025.
- The system cannot reliably answer questions requiring provisions from documents that have not been ingested.
- Citation validation checks textual correspondence, not full legal entailment.
- LLM-generated answers and interpretations may still contain errors.
- Regulatory applicability depends on the correctness and completeness of the supplied commencement information.

This project is an experimental regulatory information retrieval system, not a substitute for official RBI publications or professional legal advice.

## Future Improvements

- Expand the corpus to include additional RBI circulars and directions.
- Improve semantic claim-to-citation validation.
- Add amendment and supersession tracking across documents.
- Improve evaluation with more challenging questions and explicit abstention cases.
- Provide richer clause-level source navigation in the interface.
