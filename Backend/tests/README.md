# ResViz backend tests

From `Backend/` with the virtual environment active:

```bash
python -m pip install -r tests/requirements-test.txt
python run_tests.py
```

For a single suite: `python run_tests.py --pattern test_session_manager.py`.
From the repository root: `make test-backend`. The runner reads `Backend/.env.test` and uses the actual `app.config.settings` object, overriding development configuration with test fixtures. Redis operations in these unit tests are mocked; no live Redis server is required for the mocked suites.

| Suite | Coverage |
| --- | --- |
| `test_parser.py` | Formula syntax and parsing |
| `test_cnf_converter.py` | Logical transformations and clause extraction |
| `test_resolution_engine.py` | Guided inference and contradiction detection |
| `test_project_management.py` | Named knowledge bases, reasoning invalidation and completion |
| `test_project_import_export.py` | JSON persistence and route validation |
| `test_knowledge_base_routes.py` | File parsing, upload validation and goal updates |
| `test_session_manager.py` | Browser/tab isolation, session TTL, limit handling and mocked Redis pipelines |
| `test_session_routes.py` | Required headers, cookie behaviour and protected route lookup |

A green run is not evidence of production readiness. Real Redis integration, browser workflows and full resource-budget testing remain separate checks. No fresh test pass counts are asserted in this document.
