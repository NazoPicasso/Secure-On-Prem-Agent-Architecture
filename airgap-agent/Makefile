.PHONY: install test bench egress up down stage verify
install:
	python -m venv .venv && . .venv/bin/activate && pip install -e ".[dev]"
test:
	pytest -q
bench:
	python bench/run_bench.py --base-url http://localhost:11434/v1 --model llama3.1:8b
egress:  ## run the benchmark under packet capture; fails if any non-private traffic is seen
	bash bench/egress_check.sh python bench/run_bench.py --base-url http://localhost:11434/v1 --model llama3.1:8b
up:
	docker compose -f deploy/compose/docker-compose.yml up -d
down:
	docker compose -f deploy/compose/docker-compose.yml down
stage:   ## run in the CONNECTED staging zone only
	bash deploy/offline-bundle/stage.sh
verify:  ## run inside the isolated zone after transfer
	bash deploy/offline-bundle/verify.sh
