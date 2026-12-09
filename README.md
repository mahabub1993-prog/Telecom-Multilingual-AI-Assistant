# Telecom Multilingual AI Customer Support Assistant

An AI-powered multilingual telecom customer support assistant built with **Python, FastAPI, Groq-hosted GPT-OSS 20B, controlled tool calling, Retrieval-Augmented Generation (RAG), ChromaDB, and PostgreSQL**.

The project demonstrates how Large Language Models (LLMs), semantic knowledge retrieval, backend tools, secure APIs, and database-backed workflows can work together to build an intelligent customer support application.

> **Demo Notice:** This project currently uses simulated telecom customer, account, package, network, and usage data. It is not connected to any live telecom operator's internal systems.

---

## 1. Project Overview

The Telecom Multilingual AI Customer Support Assistant is a modular AI-powered backend application designed to demonstrate practical AI Engineering and backend development.

Customers can interact with the assistant using natural language. The application can:

- Understand multilingual customer questions.
- Retrieve relevant telecom FAQ information using RAG.
- Request approved backend tools through controlled function calling.
- Generate structured AI responses.
- Guide customers through a secure complaint confirmation workflow.
- Store complaint records in PostgreSQL.

The application separates AI reasoning from backend execution. The language model cannot directly access the database or independently submit complaints.

## 2. Key Features

| Feature | Description |
|---|---|
| Multilingual AI Assistant | Customer interaction in 8 configured languages |
| LLM Integration | Groq-hosted `openai/gpt-oss-20b` |
| Function Calling | Controlled backend tool execution |
| Structured Responses | Validated JSON responses |
| RAG | Retrieval of relevant telecom knowledge |
| ChromaDB | Persistent vector database |
| Semantic Search | Embedding-based FAQ retrieval |
| Knowledge Base | Telecom FAQ documents in JSON |
| Customer Data Lookup | Simulated account information |
| Package Information | Available demo telecom packages |
| Network Status | Simulated network information |
| Complaint Workflow | Confirmation and complaint submission APIs |
| PostgreSQL | Persistent complaint and token storage |
| Secure Confirmation | Hashed, short-lived, single-use tokens |
| Phone Validation | Bangladesh mobile number validation and normalization |
| Security Logging | Sensitive-data redaction |
| Exception Handling | Centralized safe error responses |
| Docker | Containerized application deployment |
| GitHub Actions | Automated test workflow |
| Automated Testing | Pytest-based test suite |

## 3. Supported Languages

The application is configured for the following languages:

| Language | Locale |
|---|---|
| Bengali | `bn-BD` |
| English (US) | `en-US` |
| English (UK) | `en-GB` |
| Hindi | `hi-IN` |
| Arabic | `ar` |
| Simplified Chinese | `zh-CN` |
| Japanese | `ja-JP` |
| Spanish | `es` |

Language detection and response quality depend on the underlying language model. Production language quality should be evaluated independently for each supported locale.

## 4. Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python 3.12 |
| Backend Framework | FastAPI |
| AI Provider | Groq |
| Language Model | `openai/gpt-oss-20b` |
| AI SDK | Groq Python SDK |
| RAG | Retrieval-Augmented Generation |
| Vector Database | ChromaDB 1.5.9 |
| Embedding Model | `all-MiniLM-L6-v2` |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Database Migration | Alembic |
| API Documentation | OpenAPI / Swagger UI |
| Testing | Pytest |
| Containerization | Docker |
| CI | GitHub Actions |
| Deployment | Render |
| Database Hosting | Neon PostgreSQL |
| Version Control | Git and GitHub |

## 5. System Architecture

The application follows a modular architecture that separates API endpoints, AI services, retrieval, tool execution, security, and database operations.

### Main Components

**API Layer**
- Receives customer requests.
- Validates incoming data.
- Returns structured API responses.

**LLM Service**
- Communicates with the Groq-hosted GPT-OSS model.
- Handles tool calling.
- Generates structured JSON responses.
- Enforces bounded tool execution.

**Knowledge Retrieval Service**
- Retrieves relevant FAQ documents from ChromaDB.
- Applies Top-K retrieval.
- Filters results using a relevance-distance threshold.
- Formats retrieved knowledge for the LLM.

**Tool Registry**
- Defines four approved read-only telecom tools.
- Validates tool names and arguments.
- Executes authorized backend operations.

**Complaint Services**
- Validate complaint details.
- Generate and verify confirmation tokens.
- Persist complaints through PostgreSQL.

**Security and Logging**
- Centralized exception handling.
- Request ID tracking.
- Sensitive-data redaction.
- Safe client-facing error responses.

## 6. Retrieval-Augmented Generation (RAG)

The application integrates RAG to provide the language model with relevant telecom knowledge retrieved from a local knowledge base.

Instead of relying entirely on the model's internal knowledge, the application retrieves relevant FAQ documents and supplies them as contextual information.

### RAG Workflow

1. Customer submits a question.
2. The application sends the question to the knowledge retrieval service.
3. ChromaDB performs semantic similarity search.
4. Relevant FAQ documents are retrieved.
5. The retrieval service filters results using a distance threshold.
6. Retrieved information is formatted as knowledge context.
7. The context is passed to the LLM.
8. The LLM generates a customer-friendly response.

### RAG Configuration

| Setting | Value |
|---|---|
| Vector Database | ChromaDB |
| Collection | `telecom_knowledge` |
| Embedding Function | DefaultEmbeddingFunction |
| Embedding Model | `all-MiniLM-L6-v2` |
| Embedding Dimension | 384 |
| Default Top-K | 3 |
| Maximum Distance | 0.65 |
| Storage | Persistent local ChromaDB |

The retrieval service uses a configurable relevance threshold to reduce the use of unrelated FAQ documents.

When no relevant knowledge is available, the application can continue without retrieved FAQ context. The LLM instructions require the assistant to avoid presenting unsupported telecom information as verified fact.

### Knowledge Base

The initial demonstration knowledge base is stored at:

`data/knowledge_base/telecom_faq.json`

It contains sample telecom FAQ records covering topics such as:

- Slow internet connection.
- Mobile data connectivity.
- Network signal problems.
- SIM card issues.
- SIM registration.
- Data balance.
- Package expiry.
- APN configuration.
- Customer support guidance.

The knowledge base is demonstration content, not an official operator knowledge repository.

### Knowledge Ingestion

To populate the ChromaDB collection:

```powershell
python scripts/ingest_knowledge.py
```

### Semantic Search

Example:

```powershell
python scripts/search_knowledge.py --question "Why is my mobile internet slow?" --top-k 3
```

The embedding model may be downloaded automatically when it is first initialized, so internet access is required during initial setup.

## 7. AI Function Calling and Tool Execution

The application uses controlled function calling to allow the LLM to request approved telecom operations.

The model does not directly execute Python functions or access the database. The backend validates and executes tool requests.

### Available AI Tools

The tool registry contains exactly four read-only tools:

| Tool | Purpose |
|---|---|
| `data_balance` | Retrieves customer data usage |
| `account_balance` | Retrieves account balance |
| `package_service` | Retrieves available telecom packages |
| `network_service` | Retrieves simulated network information |

### Tool Execution Workflow

1. Customer sends a natural-language question.
2. The LLM determines whether a tool is required.
3. The model requests an approved tool.
4. The backend validates the tool name and arguments.
5. The application executes the authorized operation.
6. The tool result is returned to the LLM.
7. The assistant generates the final response.

### Tool Execution Controls

- Only registered tools can be executed.
- Tool arguments are validated.
- Tool execution is controlled by backend code.
- Tool execution rounds and call counts are bounded.
- Complaint submission is not exposed through the AI tool registry.

The application uses:

```python
parallel_tool_calls=False
```

This configuration keeps tool execution sequential for the selected GPT-OSS 20B integration.

The application separates tool-enabled completion requests from JSON-only final response generation to avoid incompatible tool-calling and JSON response-format combinations.

## 8. Complaint Confirmation and PostgreSQL

The complaint workflow uses PostgreSQL-backed confirmation tokens to help prevent unauthorized changes and repeated submissions.

### Complaint Workflow

1. Customer requests complaint confirmation.
2. The backend validates the complaint details.
3. A secure random confirmation token is generated.
4. The SHA-256 hash of the token is stored in PostgreSQL.
5. The original token is returned to the client.
6. The token remains valid for five minutes.
7. Customer submits the complaint with the token.
8. The backend validates the token and associated complaint details.
9. The token is consumed atomically.
10. Complaint creation and token consumption are committed within the same database transaction.

### Security Characteristics

- Cryptographically secure random token generation.
- SHA-256 hashed token storage.
- Five-minute expiration.
- Single-use token enforcement.
- Complaint-detail matching.
- Atomic token consumption.
- PostgreSQL-backed persistence.

The AI tool registry cannot independently create complaints. Complaint submission is handled through dedicated API endpoints.

## 9. Security and Validation

The application incorporates several security-conscious development practices.

### Phone Number Validation

Bangladesh mobile numbers are validated and normalized.

Supported examples:

```text
01710000001
+8801710000001
8801710000001
```

### Complaint Validation

- Bangladesh mobile number validation.
- Complaint category validation.
- Empty description rejection.
- Maximum description length of 1,000 characters.
- Confirmation token validation.
- Token expiry verification.
- Complaint-detail mismatch protection.
- Single-use token enforcement.

### Logging Security

The logging system includes redaction of sensitive information, including:

- Passwords.
- OTP values.
- API keys.
- Email addresses.
- Phone numbers.

### Exception Handling

Centralized exception handlers provide safe responses for:

- Request validation errors.
- HTTP errors.
- Unexpected application errors.

Internal exception details are logged on the server and are not returned to clients.

### Production Security Limitations

The project has undergone functional and security regression testing, but it has not undergone a complete independent security audit or penetration test.

Real telecom production use would require additional authentication, authorization, privacy controls, rate limiting, monitoring, compliance review, and authorized operator integration.

## 10. API Endpoints

The application exposes REST APIs for health monitoring, application information, AI chat, and complaint management.

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Welcome endpoint |
| GET | `/health` | Health check |
| GET | `/info` | Application information |
| POST | `/api/v1/chat/` | Multilingual AI chat |
| POST | `/api/v1/complaints/confirmation` | Request complaint confirmation |
| POST | `/api/v1/complaints/submit` | Submit confirmed complaint |

### Interactive API Documentation

After starting the application:

`http://127.0.0.1:8000/docs`

Production API documentation:

https://telecom-multilingual-ai-assistant-1.onrender.com/docs

The deployed documentation reflects the currently deployed version, which may differ from newer local, uncommitted development changes.

## 11. Installation and Local Setup

### Prerequisites

- Python 3.12
- Git
- PostgreSQL database
- Groq API key
- Internet connection

### Step 1: Clone the Repository

```powershell
git clone https://github.com/mahabub1993-prog/Telecom-Multilingual-AI-Assistant.git
```

### Step 2: Navigate to the Project

```powershell
cd Telecom-Multilingual-AI-Assistant
```

### Step 3: Create a Virtual Environment

```powershell
py -3.12 -m venv venv
```

### Step 4: Activate the Environment

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 5: Install Dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Step 6: Configure Environment Variables

Create a `.env` file in the project root.

Use `.env.example` as the configuration reference.

Example:

```env
GROQ_API_KEY=your_groq_api_key
DATABASE_URL=your_postgresql_connection_string
```

Use the exact environment variable names required by the application configuration.

Never commit `.env`, API keys, database passwords, or other credentials to GitHub.

### Step 7: Run Database Migrations

```powershell
alembic upgrade head
```

### Step 8: Ingest the Knowledge Base

```powershell
python scripts/ingest_knowledge.py
```

### Step 9: Start the Application

```powershell
python -m uvicorn main:app --reload
```

The local application should be available at:

`http://127.0.0.1:8000`

## 12. Docker Support

The project includes Docker configuration for containerized application execution.

### Prerequisites

- Docker Desktop
- Docker Compose
- Configured `.env` file

The Docker configuration expects the database connection to be provided through the environment configuration. The Compose file does not create a PostgreSQL database service.

### Build and Start

From the project root:

```powershell
docker compose up --build -d
```

### Check Container Status

```powershell
docker compose ps
```

### View Application Logs

```powershell
docker compose logs -f api
```

### Run Database Migrations

```powershell
docker compose exec api alembic upgrade head
```

### Ingest Knowledge Base

```powershell
docker compose exec api python scripts/ingest_knowledge.py
```

### Check Health

Open:

`http://127.0.0.1:8000/health`

### Stop the Application

```powershell
docker compose down
```

The ChromaDB persistent storage is mounted under `data/chroma_db`, allowing the vector database to persist across container restarts.

Do not share Docker configuration output that may expose environment variables or credentials.

## 13. Automated Testing

The project uses Pytest for automated testing.

### Run All Tests

```powershell
pytest -v
```

### Latest Local Test Result

The latest recorded local full test suite completed successfully:

| Metric | Result |
|---|---:|
| Total Tests | 165 |
| Passed | 165 |
| Failed | 0 |
| Warnings | 1 |
| Runtime | 5.20 seconds |

The warning was an OpenTelemetry deprecation warning originating from a dependency. It did not cause any test failures.

### Testing Coverage

Tests cover:

- Chat API behavior.
- LLM response validation.
- Function calling and tool execution.
- RAG knowledge retrieval.
- Empty and irrelevant retrieval results.
- Complaint confirmation and submission.
- Confirmation token hashing.
- Token expiry and replay prevention.
- Bangladesh phone number validation.
- Telecom tool argument validation.
- Safety response validation.
- Multilingual fallback responses.
- Logging security and sensitive-data redaction.
- Centralized exception handling.

**Testing Scope:** The 165 passing tests represent the latest recorded local test run. They do not imply that every production deployment behavior has been independently verified.

## 14. GitHub Actions CI

The repository includes a GitHub Actions workflow for automated testing.

The workflow is configured to run tests on:

- Pushes to the `main` branch.
- Pull requests targeting `main`.
- Manual workflow dispatch.

The CI workflow uses Python 3.12 and runs the automated test suite.

**Important:** CI is configured for automated testing. It should not be described as a completed continuous deployment pipeline. Render deployment is a separate deployment process.

## 15. Deployment and Production Status

The project has an existing Render deployment and Neon PostgreSQL database configuration.

**Production API:**

https://telecom-multilingual-ai-assistant-1.onrender.com

**API Documentation:**

https://telecom-multilingual-ai-assistant-1.onrender.com/docs

The deployed service has previously passed health checks, database connection checks, and selected production API checks.

However, the latest RAG and Groq JSON/tool-calling integration changes are currently local development changes and have not yet been committed, pushed, or deployed.

Therefore, the production deployment should not be assumed to contain every feature described in the latest local development architecture.

## 16. Project Directory Structure

The following is a simplified overview of the main project components:

```text
Telecom_AI_Assistant/
│
├── app/
│   ├── api/
│   │   ├── chat.py
│   │   └── complaints.py
│   │
│   ├── core/
│   │   ├── config.py
│   │   ├── logging_config.py
│   │   ├── exception_handlers.py
│   │   └── request_middleware.py
│   │
│   ├── models/
│   │   ├── complaint.py
│   │   └── confirmation_token.py
│   │
│   ├── schemas/
│   │
│   ├── services/
│   │   ├── llm_service.py
│   │   ├── safety_service.py
│   │   ├── complaint_confirmation_service.py
│   │   └── knowledge_retrieval_service.py
│   │
│   └── tools/
│       ├── data_balance.py
│       ├── account_balance.py
│       ├── package_service.py
│       ├── network_service.py
│       └── complaint_service.py
│
├── data/
│   └── knowledge_base/
│       └── telecom_faq.json
│
├── scripts/
│   ├── ingest_knowledge.py
│   └── search_knowledge.py
│
├── tests/
│   ├── test_chat_api.py
│   ├── test_complaints_api.py
│   ├── test_exception_handlers.py
│   ├── test_knowledge_retrieval_service.py
│   ├── test_llm_service.py
│   ├── test_logging_security.py
│   ├── test_safety.py
│   └── test_telecom_tools.py
│
├── alembic/
│   └── versions/
│
├── docs/
│   └── PRODUCTION_QA_REPORT.md
│
├── .github/
│   └── workflows/
│       └── ci.yml
│
├── Dockerfile
├── docker-compose.yml
├── .dockerignore
├── .gitignore
├── .env.example
├── alembic.ini
├── main.py
├── requirements.txt
└── README.md
```

Local-only resources such as `.env`, virtual environments, generated ChromaDB storage, and local database files should not be committed to Git.

## 17. Development Roadmap

### Completed or Implemented

- [x] FastAPI backend architecture.
- [x] Groq-hosted GPT-OSS 20B integration.
- [x] Controlled function calling.
- [x] Structured JSON response handling.
- [x] Multilingual customer interaction.
- [x] Four read-only telecom tools.
- [x] PostgreSQL complaint storage.
- [x] Secure database-backed confirmation tokens.
- [x] Bangladesh phone number validation.
- [x] Centralized exception handling.
- [x] Sensitive-data redaction in logs.
- [x] RAG integration with ChromaDB.
- [x] Telecom FAQ knowledge base.
- [x] Knowledge ingestion and semantic search scripts.
- [x] Docker configuration.
- [x] GitHub Actions CI workflow.
- [x] Automated test suite.

### Future Improvements

- [ ] Improve multilingual response consistency.
- [ ] Expand the telecom knowledge base.
- [ ] Evaluate retrieval quality with a larger benchmark.
- [ ] Add RAG-specific edge-case and integration tests.
- [ ] Introduce a user-friendly frontend.
- [ ] Explore LangGraph-based orchestration.
- [ ] Improve monitoring and observability.
- [ ] Add customer authentication and authorization.
- [ ] Introduce rate limiting and abuse protection.
- [ ] Perform independent security and penetration testing.
- [ ] Integrate authorized real telecom operator APIs, subject to access and approval.

## 18. Learning and Portfolio Objectives

This project demonstrates practical experience with:

- Python backend development.
- FastAPI application architecture.
- Large Language Model integration.
- Prompt engineering.
- Function calling and tool execution.
- Structured outputs.
- Retrieval-Augmented Generation.
- Vector databases and semantic search.
- Embedding models.
- PostgreSQL database integration.
- SQLAlchemy and Alembic.
- Secure token management.
- API validation and exception handling.
- Docker containerization.
- GitHub Actions CI.
- Automated testing.
- Cloud deployment.

The project is intended as a practical portfolio demonstration of AI Engineering, Python automation, and backend development skills.

## 19. Disclaimer

This is an independent educational and portfolio demonstration project.

It is not affiliated with, endorsed by, or officially connected to any telecom operator.

Customer records, account balances, packages, network information, and service responses are simulated for development and demonstration purposes.

The application is not connected to any real telecom operator's internal systems.

Do not use the demonstration application to process real telecom customer information or operational complaints without appropriate authorization, authentication, privacy safeguards, security controls, and production readiness reviews.

## 20. Author

**Md. Mahabub Hossain**

AI Engineering | Python Automation | FastAPI | LLM Integration | RAG | Backend Development

**GitHub Profile:**
https://github.com/mahabub1993-prog

**LinkedIn:**
https://www.linkedin.com/in/md-mahabub-hossain-0846ab222/

**Project Repository:**
https://github.com/mahabub1993-prog/Telecom-Multilingual-AI-Assistant

---

## Support the Project

If you find this project useful for learning or development, please consider giving the repository a star on GitHub.

**Built with Python, FastAPI, Groq, GPT-OSS 20B, ChromaDB, and PostgreSQL.**