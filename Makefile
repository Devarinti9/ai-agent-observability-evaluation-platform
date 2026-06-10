.PHONY: install run test docker-up docker-down seed
install:
	python -m pip install -r requirements-dev.txt
run:
	python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
test:
	python -m pytest -q
docker-up:
	docker compose up --build
docker-down:
	docker compose down -v
seed:
	python scripts/seed_demo.py
