# Telecom Multilingual AI Customer Support Assistant

A FastAPI-based multilingual AI customer support assistant for telecom services, powered by Groq-hosted `openai/gpt-oss-20b`, controlled tool calling, and PostgreSQL-backed complaint management.

> **Demo Notice:** This project currently uses mock/demo telecom customer, package, network, and usage data. It is not connected to any live telecom operator's internal systems.

---

## 1. Project Overview

The Telecom Multilingual AI Customer Support Assistant is an AI-powered application designed to demonstrate how Large Language Models (LLMs), function calling, and backend APIs can work together to provide automated telecom customer support.

The application allows users to ask questions about telecom services in multiple languages. The AI assistant can retrieve relevant information through controlled backend tools and guide customers through a secure complaint submission workflow.

The project combines:

- Large Language Models (LLMs)
- Function Calling / Tool Calling
- FastAPI backend development
- PostgreSQL database integration
- Secure complaint confirmation
- Multilingual customer interaction
- Automated testing and API validation

## 2. Key Features

- Multilingual AI-powered customer support.
- Groq API integration with `openai/gpt-oss-20b`.
- Controlled AI function calling.
- Customer data lookup using demo records.
- Internet data usage information.
- Available telecom package information.
- Network status information.
- Complaint confirmation and submission workflow.
- PostgreSQL-backed complaint storage.
- Secure, single-use confirmation tokens.
- Bangladesh mobile number validation and normalization.
- REST API architecture using FastAPI.
- Interactive API documentation through Swagger UI.
- Automated test suite using Pytest.

## 3. Supported Languages

The application is configured for the following language and locale options:

| Language | Locale |
|---|---|
| Bengali | `bn-BD` |
| English (US) | `en-US` |
| English (UK) | `en-GB` |
| Hindi | `hi-IN` |
| Arabic | `ar` |
| Chinese | `zh-CN` |
| Japanese | `ja-JP` |
| Spanish | `es` |

**Language QA Note:** Production checks have confirmed successful responses for several explicit language selections, including Bengali, English (US), Hindi, Arabic, Chinese, Japanese, and Spanish. English (UK) has not yet been independently verified in production. English automatic language detection also requires further consistency testing.

## 4. Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python 3.12 |
| Backend Framework | FastAPI |
| AI Model Provider | Groq |
| LLM | `openai/gpt-oss-20b` |
| AI Integration | Groq SDK |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Database Migration | Alembic |
| API Documentation | Swagger UI / OpenAPI |
| Testing | Pytest |
| Deployment | Render |
| Database Hosting | Neon PostgreSQL |
| Version Control | Git and GitHub |

## 5. Project Architecture

The application follows a modular backend architecture to separate API routes, AI services, database models, and business logic.

### Main Components

- **API Layer:** Handles incoming HTTP requests and API responses.
- **AI Service:** Communicates with the Groq-hosted language model.
- **Tool Registry:** Defines the controlled tools available to the AI assistant.
- **Complaint Service:** Handles complaint validation and database persistence.
- **Confirmation Service:** Generates, validates, and consumes secure confirmation tokens.
- **Database Layer:** Stores complaints and confirmation token records.
- **Testing Layer:** Verifies API behavior, validation, and security workflows.

### Project Directory Structure

```text
Telecom_AI_Assistant/
â”‚
â”œâ”€â”€ app/
â”‚   â”œâ”€â”€ api/
â”‚   â”‚   â””â”€â”€ complaints.py
â”‚   â”‚
â”‚   â”œâ”€â”€ models/
â”‚   â”‚   â”œâ”€â”€ __init__.py
â”‚   â”‚   â”œâ”€â”€ complaint.py
â”‚   â”‚   â””â”€â”€ confirmation_token.py
â”‚   â”‚
â”‚   â”œâ”€â”€ services/
â”‚   â”‚   â””â”€â”€ complaint_confirmation_service.py
â”‚   â”‚
â”‚   â””â”€â”€ tools/
â”‚       â””â”€â”€ complaint_service.py
â”‚
â”œâ”€â”€ alembic/
â”‚   â”œâ”€â”€ versions/
â”‚   â””â”€â”€ env.py
â”‚
â”œâ”€â”€ tests/
â”‚   â”œâ”€â”€ conftest.py
â”‚   â”œâ”€â”€ test_complaints_api.py
â”‚   â””â”€â”€ test_telecom_tools.py
â”‚
â”œâ”€â”€ docs/
â”‚   â””â”€â”€ PRODUCTION_QA_REPORT.md
â”‚
â”œâ”€â”€ main.py
â”œâ”€â”€ requirements.txt
â”œâ”€â”€ alembic.ini
â”œâ”€â”€ .env.example
â”œâ”€â”€ .gitignore
â””â”€â”€ README.md
```

*Note: This is a simplified overview of the main project components, not an exhaustive list of every file.*

## 6. Installation and Setup

### Prerequisites

- Python 3.12 or compatible version
- Git
- PostgreSQL database
- Groq API key
- Internet connection

### Step 1: Clone the Repository

```bash
git clone https://github.com/mahabub1993-prog/Telecom-Multilingual-AI-Assistant.git

cd Telecom-Multilingual-AI-Assistant
```

### Step 2: Create a Virtual Environment

```bash
py -3.12 -m venv venv
```

Activate the environment on Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 3: Install Dependencies

```bash
python -m pip install --upgrade pip

pip install -r requirements.txt
```

### Step 4: Configure Environment Variables

Create a `.env` file in the project root directory.

Example configuration:

```env
GROQ_API_KEY=your_groq_api_key
DATABASE_URL=your_postgresql_connection_string
```

Use the actual environment variable names required by the application configuration.

**Important:** Never commit `.env`, API keys, database passwords, or other credentials to GitHub.

### Step 5: Run Database Migrations

```bash
alembic upgrade head
```

### Step 6: Start the Application

```bash
python -m uvicorn main:app --reload
```

The local application should be available at:

```text
http://127.0.0.1:8000
```

### Step 7: Open API Documentation

```text
http://127.0.0.1:8000/docs
```

Use Swagger UI to explore and test the available API endpoints.

## 7. API Endpoints

The application provides REST API functionality for health monitoring, application information, AI chat, and complaint management.

| Endpoint | Purpose |
|---|---|
| `/health` | Application health check |
| `/info` | Application and environment information |
| Chat API | Multilingual AI customer interaction |
| Complaint Confirmation API | Request a confirmation token |
| Complaint Submission API | Submit a confirmed complaint |

For the exact route paths, request schemas, and response models, refer to the deployed Swagger documentation:

**Production API Documentation:**
https://telecom-multilingual-ai-assistant-1.onrender.com/docs

## 8. AI Function Calling and Tool Execution

The application integrates an LLM with controlled backend tools.

Instead of allowing the language model to directly access the database, the application uses a predefined tool registry.

The AI assistant can request approved tools, and the backend executes the corresponding operations.

The current AI tool registry contains four read-only tools.

Key principles:

- The model can request only registered tools.
- Backend code validates and executes tool requests.
- Database access remains controlled by application services.
- The model cannot directly create complaints through its read-only tool registry.
- Complaint submission is handled through dedicated API endpoints.

The application uses:

```python
parallel_tool_calls=False
```

This setting is important because the selected GPT-OSS 20B model does not support parallel tool calling in this implementation.

## 9. Complaint Confirmation Workflow

The complaint workflow uses a database-backed confirmation mechanism to help prevent unauthorized or repeated complaint submissions.

### Workflow

1. A customer requests complaint confirmation.
2. The backend validates the complaint details.
3. A secure random confirmation token is generated.
4. Only the SHA-256 hash of the token is stored in PostgreSQL.
5. The original token is returned to the client.
6. The token is valid for five minutes.
7. The customer submits the complaint with the confirmation token.
8. The backend validates the token and complaint details.
9. The token is consumed atomically.
10. The complaint and token consumption are committed within the same database transaction.

### Security Characteristics

- Confirmation token expiry: 5 minutes.
- Tokens are generated using secure random generation.
- Only token hashes are stored in the database.
- Confirmation tokens are single-use.
- Phone number, category, and description must match the confirmed details.
- Database transactions help maintain consistency.

## 10. Security and Validation

The application includes several validation and security measures.

### Bangladesh Phone Number Validation

The application validates Bangladesh mobile numbers using the supported local format.

Examples:

```text
01710000001
+8801710000001
8801710000001
```

International formats are normalized to the local format before complaint processing.

### Complaint Validation

- Phone number format validation.
- Complaint category validation.
- Description validation.
- Maximum complaint description length: 1,000 characters.
- Confirmation token validation.
- Token expiry validation.
- Single-use token enforcement.
- Database transaction handling.

### Important Security Note

The current implementation provides application-level validation and confirmation-token protection. It has not undergone a complete independent security audit or penetration test.

Production use with real telecom customers would require additional security, privacy, monitoring, and compliance reviews.

## 11. Automated Testing

The project uses Pytest for automated testing.

Tests cover:

- Complaint API functionality.
- Confirmation token generation.
- Token hash storage.
- Token expiration.
- Single-use token enforcement.
- Phone number validation.
- International phone number normalization.
- Complaint detail mismatch protection.
- Database persistence.
- Telecom tool functionality.

### Latest Recorded Test Result

```text
152 passed
1 warning
```

The warning was a non-blocking Starlette TestClient / HTTPX deprecation warning.

### Production QA

Production testing was performed against the deployed application.

The six security regression checks passed:

| Test | Expected Result | Actual Result |
|---|---:|---:|
| Invalid phone number | HTTP 400 | HTTP 400 |
| Replayed confirmation token | HTTP 403 | HTTP 403 |
| Phone number mismatch | HTTP 403 | HTTP 403 |
| Complaint category mismatch | HTTP 403 | HTTP 403 |
| Complaint description mismatch | HTTP 403 | HTTP 403 |
| Expired confirmation token | HTTP 403 | HTTP 403 |

Additional production checks confirmed:

- International phone number confirmation succeeded.
- Complaint submission succeeded.
- International phone number was normalized before storage.

For detailed results, see:

[Production QA Report](docs/PRODUCTION_QA_REPORT.md)

**QA Scope:** These results represent the recorded functional and security regression checks, not a complete security audit.

## 12. Development Roadmap

The following improvements are planned for future development:

- Improve OpenAPI documentation for HTTP 400 and 403 responses.
- Improve multilingual response consistency.
- Add more comprehensive language detection tests.
- Add CI/CD automation.
- Add Docker support.
- Explore LangGraph-based workflow orchestration.
- Explore Retrieval-Augmented Generation (RAG).
- Evaluate ChromaDB for knowledge retrieval.
- Develop a user-friendly frontend.
- Explore Streamlit-based demonstration interfaces.
- Integrate authorized real telecom operator APIs, subject to access and approval.
- Expand monitoring, logging, and production security controls.

## 13. Learning and Portfolio Objectives

This project demonstrates practical skills in:

- Python backend development.
- FastAPI application architecture.
- Large Language Model integration.
- Prompt engineering.
- Function calling and structured tool execution.
- REST API development.
- PostgreSQL database integration.
- SQLAlchemy ORM.
- Alembic database migrations.
- Secure token management.
- Input validation.
- Automated testing.
- Cloud deployment.
- Git and GitHub workflow.

The project is intended as a practical portfolio demonstration of AI engineering and backend automation skills.

## 14. Disclaimer

This is an educational and portfolio demonstration project.

Customer information, data usage, package details, and network status are mock/demo data. The application is not connected to a real telecom operator's internal systems.

Do not use this application to process real customer information or operational telecom complaints without appropriate authorization, security controls, privacy safeguards, and production readiness reviews.

## 15. Author

**Md. Mahabub Hossain**

AI Engineering | Python Automation | FastAPI | LLM Integration | Backend Development

GitHub:
https://github.com/mahabub1993-prog

LinkedIn:
https://www.linkedin.com/in/md-mahabub-hossain-0846ab222/

---

## Support the Project

If you find this project useful for learning or development, please consider giving the repository a star on GitHub.

Repository:
https://github.com/mahabub1993-prog/Telecom-Multilingual-AI-Assistant

---

**Latest Recorded Project Status**

- Latest recorded production commit: `6fef20b`
- Production deployment: Render
- Database: Neon PostgreSQL
- LLM: `openai/gpt-oss-20b`
- Automated tests: 152 passed, 1 warning
- Complaint confirmation: PostgreSQL-backed
- Phone validation: Implemented
- Production security regression checks: 6 passed
