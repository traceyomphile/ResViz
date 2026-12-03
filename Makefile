# Local development commands for Linux, macOS and WSL.
.DEFAULT_GOAL := help
.PHONY: help install install-dev install-backend install-backend-dev install-frontend backend frontend dev redis-start redis-stop redis-status test test-backend test-frontend lint-frontend build-frontend clean

.PHONY: docker-build docker-up docker-down docker-logs docker-status docker-restart

docker-build:
	docker compose build

docker-up:
	docker compose up --build -d

docker-down:
	docker compose down

docker-logs:
	docker compose logs -f

docker-status:
	docker compose ps

docker-restart:
	docker compose restart

BACKEND_DIR := Backend
FRONTEND_DIR := frontend
VENV := $(BACKEND_DIR)/.venv
ifeq ($(OS),Windows_NT)
PYTHON ?= python
VENV_BIN := $(VENV)/Scripts
else
PYTHON ?= python3
VENV_BIN := $(VENV)/bin
endif
PY := $(VENV_BIN)/python
NPM ?= npm

help:
	@echo "make install          Install backend and frontend dependencies"
	@echo "make install-dev      Also install backend test dependencies"
	@echo "make redis-start      Start Redis (Ubuntu/WSL or Homebrew)"
	@echo "make dev              Start Redis and both development servers"
	@echo "make backend          Start FastAPI on port 8000"
	@echo "make frontend         Start Vite on port 5173"
	@echo "make test             Run backend and frontend tests"
	@echo "make test-backend     Run Python unit tests"
	@echo "make test-frontend    Run Vitest"
	@echo "make lint-frontend    Run ESLint"
	@echo "make build-frontend   Type-check and build the frontend"
	@echo "make clean            Remove generated environments and builds (not data)"

redis-start:
	@redis-cli ping >/dev/null 2>&1 || { if [ "$$(uname -s)" = Darwin ]; then brew services start redis; else sudo service redis-server start; fi; }
	@redis-cli ping
redis-stop:
	@if [ "$$(uname -s)" = Darwin ]; then brew services stop redis; else sudo service redis-server stop; fi
redis-status:
	redis-cli ping

install: install-backend install-frontend
install-dev: install-backend-dev install-frontend
install-backend:
	$(PYTHON) -m venv $(VENV)
	$(PY) -m pip install --upgrade pip
	$(PY) -m pip install -r $(BACKEND_DIR)/requirements.txt
install-backend-dev: install-backend
	$(PY) -m pip install -r $(BACKEND_DIR)/tests/requirements-test.txt
install-frontend:
	cd $(FRONTEND_DIR) && $(NPM) ci

backend:
	$(PY) -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000 --app-dir $(BACKEND_DIR)
frontend:
	cd $(FRONTEND_DIR) && $(NPM) run dev
# Configure Backend/.env before running dev.
dev: redis-start
	$(MAKE) --no-print-directory -j2 backend frontend

test: test-backend test-frontend
test-backend:
	$(PY) $(BACKEND_DIR)/run_tests.py
test-frontend:
	cd $(FRONTEND_DIR) && $(NPM) test
lint-frontend:
	cd $(FRONTEND_DIR) && $(NPM) run lint
build-frontend:
	cd $(FRONTEND_DIR) && $(NPM) run build
clean:
	rm -rf $(VENV) $(BACKEND_DIR)/.pytest_cache $(FRONTEND_DIR)/node_modules $(FRONTEND_DIR)/dist
