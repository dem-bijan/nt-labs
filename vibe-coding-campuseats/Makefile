# CampusEats developer commands. Run them from the repo root.
# Windows: use Git Bash or WSL, or run the commands inside each target by hand.

PYTHON ?= python3
SERVICES := $(wildcard services/*)

.PHONY: install test lint format up down logs

install:  ## Install everything needed to run tests and lint
	$(PYTHON) -m pip install -r requirements-dev.txt

test:  ## Run every service's tests (each service in its own process)
	@set -e; for s in $(SERVICES); do \
		if [ -d $$s/tests ]; then \
			echo "== $$s"; (cd $$s && $(PYTHON) -m pytest -q); \
		fi; \
	done

lint:  ## Check style and common bugs
	$(PYTHON) -m ruff check services templates

format:  ## Fix formatting and import order
	$(PYTHON) -m ruff check --fix services templates
	$(PYTHON) -m ruff format services templates

up:  ## Build and start everything in Docker
	docker compose up --build -d
	@echo "Gateway: http://localhost:8000/api/users/health"

down:  ## Stop everything
	docker compose down

logs:  ## Follow the logs of every container
	docker compose logs -f
