PYTHON ?= python
COMPOSE ?= docker compose
OLLAMA_MODEL ?= llama3.2:3b
OLLAMA_ALT_MODEL ?= llama3.1:8b
API_CONTAINER ?= citadel-y-api
OLLAMA_CONTAINER ?= citadel-y-ollama
LANGFUSE_CONTAINER ?= citadel-y-langfuse

.PHONY: install run ingest test redteam logs docker-build docker-up docker-down docker-logs docker-pull-model docker-ingest docker-test docker-redteam docker-shell docker-restart-api docker-langfuse-logs clean

install:
	$(PYTHON) -m pip install --upgrade pip
	$(PYTHON) -m pip install -r requirements.txt

run:
	uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

ingest:
	$(PYTHON) -m app.rag.ingest

test:
	pytest -v

redteam:
	$(PYTHON) -m red_team.run_attacks

logs:
	$(PYTHON) -c "from pathlib import Path; p=Path('logs/audit.jsonl'); print(p.read_text(encoding='utf-8') if p.exists() else '')"

docker-build:
	$(COMPOSE) build

docker-up:
	$(COMPOSE) up -d --build

docker-down:
	$(COMPOSE) down

docker-logs:
	$(COMPOSE) logs -f api

docker-pull-model:
	docker exec -it $(OLLAMA_CONTAINER) ollama pull $(OLLAMA_MODEL)

docker-ingest:
	docker exec -it $(API_CONTAINER) python -m app.rag.ingest

docker-test:
	docker exec -it $(API_CONTAINER) pytest -v

docker-redteam:
	docker exec -it $(API_CONTAINER) python -m red_team.run_attacks

docker-shell:
	docker exec -it $(API_CONTAINER) /bin/bash

docker-restart-api:
	$(COMPOSE) restart api

docker-langfuse-logs:
	$(COMPOSE) logs -f langfuse

clean:
	$(PYTHON) -c "from pathlib import Path; [p.unlink() for p in Path('logs').glob('*.jsonl') if p.is_file()]"

