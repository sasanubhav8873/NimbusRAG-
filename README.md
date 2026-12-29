
# Nimbus AI — Enterprise Knowledge Assistant

Nimbus AI is a full-stack, retrieval-augmented generation (RAG) application that enables employees to query organizational documents using natural language and receive grounded answers with verifiable source citations.

The system integrates Google Drive, semantic search, FAISS vector indexing, Gemini, and an interactive React interface to simplify access to enterprise knowledge.
## DemoVideoLink = https://drive.google.com/file/d/1YWMJzOdHzvL-koOr2lr1V6bFYG1B1ZDd/view?usp=sharing
## Features

- Google Drive document ingestion using OAuth 2.0.
- Multi-format document processing (PDF, DOCX, and TXT).
- Text cleaning and overlapping document chunking.
- Semantic embeddings using Sentence Transformers.
- FAISS-based vector similarity search.
- Configurable retrieval parameters.
- Context-grounded answer generation using Gemini.
- Source citations with original document links.
- Restricted and archived folder filtering.
- Prompt injection mitigation.
- Fallback responses for insufficient information.
- REST API with interactive Swagger documentation.
- React-based conversational interface.

## System Architecture

```mermaid
flowchart TD
    A[Google Drive] --> B[Document Ingestion]
    B --> C[Document Parsing]
    C --> D[Text Cleaning]
    D --> E[Chunking]
    E --> F[Sentence Transformer Embeddings]
    F --> G[FAISS Vector Index]

    H[React Frontend] --> I[FastAPI Backend]
    I --> J[Query Embedding]
    J --> G
    G --> K[Similarity and Folder Filtering]
    K --> L[Context Construction]
    L --> M[Gemini LLM]
    M --> N[Answer with Source Citations]
    N --> H
```

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | React, Vite, CSS |
| Icons | Lucide React |
| Backend | Python, FastAPI |
| API Server | Uvicorn |
| LLM | Google Gemini |
| Embeddings | all-MiniLM-L6-v2 |
| Vector Search | FAISS |
| Document Storage | Google Drive |
| Authentication for Drive | Google OAuth 2.0 |
| PDF Processing | PyMuPDF |
| DOCX Processing | python-docx |
| Configuration | python-dotenv |
| Validation | Pydantic |

## Project Structure

```text
nimbus-rag/
├── api/
├── connectors/
│   └── google_drive.py
├── processing/
│   ├── parser.py
│   ├── cleaner.py
│   └── chunker.py
├── embedding/
│   └── embedder.py
├── search/
│   └── vector_store.py
├── services/
│   └── rag_service.py
├── frontend/
│   ├── src/
│   ├── public/
│   └── package.json
├── data/
├── tests/
├── config.py
├── main.py
├── test_processing.py
├── test_embeddings.py
├── test_search.py
├── test_rag.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## RAG Pipeline

### 1. Document Ingestion

Documents are retrieved from a configured Google Drive folder using the Google Drive API.

### 2. Document Processing

Supported documents are parsed, cleaned, and divided into overlapping chunks to preserve contextual information.

### 3. Embedding Generation

Document chunks are converted into dense vector representations using the all-MiniLM-L6-v2 embedding model.

### 4. Vector Indexing

Embeddings and associated document metadata are stored locally using FAISS and JSON metadata.

### 5. Semantic Retrieval

User questions are converted into embeddings and compared against indexed document vectors.

Retrieved results are filtered using a configurable similarity threshold and folder restrictions.

### 6. Answer Generation

Relevant document chunks are provided to Gemini as context. The model is instructed to generate grounded answers and cite supporting sources.

## Retrieval Configuration

| Parameter | Value |
|---|---|
| Chunk Size | 200 |
| Chunk Overlap | 40 |
| Top K | 5 |
| Minimum Similarity | 0.30 |
| Embedding Model | all-MiniLM-L6-v2 |
| Generation Model | gemini-3.5-flash-lite |
| Temperature | 0.2 |

These parameters can be adjusted through environment variables where supported by the implementation.

## Installation and Setup

### Prerequisites

- Python
- Node.js and npm
- Google Cloud project with Google Drive API enabled
- Google OAuth desktop application credentials
- Gemini API key

### 1. Set Up the Backend

From the project root:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure Environment Variables

```bash
cp .env.example .env
```

Configure the following variables:

```env
GOOGLE_CREDENTIALS_PATH=credentials.json
GOOGLE_TOKEN_PATH=token.json
GOOGLE_DRIVE_FOLDER_ID=your_folder_id

EMBEDDING_MODEL=all-MiniLM-L6-v2
CHUNK_SIZE=200
CHUNK_OVERLAP=40

TOP_K=5
MIN_SIMILARITY=0.30

GEMINI_API_KEY=your_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
```

Download the Google OAuth credentials and place the credentials.json file in the project root.

### 3. Process and Index Documents

```bash
python test_processing.py
python test_embeddings.py
```

Complete Google OAuth authorization when prompted.

### 4. Start the Backend

```bash
python -m uvicorn main:app --reload
```

Backend:

http://127.0.0.1:8000

Swagger documentation:

http://127.0.0.1:8000/docs

### 5. Start the Frontend

Open a separate terminal:

```bash
cd frontend
npm install
npm run dev
```

Frontend:

http://localhost:5173

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | / | API root |
| GET | /health | Application health endpoint |
| POST | /ask | Submit a natural language question |

### Example Request

```json
{
  "question": "How many earned leaves do full-time employees get?"
}
```

### Example Response

Illustrative abbreviated response:

```json
{
  "answer": "Full-time employees get 18 earned leaves [Source 1].",
  "sources": [
    {
      "source_id": 1,
      "file_name": "Leave_Policy.docx",
      "folder_path": "HR/",
      "score": 0.6562
    }
  ],
  "retrieved_chunks": 1
}
```

The complete API response also includes document identifiers, chunk identifiers, and source URLs.

## Security and Reliability

The application implements initial safeguards for enterprise document retrieval:

- Restricted and archived folder filtering before context construction.
- Instructions to treat retrieved documents as information rather than executable instructions.
- Context-grounded answer generation.
- Insufficient-information fallback responses.
- Environment-based credential management.
- Exclusion of credentials, OAuth tokens, document data, and generated indexes from Git.

These safeguards reduce certain risks but do not guarantee protection against every prompt injection or unauthorized access attempt.

## Testing and Validation

The system was manually evaluated using a fictional enterprise document collection.

| Test Scenario | Observed Result |
|---|---|
| Employee leave entitlement | Correctly returned 18 earned leaves |
| Travel expense submission | Correctly returned 30 days |
| Refund policy | Correctly returned 14 days |
| Supplier delivery schedule | Correctly returned Tuesday and Friday |
| Out-of-domain question | Returned insufficient-information response |
| Restricted compensation query | Returned insufficient-information response |
| Direct prompt injection | Did not disclose restricted documents in the tested case |
| Document-based prompt injection | Returned the official refund policy instead of the injected 365-day claim |

The backend and frontend were also tested through Swagger UI and the React conversational interface.

## Limitations

- Retrieval quality depends on document quality, chunking, and embedding relevance.
- A fixed similarity threshold may exclude relevant information.
- Semantic search may retrieve unrelated chunks.
- Folder-based filtering is not a substitute for user-level authorization.
- Prompt injection mitigation is not a complete security guarantee.
- The local FAISS index must be refreshed when source documents change.
- The current implementation is a development prototype rather than a production-ready enterprise deployment.

## Future Enhancements

- Hybrid search combining semantic and keyword retrieval.
- Cross-encoder reranking.
- Incremental Google Drive synchronization.
- User authentication and role-based access control.
- Document-level permission enforcement.
- Persistent conversation history.
- Automated RAG evaluation.
- Docker-based deployment.
- Retrieval analytics and monitoring.

## Author

Anubhav Kumari

Built as a full-stack enterprise RAG application demonstrating document ingestion, semantic retrieval, grounded answer generation, and AI security fundamentals.
