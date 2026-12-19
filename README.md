# Enterprise AI Assistant

A multi-provider AI assistant built with Python, FastAPI and LangChain, designed to support enterprise knowledge retrieval, intelligent agents and automated workflows.

## Current Features

- RESTful API with FastAPI
- Gemini and Groq integration
- Dynamic AI provider selection using the Factory design pattern
- Pydantic request and response validation
- Structured invoice extraction from plain text
- Dependency injection
- Centralized environment configuration
- Custom exception handling
- Asynchronous AI requests
- Interactive Swagger API documentation

## Technology Stack

- Python 3.12+
- uv
- FastAPI
- Uvicorn
- Pydantic
- LangChain
- Google Gemini
- Groq (Qwen)

## Getting Started

### Install dependencies

```bash
uv sync
```

### Configure environment variables

```bash
cp .env.example .env
```

Add your Google and Groq API keys to the `.env` file. Ensure the configured model IDs are available to your account.

### Start the development server

```bash
uv run uvicorn enterprise_ai_assistant.main:app --reload --port 8000
```

## API Documentation

Swagger: http://localhost:8000/docs

ReDoc: http://localhost:8000/redoc

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | / | Welcome message |
| GET | /api/v1/health | Application health check |
| POST | /api/v1/chat | Generate an AI response |
| POST | /api/v1/invoices/extract | Extract invoice details and flag NGN invoices for approval |

### Example Chat Request

```json
{
  "message": "What is artificial intelligence?",
  "provider": "gemini"
}
```

Supported providers: `gemini` and `groq`.

### Invoice Extraction

Send 10 to 20,000 characters of invoice text to `POST /api/v1/invoices/extract`. The optional `provider` field accepts `gemini` (default) or `groq`.

**Example request**

```json
{
  "text": "Invoice INV-042 from Lagos Software Ltd. Issued 2026-12-01. Due 2026-12-31. Annual software subscription. Total NGN 125,000.",
  "provider": "gemini"
}
```

**Example response**

```json
{
  "data": {
    "invoice_number": "INV-042",
    "vendor": "Lagos Software Ltd",
    "amount": 125000.0,
    "currency": "NGN",
    "category": "software",
    "invoice_date": "2026-12-01",
    "due_date": "2026-12-31"
  },
  "requires_approval": true,
  "provider": "gemini"
}
```

For NGN invoices, `requires_approval` is `true` for amounts of ₦100,000 or more and `false` for smaller amounts. It is `null` when the amount is missing or the currency is unknown or different from NGN.

## Development Roadmap

- [x] Backend foundation
- [x] Gemini integration
- [x] Groq integration
- [x] Dynamic provider selection
- [x] Prompt templates and LCEL
- [x] Structured outputs
- [ ] Token usage tracking
- [ ] PostgreSQL and authentication
- [ ] Conversation history and memory
- [ ] Response streaming
- [ ] RAG and vector databases
- [ ] Vectorless RAG
- [ ] AI agents and tool calling
- [ ] LangGraph workflows
- [ ] Guardrails and evaluations
- [ ] React frontend
- [ ] Docker and deployment

## Project Status

Currently under active development.
