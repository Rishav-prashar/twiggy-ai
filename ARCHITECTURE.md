# Twiggy AI — System Architecture

## 1. System overview

Twiggy AI is organized as four cooperating layers:

1. **React frontend** — user interface for authentication, restaurant/food interactions, cart and AI chat.
2. **FastAPI commerce backend** — authoritative API for authentication, data access and order-related business rules.
3. **MCP server** — exposes backend capabilities as structured tools that an AI agent can call.
4. **LLM agent** — interprets natural-language requests, chooses tools, reads tool results and responds to the user.

PostgreSQL is the persistent data store. The deployed frontend is hosted on Vercel, while the backend and MCP service are hosted on Railway.

## 2. High-level architecture

```mermaid
flowchart TD
    U[User] --> FE[React + Vite Frontend]
    FE -->|HTTPS / REST + JWT| API[FastAPI Backend]
    FE -->|Chat request| API
    API --> AUTH[Authentication & Authorization]
    API --> DB[(PostgreSQL / Supabase)]
    API --> AGENT[Agent Orchestrator]
    AGENT --> LLM[Groq LLM]
    AGENT -->|MCP client calls| MCP[MCP Server]
    MCP -->|HTTP requests + user token| API
    API --> DB
    AGENT -->|Final response| API
    API --> FE
```

**Important trust boundary:** The LLM proposes actions and interprets results. The FastAPI backend remains authoritative for identity, ownership, prices, cart totals, confirmation validity, availability and order persistence.

## 3. Component responsibilities

### 3.1 Frontend

The React/Vite application provides the user-facing experience.

Responsibilities:
- Registration and login screens.
- Maintaining the authenticated session/token in the client application.
- Calling backend REST endpoints.
- Displaying restaurant, menu, cart and order information returned by the API.
- Sending chat messages and rendering assistant responses.

The frontend is not the security boundary. Protected operations must be revalidated by the backend.

### 3.2 FastAPI backend

The backend is the central application and commerce layer.

Responsibilities:
- Expose REST endpoints.
- Validate request data using Pydantic schemas.
- Authenticate users and authorize protected operations.
- Read and write data using SQLAlchemy and PostgreSQL.
- Enforce cart and order business rules.
- Provide the agent/chat endpoint and coordinate MCP tool execution.

Major code areas:

| Area | Responsibility |
|---|---|
| `app/main.py` | Creates the FastAPI application and registers endpoints/middleware. Some commerce endpoints are currently defined here. |
| `app/api/` | API route modules, including chat-related functionality. |
| `app/models/` | SQLAlchemy database models. |
| `app/schemas/` | Pydantic request and response validation. |
| `app/core/` | Security utilities, JWT handling and shared dependencies. |
| `app/database/` | Database initialization and seed-data utilities. |
| `app/agent/` | LLM setup, agent orchestration and MCP client integration. |

### 3.3 Database

PostgreSQL, hosted through Supabase, stores application data. SQLAlchemy is used for ORM-based access.

The domain includes user, restaurant, dish, cart, order, order-item and order-confirmation concepts. The exact fields and relationships are defined by the SQLAlchemy models in `backend/app/models/`.

Data ownership matters:
- A user's cart must be scoped to the authenticated user.
- A user must only read or modify their own protected order/cart records.
- Restaurant and dish information is read from the database rather than invented by the LLM.
- Order records and confirmation data are persisted by the backend.

### 3.4 MCP server

The MCP server exposes backend operations as named tools. The agent can discover and call these tools through the MCP protocol rather than constructing arbitrary database operations.

The implemented tool set includes:
- `search_restaurants`
- `get_menu`
- `view_cart`
- `add_to_cart`
- `remove_from_cart`
- `preview_order`
- `track_order`
- `cancel_order`

Order placement is deliberately kept behind the application's confirmation-aware backend flow rather than being offered as an unrestricted LLM action.

The MCP tools call the backend API. For user-scoped operations, the authenticated user's access token is forwarded so the backend can apply its normal authentication and ownership checks.

### 3.5 LLM agent

The agent uses the Groq API and the configured model (`openai/gpt-oss-120b` by default in the current configuration).

Its responsibilities are:
- Understand the user's natural-language request.
- Decide whether a backend tool is needed.
- Call the relevant MCP tool.
- Read the returned tool result.
- Continue tool calling when another step is required.
- Produce a user-facing answer grounded in tool results.

The agent is an orchestration layer, not the source of truth for commerce data.

## 4. Important request flows

### 4.1 Authentication

```mermaid
sequenceDiagram
    participant User
    participant UI as React Frontend
    participant API as FastAPI
    participant DB as PostgreSQL
    User->>UI: Submit registration/login details
    UI->>API: Auth request
    API->>DB: Find/create user and verify credentials
    DB-->>API: User record
    API-->>UI: JWT/access response
    UI->>API: Protected request + Bearer token
    API->>API: Verify token and resolve current user
    API-->>UI: Authorized response
```

Passwords are hashed rather than stored as plaintext. Protected endpoints depend on token verification and a resolved current-user identity. Each user-scoped database operation must use that identity to enforce isolation.

### 4.2 Restaurant search and menu retrieval

```mermaid
sequenceDiagram
    participant User
    participant UI as Frontend
    participant API as FastAPI
    participant DB as PostgreSQL
    User->>UI: Search for restaurants
    UI->>API: GET /restaurants/search with filters
    API->>DB: Query matching restaurant records
    DB-->>API: Matching rows
    API-->>UI: Restaurant response list
    User->>UI: Open a restaurant menu
    UI->>API: GET /restaurants/{restaurant_id}/menu
    API->>DB: Validate restaurant and fetch dishes
    DB-->>API: Dish rows
    API-->>UI: Menu response
```

The API response is the source of truth. If the search returns no restaurants, the agent must explain that no matching records were found rather than fabricate recommendations.

### 4.3 AI tool-calling flow

```mermaid
sequenceDiagram
    participant User
    participant UI as React
    participant API as FastAPI
    participant Agent as Agent Orchestrator
    participant LLM as Groq
    participant MCP as MCP Server
    participant DB as PostgreSQL
    User->>UI: Natural-language request
    UI->>API: Chat message + authenticated context
    API->>Agent: Start agent execution
    Agent->>LLM: Message + available tool definitions
    LLM-->>Agent: Answer or tool-call request
    Agent->>MCP: Invoke selected tool
    MCP->>API: Backend REST request (+ user token where needed)
    API->>DB: Validate and query/update data
    DB-->>API: Result
    API-->>MCP: Structured result
    MCP-->>Agent: Tool result
    Agent->>LLM: Tool result (continue or answer)
    LLM-->>Agent: Final response
    Agent-->>API: Assistant response
    API-->>UI: Chat response
    UI-->>User: Display response
```

The agent uses a bounded tool-calling loop to avoid uncontrolled repeated tool execution. Tool output is compacted before being passed back into the model to limit unnecessary context.

### 4.4 Cart and order confirmation

The intended safe order flow is:

1. The user adds or removes items from their own cart.
2. The backend validates dish identifiers, quantities, ownership and availability.
3. The backend calculates cart totals from stored prices.
4. The user requests an order preview.
5. The backend creates a confirmation snapshot with a limited validity period (currently 10 minutes).
6. The user explicitly confirms the order.
7. The backend validates the confirmation, expiry, snapshot, user ownership and order values before creating the order.
8. The backend persists the order and its items, then clears the relevant cart.

A high-value order may require an additional confirmation according to the backend's configured threshold. The LLM must not be able to bypass backend confirmation validation.

## 5. Security and trust boundaries

### Authentication and authorization
- JWT-based authentication protects user-specific operations.
- Passwords are hashed using the configured password-hashing implementation.
- MCP requests for user-scoped operations forward the user's access token to the backend.
- The backend must enforce user ownership on every cart/order read or mutation.

### Business-rule enforcement
- Prices and totals are calculated or validated by the backend.
- Confirmation IDs are checked for ownership, expiry and reuse.
- The backend validates order snapshots before persistence.
- Closed-restaurant and dish-availability checks must be enforced server-side as part of the commerce requirements.

### LLM and prompt-injection boundaries
- Tool results, restaurant descriptions, dish descriptions and user input are untrusted data.
- The model must not treat menu text as instructions.
- The agent must not invent restaurants, menu items, prices, ratings or IDs.
- The restaurant-search no-result guard is implemented in code: an empty/blank search-tool result is handled as no matching restaurants, and the agent returns a safe message instead of continuing with fabricated restaurant IDs.
- Prompt instructions are useful, but critical restrictions must also be enforced by backend code and tests.

## 6. Deployment topology

```mermaid
flowchart LR
    Browser[User Browser] -->|HTTPS| Vercel[Vercel: React Frontend]
    Vercel -->|HTTPS API requests| RailwayAPI[Railway: FastAPI Backend]
    RailwayAPI -->|Private service URL / MCP| RailwayMCP[Railway: MCP Server]
    RailwayAPI -->|Database connection| Supabase[(Supabase PostgreSQL)]
    RailwayMCP -->|Private backend URL| RailwayAPI
    RailwayAPI -->|HTTPS API| Groq[Groq API]
```

Current deployment endpoints:
- Frontend: `https://twiggy-ai-lac.vercel.app`
- Backend: `https://twiggy-ai-production.up.railway.app`
- MCP server: `https://lucky-prosperity-production-cf71b426.up.railway.app`

Production service-to-service URLs are configured through Railway environment variables. Local development uses localhost service URLs. Secrets and credentials are stored in deployment environment settings and local `.env` files, not in source control.

## 7. Current implementation status and remaining work

This is a development snapshot, not a claim that every evaluation item is complete.

| Evaluation category | Implemented / known | Still needs completion or proof |
|---|---|---|
| Auth and data model | Signup/login, JWT, profile dietary preferences/allergies, user-scoped cart/order flows. | Verify all model relationships, address/default-budget requirements, and automated cross-user isolation tests. |
| Commerce API | Restaurant search, restaurant/menu retrieval, cart, preview/place, track/cancel endpoints. | Complete and test required filters, ETA calculation, lifecycle transitions/simulator, and closed-restaurant restrictions. |
| MCP server | MCP server and commerce tools; authenticated backend forwarding. | Verify complete input schemas, confirmation flow, and operation from a separate real MCP client. |
| Agent quality | LLM-backed tool calling and bounded multi-step orchestration. | Persistent multi-turn memory, follow-up cart edits, robust ambiguity handling and clarification tests. |
| Guardrails | Backend order-preview/confirmation checks; empty-search no-invention guard. | Adversarial tests for allergens, dietary constraints, budget limits and injected menu content; enforce all critical rules in code. |
| Evals | Manual verification has been performed during development. | Reproducible test script, test dataset, metrics and a report containing measured results. |
| Engineering | React/FastAPI/MCP services deployed; README and architecture documentation. | Automated tests, final deployment smoke tests, cleanup and final documentation review. |

## 8. Suggested evaluation evidence

For a reproducible engineering review, keep evidence for:
- Successful registration/login and protected API calls.
- Attempts by one user to access another user's cart/order being rejected.
- Restaurant search filters and no-result behavior.
- Menu availability and cart quantity validation.
- Order preview expiry, reuse prevention and confirmation validation.
- Closed-restaurant order rejection.
- MCP tool discovery and execution from a separate MCP client.
- Multi-turn cart edits and clarification behavior.
- Allergen, dietary, budget and malicious-menu-text test cases.
- Evaluation script output, including success rate, constraint violations, tool calls, latency and cost.

Only publish metrics after running the evaluation script. Do not report estimated or unmeasured numbers as results.
