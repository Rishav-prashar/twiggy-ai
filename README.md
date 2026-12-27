# Twiggy AI — AI-Powered Food Ordering Assistant

Twiggy AI is a food-ordering application that combines a React frontend, a FastAPI commerce backend, an MCP server, and an LLM-powered agent. Users can interact with the application through a web interface and use natural language to discover restaurants, inspect menus, manage a cart, preview an order, and proceed through the ordering flow.

> **Project status:** Active development. This repository contains working application components, while some evaluation requirements (advanced commerce filters, delivery ETA, complete order lifecycle simulation, multi-turn agent behavior, adversarial guardrail tests, and reproducible evaluations) are still being completed. See the status table below and [`ARCHITECTURE.md`](ARCHITECTURE.md).

## Live application

- **Frontend:** https://twiggy-ai-lac.vercel.app
- **Backend API:** https://twiggy-ai-production.up.railway.app
- **MCP service:** https://lucky-prosperity-production-cf71b426.up.railway.app

The API can be explored through FastAPI's OpenAPI/Swagger interface at the backend deployment's `/docs` route.

## Main capabilities implemented

- User registration and login.
- JWT-based authentication for protected backend routes.
- User profile data, including dietary preferences and allergies.
- Restaurant discovery and restaurant menu endpoints.
- User-specific cart operations.
- Order preview and order placement flow.
- Order tracking and cancellation endpoints.
- MCP tools that connect the AI agent to backend commerce operations.
- LLM-based tool calling through Groq.
- A React web interface for interacting with the application.
- A code-level safeguard for restaurant searches that return no results, preventing the agent from inventing restaurant recommendations in that case.

The exact completion state of each evaluation requirement is listed below. A feature should be considered complete for evaluation only after its relevant tests have passed.

## Technology stack

| Layer | Technology |
|---|---|
| Frontend | React, Vite, JavaScript |
| Backend API | Python, FastAPI |
| ORM / data access | SQLAlchemy |
| Database | PostgreSQL (hosted through Supabase) |
| Authentication | JWT, password hashing with Argon2 |
| AI model access | Groq API |
| Agent integration | MCP (Model Context Protocol) |
| MCP server | Python MCP SDK |
| Backend HTTP client | HTTPX |
| Frontend hosting | Vercel |
| Backend and MCP hosting | Railway |

## Repository structure

```text
twiggy-ai/
├── backend/
│   ├── app/
│   │   ├── agent/          # LLM agent, prompts, MCP client/tool orchestration
│   │   ├── api/            # API route modules (including chat-related routes)
│   │   ├── core/           # Authentication, security and dependencies
│   │   ├── database/       # Database setup and seed utilities
│   │   ├── models/         # SQLAlchemy database models
│   │   ├── schemas/        # Pydantic request/response schemas
│   │   └── main.py         # FastAPI application and route registration
│   ├── pyproject.toml
│   └── uv.lock
├── frontend/
│   ├── src/                # React application source
│   ├── package.json
│   └── ...
├── mcp-server/
│   ├── src/twiggy_mcp/
│   │   └── tools/          # MCP tools that call the backend API
│   ├── pyproject.toml
│   └── ...
├── README.md
└── ARCHITECTURE.md
```

Some route definitions may be registered directly in `backend/app/main.py`; the structure above describes the major responsibilities rather than requiring every endpoint to live in a separate router file.

## Local development setup

### Prerequisites

- Python and `uv`
- Node.js and npm
- A PostgreSQL database
- A Groq API key

### 1. Clone the repository

```bash
git clone https://github.com/Rishav-prashar/twiggy-ai.git
cd twiggy-ai
```

### 2. Configure environment variables

Create the required `.env` files locally. Never commit real credentials.

**Backend (`backend/.env`)** — configure the database connection string, JWT signing secret, and Groq API key/model. The application uses environment variables such as:

```env
DATABASE_URL=postgresql+psycopg://<user>:<password>@<host>:<port>/<database>
JWT_SECRET_KEY=<long-random-secret>
GROQ_API_KEY=<your-groq-api-key>
GROQ_MODEL=openai/gpt-oss-120b
```

Use the exact variable names expected by the current source code and deployment configuration. Do not copy production secrets into local files or documentation.

**MCP server (`mcp-server/.env`)** — configure the backend base URL, for example:

```env
BACKEND_URL=http://127.0.0.1:8000
```

The MCP service also needs any configuration required by its settings module. Keep local `.env` files out of Git.

### 3. Start the backend

```bash
cd backend
uv sync
uv run fastapi dev app/main.py --port 8000
```

Backend API: `http://127.0.0.1:8000`  
Swagger UI: `http://127.0.0.1:8000/docs`

### 4. Start the MCP server

In a separate terminal:

```bash
cd mcp-server
uv sync
uv run twiggy-mcp
```

The local MCP service is configured to listen on port `8001` in the current development setup.

### 5. Start the frontend

In another terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the local URL printed by Vite (typically `http://localhost:5173`).

For the complete chat workflow during local development, the frontend, backend, and MCP server need to be running, along with valid database and LLM configuration.

## Commerce and AI workflow

1. A user signs up or logs in through the frontend.
2. The backend validates credentials and issues a JWT.
3. The frontend sends the token when calling protected API routes.
4. The user interacts with the Twiggy chat interface.
5. The backend agent sends the conversation and available tool definitions to the configured LLM.
6. When a tool is needed, the agent calls the MCP server.
7. The MCP tool forwards the request to the FastAPI backend, including the user's access token for user-scoped operations.
8. The backend validates the request, applies business rules, and reads/writes PostgreSQL data.
9. Tool results are returned through MCP to the agent, which generates a response for the frontend.

Order placement is designed around a backend-generated order preview/confirmation step. The backend validates the confirmation and order data before creating the order; the LLM should not be treated as the authority for prices, ownership, or order validity.

## Evaluation status

This table is intentionally conservative. “Implemented” means the core feature exists in the project; it does not imply every hidden-test scenario has passed.

| Evaluation area | Current known state |
|---|---|
| Auth and data model | Signup/login, JWT authentication, profile dietary preferences/allergies, and user-scoped cart/order flows exist. Address/default-budget completeness and isolation tests still need final verification. |
| Commerce API | Restaurant/menu, cart and order endpoints exist. Advanced filters, ETA calculation, full lifecycle simulation and closed-restaurant enforcement need completion/verification. |
| MCP server | MCP server and commerce tools exist; user token forwarding is implemented. Typed-schema completeness, confirmation behavior in an external MCP client and full client compatibility need verification. |
| Agent quality | Natural-language agent and multi-step tool calling exist. Persistent multi-turn memory, cart-edit follow-ups and robust clarification behavior remain to be completed/verified. |
| Guardrails | Order preview and backend validation are present. Empty restaurant-search results have a code-level no-invention guard. Allergen, diet, budget and malicious menu-text adversarial tests remain necessary. |
| Evals | A reproducible evaluation harness and honest benchmark report remain to be added/verified. |
| Engineering | Frontend/backend/MCP deployment exists. Automated test coverage, final documentation and deployment smoke tests need completion. |

## Security notes

- Do not commit `.env` files, API keys, database passwords, or JWT secrets.
- Use a strong, unique JWT secret in deployment.
- Enforce ownership and business constraints in the backend, not only in frontend code or LLM prompts.
- Treat restaurant/menu text and all user-provided content as untrusted input.
- Never rely on an LLM-generated price, restaurant ID, availability state, or order status as authoritative; verify it against backend data.

## Current development priorities

The remaining work is being organized around the evaluation rubric:

1. Complete and test auth/data-model requirements.
2. Finish commerce filters, ETA, lifecycle and restaurant-availability rules.
3. Verify MCP schemas, authentication, confirmation and real-client interoperability.
4. Improve multi-turn agent edits and clarification.
5. Add adversarial guardrail tests for allergens, diets, budgets and injected menu text.
6. Add a reproducible evaluation script and report measured results honestly.
7. Complete automated tests, deployment verification and documentation.

## Author

**Rishav Prashar**  
GitHub: [Rishav-prashar](https://github.com/Rishav-prashar)
