# ResViz frontend

The React/TypeScript interface provides a project dashboard, named knowledge-base editor, formula validation, CNF conversion review, interactive proof tree and light/dark themes. See the [main README](../README.md) for the reasoning algorithms and full repository structure.

## Structure

```text
src/
├── api/          # Session, projects, knowledge-base API clients
├── components/   # Workspace, proof views, navigation and dialogs
├── context/      # Theme provider
├── types/        # Navigation, session and validation types
├── utils/        # KB file parsing and proof graph helpers
├── test/         # Vitest/jsdom setup
├── App.tsx       # Application workflow and state
└── main.tsx      # React entry point
```

## Run

Use Node 24 LTS or a compatible modern Node version. Start Redis and FastAPI using the [backend setup instructions](../README.md#getting-started), then from `frontend/`:

```bash
npm ci
npm run dev
```

Open the address printed by Vite. The default proxy forwards `/api` to `http://127.0.0.1:8000`. Set `BACKEND_URL` in `.env` only if the backend is elsewhere, and leave `VITE_API_URL` empty for cookie-based same-origin development. The browser sends `X-Tab-ID` and includes the HTTP-only cookie through `credentials: include`.

## Checks

```bash
npm test
npm run lint
npm run typecheck
npm run build
```

Use `npm run test:watch` for interactive test development and `npm run preview` to preview the built bundle while the backend is running. Deploy `dist/` behind a production reverse proxy; Vite preview is for local verification.

See [troubleshooting and optional HTTPS setup](../README.md#getting-started) for WSL and network development.
