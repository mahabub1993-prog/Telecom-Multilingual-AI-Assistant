# 🌐 Telecom Multilingual AI Customer Support Assistant

**An AI-powered multilingual telecom customer support assistant built with FastAPI, Groq API, and OpenAI GPT-OSS 20B.**

This project demonstrates how Large Language Models (LLMs), function calling, structured outputs, and secure API workflows can be combined to build an intelligent telecom customer support system.

The assistant supports multilingual conversations and provides simulated telecom services such as account balance inquiries, data usage information, package recommendations, network status checks, and complaint submission workflows.

> **Project Status:** Active Development | Portfolio Project | Zero-Cost-First Approach

---

## 📌 1. Project Overview

The Telecom Multilingual AI Customer Support Assistant is designed to demonstrate a modern AI-powered customer support backend.

Customers can interact with the assistant using natural language. The LLM interprets requests, selects authorized tools when necessary, and generates structured responses.

The system currently uses mock telecom customer data and simulated services. It is not connected to any real telecom operator.

### Main Objectives

- Build an AI-powered telecom customer support assistant.
- Implement LLM-based function calling.
- Support multilingual customer interactions.
- Provide structured and validated API responses.
- Implement secure tool execution and input validation.
- Develop a scalable backend architecture.
- Demonstrate practical AI Engineering concepts.

---

## ✨ 2. Key Features

| Feature | Description |
|---|---|
| 🤖 AI Assistant | Groq-powered LLM integration |
| 🌍 Multilingual Support | Supports 8 languages |
| 🧠 GPT-OSS 20B | Language model integration |
| 🔧 Function Calling | Controlled external tool execution |
| 📊 Data Balance | Customer data usage information |
| 💰 Account Balance | Account balance information |
| 📦 Package Information | Available telecom packages |
| 📡 Network Status | Simulated network information |
| 📝 Complaint Workflow | Confirmation and submission process |
| 🛡️ Input Validation | Validates API and tool arguments |
| 🔐 Security | Environment-based secret management |
| 📋 Structured Responses | Pydantic-based schemas |
| 🧾 Request Tracking | Unique request IDs |
| ⚠️ Exception Handling | Centralized error handling |
| 🧪 Automated Testing | Pytest test suite |
| 📝 Secure Logging | Sensitive-data redaction |

---

## 🌎 3. Supported Languages

The assistant is designed to support the following languages:

| No. | Language | Locale |
|---:|---|---|
| 1 | Bangla | `bn-BD` |
| 2 | English (US) | `en-US` |
| 3 | English (UK) | `en-GB` |
| 4 | Hindi | `hi-IN` |
| 5 | Arabic | `ar` |
| 6 | Simplified Chinese | `zh-CN` |
| 7 | Japanese | `ja-JP` |
| 8 | Spanish | `es` |

The assistant is designed to detect the customer's language and respond accordingly. Language detection and response quality depend on the underlying LLM.

---

## 🛠️ 4. Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12 | Core programming language |
| FastAPI | Backend API framework |
| Groq API | LLM inference |
| OpenAI GPT-OSS 20B | Language model |
| Pydantic | Data validation and schemas |
| Uvicorn | ASGI application server |
| Pytest | Automated testing |
| Python Logging | Application logging |
| Git | Version control |
| GitHub | Source code management |

---

## 🏗️ 5. Project Architecture

The application follows a modular architecture separating API endpoints, business tools, services, schemas, and core application components.

### Directory Structure

```text
Telecom_AI_Assistant/
│
├── app/
│   ├── __init__.py
│   │
│   ├── agents/
│   │   └── __init__.py
│   │
│   ├── api/
│   │   ├── __init__.py
│   │   ├── chat.py
│   │   └── complaints.py
│   │
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py
│   │   ├── logging_config.py
│   │   ├── exception_handlers.py
│   │   └── request_middleware.py
│   │
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── chat.py
│   │   └── complaint.py
│   │
│   ├── services/
│   │   ├── llm_service.py
│   │   ├── safety_service.py
│   │   └── complaint_confirmation_service.py
│   │
│   └── tools/
│       ├── __init__.py
│       ├── data_balance.py
│       ├── account_balance.py
│       ├── package_service.py
│       ├── network_service.py
│       └── complaint_service.py
│
├── data/
│   └── knowledge_base/
│
├── logs/
│
├── tests/
│   ├── __init__.py
│   ├── test_llm_service.py
│   ├── test_safety.py
│   ├── test_chat_api.py
│   ├── test_exception_handlers.py
│   ├── test_logging_security.py
│   ├── test_telecom_tools.py
│   └── test_complaints_api.py
│
├── .env
├── .env.example
├── .gitignore
├── README.md
├── main.py
└── requirements.txt
```

*Note: `.env`, logs, and the virtual environment are local development resources and are excluded from Git tracking where configured.*

### Architecture Responsibilities

- **API Layer:** Handles incoming customer requests.
- **Core Layer:** Manages configuration, logging, middleware, and exceptions.
- **Schemas Layer:** Defines structured request and response models.
- **Services Layer:** Handles LLM communication, safety checks, and complaint confirmation.
- **Tools Layer:** Provides controlled telecom service operations.
- **Tests Layer:** Validates application behavior and security-related checks.

---

## ⚙️ 6. Installation and Setup

### Prerequisites

- Python 3.12
- Git
- Internet connection
- Groq API account and API key

### Step 1: Clone the Repository

```bash
git clone https://github.com/mahabub1993-prog/Telecom-Multilingual-AI-Assistant.git
```

### Step 2: Navigate to the Project

```bash
cd Telecom-Multilingual-AI-Assistant
```

### Step 3: Create a Virtual Environment

```powershell
py -3.12 -m venv venv
```

### Step 4: Activate the Virtual Environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 5: Install Dependencies

```powershell
python -m pip install -r requirements.txt
```

### Step 6: Configure Environment Variables

Create a `.env` file in the project root directory.

Use `.env.example` as the configuration template.

```env
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=openai/gpt-oss-20b
```

Get your Groq API key from:

https://console.groq.com/

**Security Notice:** Never share your API key or commit your `.env` file to GitHub.

### Step 7: Run the Application

```powershell
python -m uvicorn main:app --reload
```

The application will run locally at:

`http://127.0.0.1:8000`

---

## 🔌 7. API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Welcome endpoint |
| GET | `/health` | Application health check |
| GET | `/info` | Application information |
| POST | `/api/v1/chat/` | Multilingual AI chat |
| POST | `/api/v1/complaints/confirmation` | Request complaint confirmation |
| POST | `/api/v1/complaints/submit` | Submit confirmed complaint |

### Interactive API Documentation

After starting the application, access the Swagger UI documentation:

`http://127.0.0.1:8000/docs`

---

## 🔧 8. AI Function Calling and Tool Execution

The assistant uses an explicit tool registry to control which functions the LLM is allowed to execute.

### Available AI Tools

| Tool | Function |
|---|---|
| `data_balance` | Retrieves customer data usage information |
| `account_balance` | Retrieves account balance information |
| `package_service` | Retrieves available telecom packages |
| `network_service` | Retrieves simulated network information |

### Tool Execution Workflow

1. Customer submits a natural language request.
2. The LLM interprets the request.
3. The model determines whether an authorized tool is needed.
4. The application validates the tool name and arguments.
5. The authorized tool executes.
6. Tool results are returned to the LLM.
7. The assistant generates a customer-friendly response.

**Important:** The AI tool registry contains only the four read-only telecom tools. Complaint submission is handled separately through the complaint API workflow.

---

## 📝 9. Complaint Confirmation Workflow

Complaint submission follows a separate confirmation and token-validation process.

### Workflow

**Step 1 — Request Confirmation**

`POST /api/v1/complaints/confirmation`

The application validates the submitted customer details and generates a short-lived confirmation token.

**Step 2 — Submit Complaint**

`POST /api/v1/complaints/submit`

The application validates the token and the associated complaint details before processing the submission.

### Security Properties

- Short-lived confirmation token.
- Five-minute token expiry.
- Single-use token validation.
- Token bound to the submitted complaint details.
- AI assistant cannot directly submit complaints.

### Current Limitations

The token mechanism currently uses in-memory storage.

It does not provide independent customer identity verification. Production implementation requires authenticated customer sessions, persistent storage, and additional authorization controls.

---

## 🛡️ 10. Security and Validation

Security-conscious development practices include:

- Environment-based API key management.
- Pydantic request validation.
- Explicit tool registry and allowlisting.
- Tool argument validation.
- Restricted AI tool permissions.
- Centralized exception handling.
- Request ID middleware.
- Sensitive-data redaction in logs.
- Short-lived, single-use complaint confirmation tokens.

### Production Security Considerations

The current implementation is a development and portfolio demonstration.

Before production deployment, additional work is required:

- Customer authentication and authorization.
- Persistent database-backed token storage.
- Multi-worker-safe token management.
- Secure customer data storage.
- Rate limiting and abuse protection.
- Monitoring and audit logging.
- Security and penetration testing.
- Authorized integration with telecom operator systems.

---

## 🧪 11. Automated Testing

The project uses Pytest for automated testing.

### Run All Tests

```powershell
python -m pytest -v
```

### Latest Recorded Test Results

| Test Metric | Result |
|---|---:|
| Total Tests Passed | 143 |
| Failed Tests | 0 |
| Status | Passed |

The latest recorded full test run completed successfully with **143 passed tests and 1 non-fatal warning**.

### Testing Areas

- LLM service behavior.
- Safety validation.
- Chat API.
- Telecom tool execution.
- Tool argument validation.
- Complaint API workflow.
- Exception handling.
- Logging security.

---

## 🚧 12. Development Roadmap

The project is being developed incrementally with a zero-cost-first approach.

### Planned Enhancements

- [ ] LangGraph-based agent workflows.
- [ ] Retrieval-Augmented Generation (RAG).
- [ ] ChromaDB vector database integration.
- [ ] Telecom knowledge base and FAQ retrieval.
- [ ] Streamlit-based user interface.
- [ ] SQLite/PostgreSQL database integration.
- [ ] Expanded automated and integration testing.
- [ ] Docker containerization.
- [ ] GitHub Actions CI/CD.
- [ ] Cloud deployment.
- [ ] Customer authentication and authorization.
- [ ] Real telecom operator API integration, subject to authorized access.

---

## 🎯 13. Learning and Portfolio Objectives

This project demonstrates practical AI Engineering and backend development concepts:

- Large Language Model integration.
- Prompt engineering.
- Function calling.
- Structured outputs.
- Multilingual AI applications.
- FastAPI development.
- Modular Python architecture.
- API validation.
- Secure tool execution.
- Automated testing.
- AI-powered customer support workflows.

---

## ⚠️ 14. Disclaimer

This is an independent educational and portfolio project.

It is not affiliated with, endorsed by, or officially connected to any telecom operator.

All customer records, balances, packages, network information, and service responses are simulated for development and demonstration purposes.

No real telecom customer data or operator systems are connected.

---

## 👨‍💻 15. Author

**Md. Mahabub Hossain**

GitHub Profile:  
https://github.com/mahabub1993-prog

### Project Repository

https://github.com/mahabub1993-prog/Telecom-Multilingual-AI-Assistant

---

## ⭐ Support the Project

If you find this project interesting, explore the repository, follow its development, and share your feedback.

**Built with Python, FastAPI, Groq, and GPT-OSS 20B.**


## Complaint Confirmation & Security Testing

The complaint submission workflow uses a short-lived, single-use confirmation token to help prevent unauthorized changes to complaint details and token replay.

### Workflow

1. **Request Confirmation:** Submit the customer's phone number, complaint category, and description to `POST /api/v1/complaints/confirmation`.
2. **Receive Token:** The API generates a confirmation token with a 5-minute expiry.
3. **Submit Complaint:** Send the token and the exact same complaint details to `POST /api/v1/complaints/submit`.
4. **Verify & Consume:** The server validates the token, expiry, and complaint details. A successfully verified token can only be used once.

### Live API Security Test Results

| Test Case | Expected HTTP Status | Actual HTTP Status | Result |
|---|---:|---:|---|
| Valid Token Submission | 200 | 200 | PASS |
| Token Reuse Prevention | 403 | 403 | PASS |
| Expired Token Rejection | 403 | 403 | PASS |
| Description Tampering Prevention | 403 | 403 | PASS |
| Phone Number Tampering Prevention | 403 | 403 | PASS |
| Category Tampering Prevention | 403 | 403 | PASS |

**Result: 6/6 live API workflow tests passed.**

### Security Notes & Production Considerations

- Confirmation tokens are generated using secure random values.
- Only token hashes are stored in the in-memory token store.
- Tokens expire after 5 minutes.
- Successfully used tokens cannot be reused.
- Complaint details must match the details bound to the confirmation token.
- The AI assistant does not have access to the complaint submission function or confirmation tokens.

**Current limitations:**

- Token storage is in-memory and is cleared when the application restarts.
- In-memory storage is not shared across multiple application workers.
- The confirmation endpoint does not independently authenticate customer identity.
- Production deployment should use authenticated customer sessions, persistent token storage, appropriate rate limiting, and reliable transaction handling.

**Note:** These tests validate the complaint confirmation workflow and its tampering/replay protections. They do not constitute a complete security audit or prove full production security.
