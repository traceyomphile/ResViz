# ResViz API reference

Base address in local development: `http://127.0.0.1:8000`. Browser requests normally use the same-origin Vite `/api` proxy. The session creation route sets an HTTP-only `resviz_session` cookie; protected routes also require `X-Tab-ID`. No `X-Session-ID` header is needed.

## Implemented routes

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

The conversion and resolution endpoints return step information in their response bodies. Individual-step GET endpoints are not implemented; use the returned step arrays. See FastAPI's `/docs` or `/openapi.json` for the authoritative live API contract.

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

## Request payloads

| Operation | Payload |
| --- | --- |
| Create project | `{ "project_id": "example", "name": "My proof" }` |
| Rename project | `{ "name": "New name" }` |
| Import project / upload KB | Multipart field `file` |
| Store or validate formulas | `{ "formulas": ["P", "(P -> Q)"] }` |
| Save or edit named KB | `{ "name": "Rules", "formulas": ["P"], "annotations": ["Fact"], "goal": "Q" }` (goal may be null) |
| Set query | `{ "query": "Q" }` |
| Convert, resolve, activate, complete | No JSON body required |

## Error handling

- `400`: missing tab ID or malformed input (e.g. invalid JSON).
- `401`: missing browser cookie on a protected route.
- `404`: session expired/not found, or resource not found.
- `409`: duplicate project import without overwrite, resolution before CNF, or incompatible project state.
- `413`: knowledge-base upload exceeds 5 MiB.
- `415`: unsupported upload type.
- `422`: invalid formula, project schema or required input.
- `429`: per-browser active-session limit reached.

Resolution returns `entailed`, `not_entailed`, or `limit_reached`. Inspect `graph.complete` and `graph.shortest_is_optimal` before claiming exhaustive search or shortest-proof verification.
