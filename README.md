# Enterprise AI Assistant

A multi-provider AI assistant built with Python, FastAPI and LangChain, designed to support enterprise knowledge retrieval, intelligent agents and automated workflows.

## Current Features

- RESTful API with FastAPI
- Gemini and Groq integration
- Dynamic AI provider selection using the Factory design pattern
- Pydantic request and response validation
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

### Example Chat Request

```json
{
  "message": "What is artificial intelligence?",
  "provider": "gemini"
}
```

Supported providers: `gemini` and `groq`.

## Development Roadmap

- [x] Backend foundation
- [x] Gemini integration
- [x] Groq integration
- [x] Dynamic provider selection
- [ ] Prompt templates and LCEL
- [ ] Structured outputs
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