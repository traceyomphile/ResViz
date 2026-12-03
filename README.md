# ResViz — Resolution Visualiser

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-19-149ECA?logo=react&logoColor=white)
![TypeScript](https://img.shields.io/badge/TypeScript-Frontend-3178C6?logo=typescript&logoColor=white)
![Redis](https://img.shields.io/badge/Redis-Session%20storage-DC382D?logo=redis&logoColor=white)
![Vite](https://img.shields.io/badge/Vite-8-646CFF?logo=vite&logoColor=white)
[![ResViz CI](https://github.com/traceyomphile/ResViz/actions/workflows/ci.yml/badge.svg?branch=ScrumMaster)](https://github.com/traceyomphile/ResViz/actions/workflows/ci.yml)

**An interactive, browser-based tool for understanding automated reasoning in propositional logic.**

ResViz turns a knowledge base and a logical query into an explainable resolution proof. Instead of simply returning whether a proposition follows from a set of premises, it shows how formulas are transformed into conjunctive normal form (CNF), how clauses interact and how a contradiction can establish logical entailment.

The application combines a Python reasoning engine, a FastAPI REST API, Redis-backed temporary project workspaces and a React/TypeScript visual interface. It is designed for students, educators and anyone exploring symbolic artificial intelligence, formal logic or automated theorem proving.

Developed as a Computer Science capstone team project at the University of Cape Town.

> This README documents the ResViz implementation with the setup, test-harness and documentation maintenance changes applied. It distinguishes local development from proposed production improvements.

## Contents

- [Motivation](#motivation)
- [Features](#features)
- [How to use ResViz](#how-to-use-resviz)
- [Worked example](#worked-example)
- [Reasoning engine](#reasoning-engine)
- [System architecture](#system-architecture)
- [Repository structure](#repository-structure)
- [Getting started](#getting-started)
- [API reference](#api-reference)
- [Testing and build](#testing-and-build)
- [Troubleshooting](#troubleshooting)
- [Limitations and future work](#limitations-and-future-work)

## Motivation

Resolution is a fundamental inference rule in automated reasoning. However, even small knowledge bases can produce numerous clauses, alternative derivations and dead ends. A final Boolean result does little to explain why a conclusion follows or which premises contributed to the proof.

ResViz makes these intermediate operations visible. Users can construct their own logical examples, inspect CNF transformations and follow the inferences leading to the empty clause. The application brings together theoretical computer science, symbolic AI, algorithms, API development and interactive visualisation in a single learning environment.

## DEMO



https://github.com/user-attachments/assets/432bf2b3-3bb2-4b71-b27e-97d895154396



## Features

| Area | Implemented functionality |
| --- | --- |
| Project management | Create, open, rename, delete, import and export projects as JSON. |
| Knowledge bases | Type formulas, upload `.txt`, `.kb` or `.json` files, save named knowledge bases, edit or remove entries, and export knowledge bases. |
| Formula validation | Validate syntax, use descriptive proposition identifiers and attach human-readable annotations. |
| CNF conversion | Apply logical equivalences and display the source formula, transformation rule and resulting expression at each recorded step. |
| Query reasoning | Negate the goal and combine its clauses with the premises from the project's knowledge bases. |
| Resolution engine | Generate resolvents, rank candidates, eliminate tautological results and track proof steps. |
| Resolution graph | Explore clause pairs and complementary pivots, recording new derivations, alternative derivations and dead ends within resource limits. |
| Proof visualisation | Interactive proof tree, proof steps, project clauses, zooming, panning, clause selection and a guided walkthrough. |
| Shortest-proof search | Search for a proof with the fewest inferences; distinguish verified optimal proofs from fallback proofs. |
| Sessions | Browser/tab-scoped temporary workspaces without requiring account registration. |
| Interface | Project dashboard, knowledge-base workspace, in-app guide and light/dark themes. |

## How to use ResViz

1. Open the application and enter the project dashboard.
2. Create a project or import a previously exported project JSON file.
3. Open the knowledge-base workspace and enter or upload formulas. Give each saved knowledge base a meaningful name and add optional annotations.
4. Specify the goal to prove. Multiple saved knowledge bases contribute to the project's reasoning input.
5. Convert to CNF and review the resulting clauses, negated goal and recorded conversion rules.
6. Begin resolution. Inspect the proof tree, step-by-step derivations or the project clauses.
7. Walk through the proof to the contradiction when one exists. Reaching the contradiction through the walkthrough allows the project to be marked complete.
8. Export the project before the temporary session expires if you want to preserve your work.

### Formula syntax

| Operation | ASCII | Mathematical symbol | Example |
| --- | --- | --- | --- |
| Negation | `~` | ¬ | `~P` |
| Conjunction | `&` | ∧ | `(P & Q)` |
| Disjunction | `\|` | ∨ | `(P \| Q)` |
| Implication | `->` | → | `(P -> Q)` |
| Biconditional | `<->` | ↔ | `(P <-> Q)` |

Atomic proposition identifiers begin with a letter and may contain letters, digits and underscores. Examples include `A`, `Student`, `Registered` and `Exam_1`. Parenthesise binary expressions explicitly, particularly nested ones, e.g. `((P & Q) -> R)`. These are propositional symbols, not first-order predicates or variables ranging over individuals.

The workspace supports optional human-readable notes using the `::` separator, for example:

```text
Registered :: The student is registered
(Registered -> Eligible) :: Registered students are eligible
```

Annotations describe the meaning of a proposition; they do not alter its logical semantics. When calling the backend formula-validation API directly, inline annotations instead use `Formula: "description"` syntax.

### Upload example

Create `example.kb` (or `example.txt`) with one formula per line:

```text
# Example knowledge base
P
(P -> Q)
(Q -> R)
```

Alternatively, import a knowledge base into the workspace using JSON:

```json
{
  "formulas": ["P", "(P -> Q)", "(Q -> R)"],
  "annotations": ["Initial fact", "First implication", "Second implication"],
  "goal": "R"
}
```

The workspace's JSON parser supports annotations separately from formulas. The direct backend upload route accepts a string array or an object containing `formulas`/`knowledge_base` and an optional `query`/`goal`; do not assume all workspace-specific annotation formats are accepted by that route. Both the frontend file validator and backend upload route enforce a 5 MiB (5 × 1,024² bytes) knowledge-base upload limit.

## Worked example

Suppose the knowledge base contains:

```text
P
(P -> Q)
(Q -> R)
```

Goal: `R`

To establish `KB ⊨ R`, ResViz searches for a contradiction in `KB ∧ ¬R`.

### 1. Convert to CNF

| Clause | Expression | Origin |
| --- | --- | --- |
| C1 | `P` | Initial fact |
| C2 | `~P \| Q` | Eliminate implication in `P -> Q` |
| C3 | `~Q \| R` | Eliminate implication in `Q -> R` |
| C4 | `~R` | Negated goal |

### 2. Resolve complementary literals

One valid proof is:

| Step | Parent clauses | Pivot | Resolvent |
| --- | --- | --- | --- |
| 1 | C3, C4 | R | C5: `~Q` |
| 2 | C2, C5 | Q | C6: `~P` |
| 3 | C1, C6 | P | C7: `□` |

```mermaid
flowchart TD
    C3["C3: ¬Q ∨ R"] --> C5["C5: ¬Q"]
    C4["C4: ¬R"] --> C5
    C2["C2: ¬P ∨ Q"] --> C6["C6: ¬P"]
    C5 --> C6
    C1["C1: P"] --> C7["C7: □"]
    C6 --> C7
```

The empty clause represents contradiction. Therefore the original goal is entailed by the knowledge base. The example is illustrative: the engine may select another valid sequence or assign different IDs to derived clauses.

## Reasoning engine

The backend implements propositional reasoning rather than delegating proof generation to an external AI model or SAT service.

### Lexing and parsing

`Backend/app/src/lexer.py` tokenises ASCII and Unicode operators and identifiers using PLY. `parser.py` constructs a tree of `Node` objects representing propositions, unary negation and binary connectives. Custom Pydantic integration converts these nodes to and from formula strings for API responses and Redis storage.

### CNF conversion

`CNFConverter` applies expression-tree rewrites, including:

- Biconditional elimination: `P ↔ Q` becomes `(P → Q) ∧ (Q → P)`.
- Implication elimination: `P → Q` becomes `¬P ∨ Q`.
- Double-negation elimination and De Morgan's laws.
- Distribution of disjunction over conjunction, followed by extraction of clauses and literals.

Each recorded transformation exposes the original expression, the rule applied and the resulting expression. The conversion endpoint returns the premises' CNF clauses and the negated goal's support clauses separately. The premise transformation steps are returned in source order.

### Guided resolution

`ResolutionEngine` implements a set-of-support-style search seeded by the negated goal. Candidates are kept in a priority queue, ranked by:

1. Smaller resolvent size.
2. More complementary unit clauses available for subsequent inference.
3. Smaller partner clause size.
4. Enqueue order for deterministic tie-breaking.

The engine detects complementary literals, constructs resolvents, suppresses tautologies and tracks processed parent/pivot combinations. It returns parent clause IDs, the selected pivot, the resulting clause and candidate-selection information for the recorded steps. The default step limit is 500.

### Full resolution graph and shortest proof

`FullResolutionEngine` explores pairs across the available clause set, including pairs outside the initial support set. It records the following outcomes:

| Outcome | Meaning |
| --- | --- |
| `derived` | A new clause was generated. |
| `existing` | Another derivation of an already known clause. |
| `tautology` | The resolvent contains a literal and its negation; it is not expanded. |
| `dead_end` | The pair contains no complementary literals. |

Equivalent clauses are shared instead of recursively expanding the same derivation into cycles. The engine uses breadth-first search over sets of available clauses (represented using bitsets) to minimise inference count, accounting for shared subproofs. If the search budget is exhausted, a valid first-derivation proof can be returned without claiming that it is shortest.

The full engine's default resource budgets are 3,000 examined pairs, 160 clauses for new-clause expansion, 5,000 recorded branches, 20,000 proof-search states and 1.5 seconds for shortest-proof search. These are implementation bounds, not promises about the size of every response or the total runtime.

### Interpreting the result

The API runs both engines and derives the final status from the full graph:

| Status | Meaning |
| --- | --- |
| `entailed` | The empty clause was found. |
| `not_entailed` | The explored closure completed without deriving the empty clause. This does not establish that the negation of the goal is entailed. |
| `limit_reached` | Exploration stopped before closure, without a contradiction. The result is inconclusive. |

A contradiction found in the premises alone also establishes classical entailment (an inconsistent knowledge base entails every formula). ResViz is not a paraconsistent logic engine. A shortest proof is labelled verified only when graph exploration and optimality verification support that claim.

## System architecture

```mermaid
flowchart TB
    U[Browser] --> UI[React / TypeScript interface]
    UI --> API[FastAPI REST API]
    API --> SM[SessionManager]
    API --> PM[ProjectManager]
    SM --> REDIS[(Redis)]
    PM --> REDIS
    API --> PARSE[PLY lexer and parser]
    PARSE --> CNF[CNF converter]
    CNF --> RES[Guided resolution engine]
    CNF --> GRAPH[Full resolution graph engine]
    RES --> API
    GRAPH --> API
    UI --> VIEW[Proof tree and walkthrough]
```

### Technology stack

| Layer | Technology | Responsibility |
| --- | --- | --- |
| Interface | React 19, TypeScript, CSS | Workspaces, forms, navigation and proof visualisation |
| Toolchain | Vite 8, npm, ESLint | Development tooling and frontend compilation |
| API | Python, FastAPI, Uvicorn | HTTP routing and application operations |
| Data contracts | Pydantic, pydantic-settings | Validation, serialisation and configuration |
| Logic | PLY, Python data structures | Tokenisation, parsing, CNF conversion and inference |
| Storage | Redis (async client) | Session and project records with expiration |
| Testing | unittest, Vitest, React Testing Library, jsdom | Backend and frontend automated checks |

### Engineering decisions

The application separates HTTP routes, schemas, service-level storage operations, reasoning algorithms, frontend API clients and presentation components. `SessionManager` and `ProjectManager` encapsulate Redis access; logic engines can be exercised without the visual interface. Pydantic models establish API contracts and custom parser-node serialisation. CPU-intensive resolution runs in a thread pool rather than directly on the asynchronous request event loop.

The project uses service-layer and modular decomposition, component composition and deterministic algorithmic strategies. It does not implement a full dependency-injection container or claim strict clean architecture across every module.

### Session and data lifecycle

- The browser receives an HTTP-only `resviz_session` cookie. The frontend generates a tab identifier, stores it in `sessionStorage` and includes it in the `X-Tab-ID` request header.
- The backend derives a session ID using HMAC-SHA256 over the browser and tab identifiers with a configured secret. Protected routes derive the session from the cookie and tab header; `X-Session-ID` is not required by this branch.
- The default session duration is 20 minutes; the default maximum is 10 active sessions per browser. Redis uses expiry timestamps and a Lua script to enforce the creation limit atomically.
- Redis keys include `session:{session_id}`, `project:{session_id}:{project_id}`, `session-owner:{session_id}` and `browser-sessions:{browser_hash}`. Session and project access refresh applicable TTLs.
- Editing a knowledge base or the query invalidates stored reasoning state so that a stale proof is not treated as current.
- Projects are temporary, not durable user accounts. Export JSON files to retain work beyond session expiry or Redis data loss.

## Repository structure

The directory names are case-sensitive on Linux and WSL. In particular, the backend folder is **`Backend/`**, not `backend/`.

```text
ResViz/
├── Backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── router.py
│   │   │   └── routes/
│   │   │       ├── conversion.py
│   │   │       ├── health.py
│   │   │       ├── knowledge_base.py
│   │   │       ├── project.py
│   │   │       └── session.py
│   │   ├── schemas/
│   │   │   ├── knowledge_base.py
│   │   │   ├── project.py
│   │   │   └── session.py
│   │   ├── services/
│   │   │   ├── ProjectManager.py
│   │   │   └── SessionManager.py
│   │   ├── src/
│   │   │   ├── clause.py
│   │   │   ├── cnf_converter.py
│   │   │   ├── full_resolution_graph.py
│   │   │   ├── lexer.py
│   │   │   ├── parser.py
│   │   │   ├── parsetab.py
│   │   │   └── resolution_engine.py
│   │   ├── config.py
│   │   └── main.py
│   ├── tests/
│   ├── .env.example
│   ├── .env.test
│   ├── requirements.txt
│   └── run_tests.py
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── api/                 # HTTP client, sessions, projects, knowledge bases
│   │   ├── assets/
│   │   ├── components/          # Dashboard, workspace, proof views and dialogs
│   │   │   ├── layout/
│   │   │   └── context/
│   │   ├── context/             # Theme context
│   │   ├── test/                # Frontend test setup
│   │   ├── types/               # Navigation, session and formula validation
│   │   ├── utils/               # File parsing, proof trees and exploration
│   │   ├── App.tsx
│   │   ├── App.css
│   │   ├── design-system.css
│   │   ├── index.css
│   │   ├── theme.css
│   │   ├── types.ts
│   │   └── main.tsx
│   ├── .env.example
│   ├── package.json
│   ├── package-lock.json
│   ├── vite.config.ts
│   ├── vitest.config.mjs
│   └── tsconfig*.json
├── diagrams/                    # Class, sequence and use-case diagrams
├── forms/                       # Capstone documentation
├── endpoints.md
├── ProjectStructure.md
├── Makefile
└── README.md
```

For the most important frontend entry points, see [`App.tsx`](frontend/src/App.tsx), [`KBWorkspace.tsx`](frontend/src/components/KBWorkspace.tsx), [`ResolutionView.tsx`](frontend/src/components/ResolutionView.tsx) and [`FullResolutionView.tsx`](frontend/src/components/FullResolutionView.tsx). The backend reasoning entry point is [`conversion.py`](Backend/app/api/routes/conversion.py).


## Quick Start — Docker

ResViz supports containerised execution using Docker Compose. The frontend, backend and Redis database run as independent services, eliminating the need to manually install Python, Node.js or Redis.

### Prerequisites

- Docker Engine or Docker Desktop
- Docker Compose v2
- Git

### Installation

```bash
git clone --branch ScrumMaster https://github.com/traceyomphile/ResViz.git
cd ResViz

cp Backend/.env.example Backend/.env
```

Generate a secure session secret:

```bash
python -c "import secrets; print(secrets.token_hex(64))"
```

Set `SESSION_SECRET` in `Backend/.env` to the generated value. Alternatively, use another cryptographically secure random generator if Python is not installed.

Build and start the application:

```bash
docker compose up --build -d
```

Open **http://localhost:8080** in your browser.

### Container Architecture

| Service | Technology | Responsibility |
|---|---|---|
| Frontend | React, TypeScript, Nginx | User interface and API reverse proxy |
| Backend | Python, FastAPI | Session management, CNF conversion and resolution |
| Database | Redis | Temporary session and project storage |

Only the frontend is exposed to the host. Communication between services occurs through Docker's internal network.

### Docker Commands

| Command | Description |
|---|---|
| `docker compose up --build -d` | Build and start all services |
| `docker compose ps` | Inspect container status |
| `docker compose logs -f` | Monitor application logs |
| `docker compose down` | Stop the application |
| `docker compose restart` | Restart the containers |

### Verify Installation

```bash
curl -fsS http://localhost:8080/api/health
docker compose exec redis redis-cli ping
```

Redis data is stored in a named Docker volume. Sessions and projects remain subject to their configured expiration periods. Export important projects before closing the application.

**Warning:** Running `docker compose down -v` removes the Redis volume and its stored data.

### Security

Environment files containing secrets are excluded from version control and Docker images. The default Docker configuration is intended for local use. Public deployments require HTTPS and production cookie configuration.


## Getting started

### Prerequisites

- Git and Python 3.11 or newer.
- A modern Node.js release (Node 24 LTS recommended for the Vite 8 toolchain) and npm.
- Redis 7.x recommended; a local Redis instance is sufficient.
- A modern browser. Windows users can run both services and Redis in WSL2.

### 1. Clone the repository

```bash
git clone --branch ScrumMaster https://github.com/traceyomphile/ResViz.git
cd ResViz
```

### 2. Start Redis

On Ubuntu/Debian or WSL:

```bash
sudo apt update
sudo apt install -y redis-server
sudo service redis-server start
redis-cli ping
```

On macOS with Homebrew:

```bash
brew install redis
brew services start redis
redis-cli ping
```

The expected result is `PONG`. For a local development instance without disk persistence, `redis-server --save "" --appendonly no --port 6379` is another option. Do not use an unauthenticated Redis instance exposed to the internet.

### 3. Set up the backend

From the repository root:

```bash
cd Backend
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

On Windows PowerShell (outside WSL), the virtual environment commands are `python -m venv .venv` and `.\.venv\Scripts\Activate.ps1`. Redis must be reachable from the environment hosting Python.

Generate a session secret once:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Copy `Backend/.env.example` to `Backend/.env` and replace the placeholder with your generated secret:

```dotenv
SESSION_SECRET=replace_with_your_generated_secret
REDIS_URL=redis://127.0.0.1:6379/0
FRONTEND_URLS=[]
```

`FRONTEND_URLS` must be a JSON array (a required Pydantic settings field), not a comma-separated string. The empty list is appropriate with the default same-origin Vite proxy. For intentional cross-origin development, supply the exact allowed frontend origins. Keep `.env` out of version control. Changing the session secret invalidates previously derived session IDs.

| Setting | Default / requirement |
| --- | --- |
| `SESSION_SECRET` | Required; private random secret |
| `REDIS_URL` | Required; Redis connection URL |
| `FRONTEND_URLS` | Required; JSON array of allowed origins |
| `SESSION_DURATION` | 20 minutes by default |
| `MAX_ACTIVE_SESSIONS_PER_BROWSER` | 10 by default |
| `SESSION_COOKIE_NAME` | `resviz_session` by default |

Start FastAPI from `Backend/`:

```bash
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

API documentation: [http://localhost:8000/docs](http://localhost:8000/docs). Health endpoint: [http://localhost:8000/api/health](http://localhost:8000/api/health). The health route indicates that the API responds; it does not independently verify Redis connectivity.

### 4. Set up the frontend

Open a second terminal from the repository root:

```bash
cd frontend
npm ci
npm run dev
```

Open [http://localhost:5173](http://localhost:5173), or the network address printed by Vite if using WSL or a LAN address. The browser sends relative `/api` requests; Vite forwards them to FastAPI. This keeps the HTTP-only cookie and `X-Tab-ID` session flow on the same browser-facing origin without hardcoding the WSL IP in source code.

The default proxy target is `http://127.0.0.1:8000`. Both services should run in the same network environment. If they run in different environments, set `BACKEND_URL` to a reachable backend address in `frontend/.env` (and bind FastAPI to a reachable interface with appropriate firewall restrictions).

```dotenv
BACKEND_URL=http://127.0.0.1:8000
VITE_API_URL=
```

Keep `VITE_API_URL` empty for same-origin requests. An explicitly configured nonempty `VITE_API_URL` bypasses the proxy and requires correctly configured CORS and browser cookie policies. Do not put private secrets in `VITE_` variables; those are exposed to the browser.

### Makefile shortcuts

On Linux, macOS or WSL with GNU Make installed, configure `Backend/.env` first, then run from the repository root:

```bash
make install-dev
make dev
```

| Command | Purpose |
| --- | --- |
| `make install` | Install backend and locked frontend dependencies |
| `make install-dev` | Also install backend testing dependencies |
| `make redis-start` | Start local Redis if needed |
| `make backend` | Start FastAPI on loopback port 8000 |
| `make frontend` | Start Vite on port 5173 |
| `make dev` | Start Redis and both development servers |
| `make test` | Run backend and frontend tests |
| `make test-backend` | Run backend unit tests |
| `make test-frontend` | Run frontend tests |
| `make lint-frontend` | Run ESLint |
| `make build-frontend` | Type-check and build the frontend |
| `make clean` | Remove generated environments and builds, not project data |

The Makefile uses the case-sensitive `Backend/` path and the actual `Backend/run_tests.py` runner. On native Windows, the manual commands are recommended instead of the Unix service-management targets.

### Optional HTTPS and deployment

Local HTTP is sufficient for ResViz. If you require HTTPS for a WSL development address, use a locally trusted certificate (for example, [mkcert](https://github.com/FiloSottile/mkcert)) and configure Vite's `server.https` with the certificate and key. The certificate must cover the actual browser-facing hostname or IP. Keep the private key out of version control. The API proxy can still target internal HTTP.

For a deployed build, serve `frontend/dist/` through a production web server and reverse-proxy `/api` to FastAPI. Set `ENVIRONMENT=production` on the backend process (not just in the Pydantic `.env` file), which enables the cookie's `Secure` flag. Use HTTPS and a same-origin deployment. Vite's development and preview servers are not production web servers.

## API reference

All routes below use the `/api` prefix. `{id}` represents a project ID and `{kb_id}` a saved knowledge-base ID. Protected routes require the browser cookie and `X-Tab-ID`; create or restore the session before accessing them.

| Method | Path | Operation |
| --- | --- | --- |
| GET | `/api/health` | API health response |
| GET | `/api/session` | Restore or create a session |
| DELETE | `/api/session` | Delete the current tab's session |
| GET, POST | `/api/projects` | List or create projects |
| GET, PUT, DELETE | `/api/projects/{id}` | Read, rename or delete a project |
| POST | `/api/projects/import` | Import a JSON project (`overwrite=true` allows replacement) |
| GET | `/api/projects/{id}/export` | Download project JSON |
| POST | `/api/projects/{id}/complete` | Mark a project complete following a proved contradiction |
| POST | `/api/projects/{id}/knowledge-base/text` | Store typed formulas |
| POST | `/api/projects/{id}/knowledge-base/upload` | Upload a knowledge base |
| GET, PUT, DELETE | `/api/projects/{id}/knowledge-base` | Read, replace or clear working knowledge base |
| GET, POST | `/api/projects/{id}/knowledge-bases` | List or save named knowledge bases |
| PUT, DELETE | `/api/projects/{id}/knowledge-bases/{kb_id}` | Edit or remove saved knowledge base |
| PUT | `/api/projects/{id}/knowledge-bases/{kb_id}/activate` | Activate saved knowledge base |
| POST | `/api/knowledge-base/validate` | Validate formula syntax |
| GET, PUT | `/api/projects/{id}/query` | Retrieve or update the goal |
| POST | `/api/projects/{id}/cnf-conversion` | Convert premises and negated goal into clauses |
| POST | `/api/projects/{id}/resolution` | Execute both resolution engines and return proof data |

The conversion and resolution endpoints return step information in their response bodies. Individual-step GET endpoints are not implemented; use the returned step arrays. See [endpoints.md](endpoints.md) for endpoint details and FastAPI's `/docs` or `/openapi.json` for the authoritative live API contract.

### Example: validate formulas from a terminal

```bash
# First obtain a session cookie using a unique tab ID.
curl -c resviz-cookies.txt \
  -H 'X-Tab-ID: demo-tab-1' \
  http://localhost:8000/api/session

# Reuse both the cookie and tab ID for a protected request.
curl -b resviz-cookies.txt \
  -H 'X-Tab-ID: demo-tab-1' \
  -H 'Content-Type: application/json' \
  -d '{"formulas":["P","(P -> Q)","(Q -> R)"]}' \
  http://localhost:8000/api/knowledge-base/validate

rm -f resviz-cookies.txt
```

The cookie file contains session credentials; do not commit it. Use the actual API address if not running locally.

## Testing and build

### Backend tests

From `Backend/`, activate its virtual environment and install the test requirements (which include the runtime requirements):

```bash
python -m pip install -r tests/requirements-test.txt
python run_tests.py
```

From the repository root, the equivalent is `make test-backend`. To run a narrower selection, use `python run_tests.py --pattern test_session_manager.py` from `Backend/`.

The runner loads `Backend/.env.test` before test discovery, uses real Pydantic settings rather than a replacement configuration module, and overrides the normal application environment with test fixture values. These fixtures are not production secrets. The service tests mock Redis network operations; the Lua script and Redis transactions still need real Redis integration testing for deployment assurance.

The suites cover parsing, CNF transformations, resolution, project and knowledge-base operations, import/export, browser/tab session isolation, session expiry, and active-session limits. The knowledge-base route tests use the actual `SessionResponse` dependency contract and have a `.py` extension so discovery includes them.

### Frontend tests and build

From `frontend/`:

```bash
npm ci
npm test
npm run test:watch  # optional; interactive watch mode
```

Vitest and React Testing Library cover formula validation, knowledge-base entry and selection, proof views, and theme behaviour. Upload validation tests check the 5 MiB limit and LF/CRLF files. These tests run with jsdom, not a live browser.

Use the separate static checks and build commands:

```bash
npm run lint
npm run typecheck
npm run build
npm run preview  # optional local preview; keep FastAPI running
```

The production bundle is written to `frontend/dist/`. Preview uses the same API proxy target as development. Run `make test` from the repository root for both automated suites.

No fresh full-suite pass count or production build result is claimed here. Run the checks in your own environment with the installed dependencies before merging or publishing.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| Backend fails during settings validation | Ensure `Backend/.env` has all three required settings; `FRONTEND_URLS` is valid JSON. |
| Redis connection refused | Run `redis-cli ping`; check the configured Redis host and port. |
| CORS or failed session restoration | Keep `VITE_API_URL` empty and verify `BACKEND_URL`; for intentional cross-origin mode, set exact frontend origins and compatible cookie settings. |
| Missing browser session cookie / expired session | Use the same-origin proxy, allow cookies, restore the session and check Redis expiry. Use HTTPS if the production cookie flag is enabled. |
| HTTP 429 during session creation | Close/delete unused sessions or allow them to expire; the browser has a default limit of 10 active sessions. |
| HTTP 422 for a formula | Check operator syntax, matching parentheses, proposition names and the annotation format. |
| HTTP 409 before resolution | Convert the project to CNF after the last knowledge-base or goal edit. |
| No contradiction shown | Inspect the returned status; `limit_reached` is inconclusive rather than a disproof. |
| `make` cannot locate backend files | Run from the repository root; ensure the checkout uses `Backend/` and install dependencies. |
| WSL IP changes | Open the new Vite network address. No backend origin changes are needed for same-origin proxy mode. |

## Limitations and future work

ResViz is a propositional logic teaching and exploration tool, not a general first-order theorem prover. It does not support quantifiers, unification or predicates. CNF distribution and resolution closure can grow rapidly, so explicit limits are necessary. The shortest-proof guarantee is conditional on completed exploration and verification.

The application uses expiring Redis workspaces rather than permanent accounts or durable project storage. The session cookie is HTTP-only and uses `SameSite=Lax`. Its `Secure` flag is enabled when `ENVIRONMENT=production` is set on the backend process. Public deployment still requires trusted HTTPS, explicit origin restrictions, isolated Redis, resource limits for CPU-intensive requests and deployment-specific security review. Do not publish development secrets.

Potential extensions include durable optional project storage, more extensive browser-level integration tests, stronger limits on input and computational complexity, real Redis and browser-level integration coverage, and improved visual exploration of alternative proofs. These are potential improvements, not claims of current functionality.

## Additional documentation

- [Project structure notes](ProjectStructure.md)
- [API notes](endpoints.md) — endpoint reference; Swagger UI reflects live route declarations.
- [Backend test notes](Backend/tests/README.md) — test setup and coverage.
- [Analysis class diagram](diagrams/AnalysisClassDiagram.pdf)
- [Sequence diagram](diagrams/SequenceDiagram.pdf)
- [Use-case diagram](diagrams/UseCaseDiagram.pdf)
- [Repository contributors](https://github.com/traceyomphile/ResViz/graphs/contributors)

ResViz is a team capstone project. See the repository's contribution history for attribution. No standalone licence file is present in the reviewed branch; check with the project team before redistribution or reuse beyond the repository's applicable permissions.
