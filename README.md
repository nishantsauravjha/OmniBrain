# 🧠 OmniBrain

> **Agentic Multi-Modal RAG Orchestrator for grounded research, document
> intelligence, and data reasoning.**

OmniBrain is a production-oriented AI research workspace that combines
**Retrieval-Augmented Generation (RAG), agentic routing, multi-document
retrieval, visual understanding, SQL reasoning, and persistent document
metadata** behind a FastAPI backend and Streamlit interface.

Instead of forcing every question through the same RAG pipeline,
OmniBrain uses a **LangGraph supervisor** to decide how a question
should be handled --- for example, document retrieval, general
reasoning, visual analysis, or structured-data/SQL reasoning.

------------------------------------------------------------------------

## 🚀 Why OmniBrain?

Traditional document chat systems usually follow:

``` text
Question → Vector Search → LLM → Answer
```

OmniBrain is designed around:

``` text
Question
   ↓
Supervisor / Router
   ↓
┌──────────────┬────────────────┬────────────────┬──────────────┐
│ Search Agent │ General Agent  │ Vision Agent   │ SQL Agent    │
│ Textual RAG  │ General Reason │ Visual RAG     │ Data Reason  │
└──────────────┴────────────────┴────────────────┴──────────────┘
   ↓
Grounded answer + sources + execution metadata
```

This allows the system to choose the appropriate reasoning path instead
of treating every question as a simple similarity-search problem.

------------------------------------------------------------------------

## ✨ Key Features

### 📚 Multi-document RAG

-   Upload and index PDF documents.
-   Select **multiple documents simultaneously** as reference context.
-   Retrieve relevant chunks across the selected document set.
-   Preserve document-level and page-level source metadata.
-   Generate answers with inspectable citations/sources.

### 🤖 Agentic Question Routing

A LangGraph-based supervisor routes questions to specialized agents:

-   **Search Agent** --- document-grounded textual retrieval.
-   **General Agent** --- general reasoning with selected documents as
    optional/preferred context.
-   **Vision Agent** --- visual/document-image analysis.
-   **SQL Agent** --- structured-data and SQL reasoning.
-   **End route** --- safely terminates unsupported/empty flows.

The router also distinguishes between questions such as:

> "What is machine learning according to this PDF?"

and:

> "What is machine learning?"

The first can be treated as document-grounded retrieval, while the
second can use broader reasoning.

### 🔎 Hybrid Retrieval

OmniBrain's document search is designed around more than a single
dense-vector similarity score.

The retrieval layer can combine:

-   Dense semantic similarity
-   Keyword/BM25-style matching
-   Hybrid scoring
-   Re-ranking
-   Document filtering
-   Page/chunk metadata

This is important for technical documents where exact terminology,
equations, names, and domain-specific keywords may not always produce
strong semantic-vector scores alone.

### 🧾 Grounded Answers & Sources

Answers expose supporting source information such as:

-   Document filename
-   Page number/range
-   Chunk/source identifiers
-   Retrieval scores
-   Retrieval method metadata

This makes the generated answer easier to inspect and audit.

### 🖼️ Multi-Modal / Vision Pipeline

The architecture supports visual knowledge in documents through:

-   PDF page/image extraction
-   PyMuPDF-based PDF processing
-   OCR support where required
-   Visual analysis
-   Vision-agent routing

This allows OmniBrain to move beyond text-only document QA.

### 🗄️ Persistent Data & Metadata Layer

The system separates responsibilities between different storage systems:

  -----------------------------------------------------------------------
  Component                           Responsibility
  ----------------------------------- -----------------------------------
  **PostgreSQL**                      Users, authentication, document
                                      metadata, ownership and relational
                                      application state

  **Qdrant**                          Vector embeddings and
                                      similarity/hybrid retrieval

  **MinIO**                           Object/file storage

  **Application services**            Document lifecycle, retrieval, chat
                                      and orchestration
  -----------------------------------------------------------------------

This separation keeps relational application state independent from
vector search and object storage.

### 🔐 Authentication & Document Ownership

The backend includes authenticated document workflows and ownership
controls so that documents can be associated with users rather than
treated as one global collection.

### 🐳 Dockerized Infrastructure

The local stack is containerized using Docker Compose and includes
services such as:

-   FastAPI API
-   Streamlit frontend
-   PostgreSQL
-   Qdrant
-   MinIO

This provides a reproducible development environment and keeps
infrastructure dependencies isolated.

### 📊 Observability

LangSmith can be enabled for tracing and debugging the LangGraph/LLM
workflow.

------------------------------------------------------------------------

# 🏗️ System Architecture

``` mermaid
flowchart TD
    U[User] --> UI[Streamlit Frontend]

    UI --> API[FastAPI Backend]

    API --> AUTH[Authentication]
    API --> DOC[Document Service]
    API --> CHAT[Chat Service]

    DOC --> PG[(PostgreSQL)]
    DOC --> OBJ[(MinIO / Object Storage)]
    DOC --> PIPE[Document Processing Pipeline]

    PIPE --> PDF[PyMuPDF / PDF Processing]
    PIPE --> OCR[OCR / Image Processing]
    PIPE --> EMB[Embedding Generation]
    EMB --> Q[(Qdrant)]

    CHAT --> GRAPH[LangGraph Supervisor]

    GRAPH --> SEARCH[Search Agent]
    GRAPH --> GENERAL[General Agent]
    GRAPH --> VISION[Vision Agent]
    GRAPH --> SQL[SQL Agent]

    SEARCH --> Q
    SEARCH --> PG

    GENERAL --> LLM[Groq LLM]

    VISION --> VLM[Vision Model]
    VISION --> Q

    SQL --> PG

    SEARCH --> LLM
    GENERAL --> LLM
    SQL --> LLM

    GRAPH --> OBS[LangSmith]
```

------------------------------------------------------------------------

# 🔄 Document Ingestion Flow

``` text
PDF Upload
    ↓
FastAPI Upload Endpoint
    ↓
Authentication + Ownership
    ↓
Document Metadata → PostgreSQL
    ↓
File/Object → MinIO
    ↓
PDF Processing
    ├── Text extraction
    ├── Page processing
    ├── Image extraction
    └── OCR where required
    ↓
Chunking
    ↓
Embedding Generation
    ↓
Qdrant
    ↓
Document Status → PostgreSQL
    ↓
Ready for Retrieval
```

------------------------------------------------------------------------

# 🔍 Retrieval & Answering Flow

``` text
User Question
      ↓
Selected document_ids
      ↓
LangGraph Supervisor
      ↓
Route decision
      ↓
Search Agent
      ↓
Query processing
      ↓
Hybrid retrieval
 ┌───────────────┐
 │ Dense Search  │
 │ Keyword Match │
 │ Re-ranking    │
 └───────────────┘
      ↓
Top relevant chunks
      ↓
Context construction
      ↓
LLM
      ↓
Answer + Sources
```

For multiple selected documents, the selected `document_ids` are passed
through the backend and retrieval layer so the search can operate across
the chosen document set rather than forcing the user to work with only
one document.

------------------------------------------------------------------------

# 🧠 Agent Routing

  -----------------------------------------------------------------------
  User intent             Agent                   Behavior
  ----------------------- ----------------------- -----------------------
  "According to this      Search Agent            Ground answer in
  PDF..."                                         selected documents

  "Compare these          Search Agent            Retrieve across
  documents..."                                   selected documents

  General conceptual      General Agent           General reasoning
  question

  General question +      General Agent /         General knowledge with
  selected documents      document-aware flow     document context when
                                                  relevant

  Image/chart/diagram     Vision Agent            Visual reasoning
  interpretation

  Structured-data         SQL Agent               SQL
  question                                        generation/execution
                                                  and reasoning
  -----------------------------------------------------------------------

The important design principle is that **document selection and agent
routing are separate concerns**. Selecting a document does not
automatically mean every question must be answered exclusively from that
document.

------------------------------------------------------------------------

# 🗃️ Data Architecture

OmniBrain uses purpose-specific persistence rather than trying to make
one database do everything.

``` text
                    OmniBrain
                       │
        ┌──────────────┼──────────────┐
        ↓              ↓              ↓
 PostgreSQL          Qdrant         MinIO
        │              │              │
        │              │              └─ Files / Objects
        │              │
        │              └─ Embeddings
        │                 + retrieval metadata
        │
        └─ Users
           Documents
           Ownership
           Processing state
           Relational metadata
```

This architecture makes it possible to independently evolve:

-   application/database logic,
-   vector retrieval,
-   file storage,
-   AI orchestration.

------------------------------------------------------------------------

# 🧰 Technology Stack

### Backend

-   Python
-   FastAPI
-   Pydantic
-   LangGraph
-   LangChain

### AI / LLM

-   Groq-hosted LLMs
-   Embedding models
-   Vision models
-   Agentic orchestration

### Retrieval

-   Qdrant
-   Dense embeddings
-   Keyword/hybrid retrieval
-   Re-ranking
-   Metadata filtering

### Document Processing

-   PyMuPDF
-   PDF parsing
-   Chunking
-   OCR
-   Image extraction

### Databases & Storage

-   PostgreSQL
-   Qdrant
-   MinIO

### Frontend

-   Streamlit

### Infrastructure

-   Docker
-   Docker Compose

### Observability

-   LangSmith

------------------------------------------------------------------------

# 📁 Project Structure

``` text
OmniBrain/
│
├── backend/
│   └── app/
│       ├── agents/
│       │   ├── supervisor/
│       │   ├── search_agent/
│       │   ├── general_agent/
│       │   ├── vision_agent/
│       │   └── sql_agent/
│       │
│       ├── core/
│       ├── database/
│       ├── models/
│       ├── pipeline/
│       ├── routes/
│       ├── services/
│       ├── storage/
│       └── main.py
│
├── frontend/
│   ├── app.py
│   └── components/
│
├── config/
├── data/
│   └── output/
├── docs/
├── .env.example
├── docker-compose.yaml
├── requirements.txt
├── setup.py
└── README.md
```

------------------------------------------------------------------------

# ⚙️ Local Setup

## 1. Clone the repository

``` bash
git clone https://github.com/nishantsauravjha/OmniBrain.git
cd OmniBrain
```

## 2. Create a virtual environment

``` bash
python -m venv .venv
source .venv/bin/activate
```

On Windows:

``` powershell
.venv\Scripts\activate
```

## 3. Install dependencies

``` bash
pip install -r backend/requirements.txt
pip install -r frontend/requirements.txt
```

## 4. Configure environment variables

``` bash
cp .env.example .env
```

Configure the required credentials for the services used by your local
deployment.

Typical integrations include:

``` text
Groq
Qdrant
PostgreSQL
MinIO
LangSmith (optional)
```

## 5. Start infrastructure

``` bash
docker compose up -d
```

This starts the local infrastructure used by OmniBrain.

## 6. Start the FastAPI backend

``` bash
python -m uvicorn app.main:app \
  --app-dir backend \
  --reload \
  --host 127.0.0.1 \
  --port 8000
```

API:

``` text
http://127.0.0.1:8000
```

Swagger/OpenAPI:

``` text
http://127.0.0.1:8000/docs
```

## 7. Start the Streamlit frontend

In another terminal:

``` bash
streamlit run frontend/app.py
```

Frontend:

``` text
http://127.0.0.1:8501
```

------------------------------------------------------------------------

# 🧪 Example Queries

### Document-grounded

``` text
What is machine learning according to this PDF?
```

### Multi-document

``` text
What is data science according to these documents?
```

### General reasoning

``` text
What is machine learning?
```

### Comparative reasoning

``` text
Compare how these two documents define data science.
```

### Visual reasoning

``` text
Explain the architecture shown in this diagram.
```

### Structured reasoning

``` text
What are the trends in the stored dataset?
```

------------------------------------------------------------------------

# 🛠️ Engineering Highlights

OmniBrain focuses on the engineering problems that appear when moving
beyond a basic RAG demo:

-   Agent-based routing instead of a single retrieval chain
-   Multi-document reference selection
-   User-aware document ownership
-   Persistent relational metadata
-   Vector retrieval separated from application state
-   Hybrid retrieval and re-ranking
-   PDF/image/OCR processing
-   Source/page-level evidence tracking
-   Specialized search, vision and SQL agents
-   Dockerized local infrastructure
-   API/frontend separation
-   Observability through LangSmith
-   Typed request/response schemas with Pydantic

------------------------------------------------------------------------

# 👨‍💻 My Engineering Contribution

My primary contribution to OmniBrain has focused on the **database and
application data layer**, along with integration work required to make
the document/chat workflow function end-to-end.

### Database & Persistence

-   Designed and integrated PostgreSQL-backed application data
    management.
-   Worked with user, document, ownership and processing metadata.
-   Integrated database services with the FastAPI application.
-   Helped establish the separation between relational metadata, vector
    retrieval and object storage.

### Document & Retrieval Integration

-   Worked on document metadata and lifecycle handling.
-   Supported document ownership and authenticated document access.
-   Integrated document identifiers through the chat and retrieval
    workflow.
-   Implemented/support multi-document selection so users can query
    several selected documents in one conversation.

### Backend / System Integration

-   Worked across FastAPI services, Pydantic schemas and Dockerized
    infrastructure.
-   Debugged backend integration issues involving the LangGraph agent
    workflow.
-   Helped connect the database, retrieval and frontend layers into a
    working end-to-end system.

------------------------------------------------------------------------

# 📈 Current Status

OmniBrain currently provides a working local research workspace with:

-   PDF ingestion and indexing
-   Persistent document metadata
-   Multi-document selection
-   Document-grounded RAG
-   Agentic routing
-   General reasoning
-   Vision-agent infrastructure
-   SQL-agent infrastructure
-   Source/citation display
-   PostgreSQL + Qdrant + MinIO infrastructure
-   FastAPI backend
-   Streamlit frontend
-   Docker Compose deployment
-   Optional LangSmith tracing

The project is actively evolving toward a more robust production-ready
multi-modal RAG platform.

------------------------------------------------------------------------

# 🔮 Roadmap

-   [ ] Improve retrieval evaluation and benchmark retrieval quality
-   [ ] Add stronger hybrid retrieval tuning
-   [ ] Improve multimodal document understanding
-   [ ] Expand structured-data ingestion
-   [ ] Add richer document management and collections
-   [ ] Improve authentication/authorization granularity
-   [ ] Add automated evaluation for RAG faithfulness and retrieval
    quality
-   [ ] Production deployment and cloud infrastructure
-   [ ] Performance optimization for large document collections

------------------------------------------------------------------------

# 📸 Screenshots

### Authentication

<img width="2934" height="1524" alt="image" src="https://github.com/user-attachments/assets/570ce4b5-ce08-4d48-9f15-3e7890de32c3" />


### OmniBrain Research Workspace

<img width="2928" height="1518" alt="image" src="https://github.com/user-attachments/assets/96b1d2e6-9d04-4992-8d80-199605ea0c9d" />
<img width="2918" height="1514" alt="image" src="https://github.com/user-attachments/assets/8469a7c2-3b1c-4816-abd5-84c070ca24cd" />
<img width="2934" height="1546" alt="image" src="https://github.com/user-attachments/assets/4a4d279b-3174-4eab-9305-daaea9b5bed3" />
<img width="2934" height="1534" alt="image" src="https://github.com/user-attachments/assets/fd525565-8da8-41fd-8768-a60e397d349d" />
<img width="2932" height="1524" alt="image" src="https://github.com/user-attachments/assets/9634991d-6ca5-41ce-bfb7-8cd4fdb1d6e3" />



### Multi-document Reference Selection

<img width="2916" height="1542" alt="image" src="https://github.com/user-attachments/assets/796c4a16-cfe6-43fa-a744-7eac98c4f665" />


### Agentic Answer + Sources

<img width="2934" height="1542" alt="image" src="https://github.com/user-attachments/assets/1f277756-9ccc-4a3d-b0f1-cc7f4940101e" />


------------------------------------------------------------------------

# 🔐 Environment Variables

Secrets should never be committed to Git.

Use:

``` text
.env
```

and keep:

``` text
.env
```

ignored by Git.

Use `.env.example` as the template for required configuration.

------------------------------------------------------------------------

# 📚 Documentation

Additional project documentation and test artifacts are available under:

``` text
docs/
```

including architecture/reasoning documentation and vision-test material.

------------------------------------------------------------------------

# 🤝 Project

OmniBrain is developed as a collaborative engineering project focused on
building a practical **agentic multi-modal RAG system** rather than a
minimal chatbot demo.

**Repository:**\
https://github.com/nishantsauravjha/OmniBrain

------------------------------------------------------------------------

## ⭐ What this project demonstrates

OmniBrain demonstrates the ability to design and integrate a complete AI
application across:

**LLMs → Agents → RAG → Vector Search → Databases → APIs → Frontend →
Storage → Docker → Observability**

rather than treating RAG as only a prompt + vector database problem.
