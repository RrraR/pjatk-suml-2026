.PHONY: run test lint train docker-build docker-run

run:
	streamlit run app/main.py

test:
	PYTHONPATH=src pytest -v

lint:
	ruff check app src tests

train:
	PYTHONPATH=src python -m triage.train

docker-build:
	docker build -t ticket-triage:local .

docker-run:
	docker run --rm -p 8501:8501 ticket-triage:local
