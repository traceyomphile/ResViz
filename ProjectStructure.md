# ResViz project structure

## Directory layout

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

See [README.md](README.md) for the architecture, reasoning algorithms, setup and testing.
