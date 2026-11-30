# sk-ai-mcp-server: the skeleton contract (masterplan §4.1) for an MCP server. `make help` lists the targets.
.DEFAULT_GOAL := help
IMAGE ?= sk-ai-mcp-server:local
.PHONY: help setup fmt lint typecheck test config-check audit docs run-stdio run-http inspector docker-build ci

help: ## List targets
	@grep -E '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  %-14s %s\n", $$1, $$2}'

UV ?= uv
APP_ENV ?= local
export APP_ENV

setup: ## Install dependencies (creates uv.lock: commit it) and the git hooks
	$(UV) sync
	-$(UV) run pre-commit install --hook-type pre-commit --hook-type commit-msg

fmt: ## Format and auto-fix
	$(UV) run ruff format .
	$(UV) run ruff check --fix .

lint: ## ruff, import-linter (layers), deptry (dependencies)
	$(UV) run ruff check .
	$(UV) run ruff format --check .
	$(UV) run lint-imports
	$(UV) run deptry src

typecheck: ## mypy --strict and basedpyright
	$(UV) run mypy
	$(UV) run basedpyright

test: ## Unit + architecture tests with branch coverage (fails under 85 %)
	$(UV) run pytest -m "not integration" --cov --cov-report=term --cov-report=xml

config-check: ## Validate config/{local,ci,stg,prod} (parity, secrets, invariants) and load each one
	$(UV) run python scripts/config_check.py
	@for env in local ci stg prod; do APP_ENV=$$env $(UV) run python -c "from sk_ai_mcp_server.config.settings import get_settings; s = get_settings(); print('settings ok:', s.app_env)" || exit 1; done

audit: ## Known vulnerabilities in dependencies (needs network)
	$(UV) run pip-audit --progress-spinner off --skip-editable

docs: ## Build the docs (mkdocs-material + mkdocstrings)
	$(UV) run mkdocs build --strict


run-stdio: ## Run over stdio (what Claude Desktop / Claude Code start)
	$(UV) run python -m sk_ai_mcp_server

run-http: ## Run Streamable HTTP on 127.0.0.1:12300/mcp without auth (local only)
	TRANSPORT=streamable-http HOST=127.0.0.1 PORT=12300 AUTH_ENABLED=false $(UV) run python -m sk_ai_mcp_server

inspector: ## The MCP Inspector against the stdio server (needs node)
	npx --yes @modelcontextprotocol/inspector $(UV) run python -m sk_ai_mcp_server

docker-build: ## Build the HTTP image
	docker build -t $(IMAGE) .

ci: setup lint typecheck test config-check docker-build ## What the PR pipeline runs
