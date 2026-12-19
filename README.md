# Support Ticket Triage Assistant

A containerized Streamlit app that classifies customer support tickets by **category** and **urgency**, drafts a safe template reply, and logs predictions for live monitoring and drift detection on **Microsoft Azure**. Terraform provisions the infrastructure, and GitHub Actions tests, builds, and deploys every change pushed to `main`.

- **App:** https://ca-tickettriages30137-prod.happyfield-49edf2ee.polandcentral.azurecontainerapps.io
- **Pipeline:** https://github.com/RrraR/pjatk-suml-2026/actions/workflows/deploy.yml
- **Author:** Tatiana Budnitskaya (s30137)

## Screenshots
![Monitoring Tab](docs/img.png)
![Triage Tab](docs/img_1.png) 

## Stack

| Component | Where |
|---|---|
| Streamlit UI | `app/main.py`, `app/config.py` |
| ML, logging & monitoring | `src/triage/` (`data.py`, `train.py`, `predict.py`, `replies.py`, `logging_store.py`, `monitoring.py`) |
| Trained artifacts | `models/model.joblib`, `models/metrics.json` |
| Docker | `Dockerfile`, `.dockerignore` |
| Azure | Container Registry + Container Apps + Table Storage (`polandcentral`) |
| Terraform | `infra/` (`main.tf`, `providers.tf`, `variables.tf`, `outputs.tf`) |
| CI/CD | `.github/workflows/` (`ci.yml`, `deploy.yml`, `infra.yml`) |
| Code quality & tests | `ruff` + `pytest` (`tests/`) |

## Architecture

```mermaid
flowchart LR
    Dev[Developer] -->|git push| GH[GitHub Repo]
    GH -->|ci.yml: ruff, pytest, docker build| CI[CI Checks]
    GH -->|deploy.yml via OIDC| ACR[Azure Container Registry]
    GH -->|infra.yml via OIDC| TF[Terraform + Remote State]
    TF --> RG[rg-tickettriages30137-prod]
    ACR -->|Managed Identity AcrPull| CA[Azure Container App - Streamlit]
    User[User] --> CA
    CA -->|Managed Identity| TBL[Azure Table Storage - predictions]
    TBL --> CA
```

## Model & Monitoring

- **Data:** [`Tobi-Bueck/customer-support-tickets`](https://huggingface.co/datasets/Tobi-Bueck/customer-support-tickets) (Hugging Face, `CC-BY-NC-4.0`), filtered to English tickets (`28,261` rows: `22,608` train / `5,653` test). Exploration in `notebooks/01_eda.ipynb`.
- **Inputs & targets:** Combined `subject` + `body` text predicting `queue` (**10** support categories) and `priority` (`low`, `medium`, `high`).
- **Pipelines:** Two `TfidfVectorizer` (up to 20k 1–2 n-grams) + `LogisticRegression(class_weight="balanced")` classifiers (`src/triage/train.py`).
- **Test metrics** (details in `models/metrics.json`):
  - **Category (`queue`):** accuracy **61.19%**, macro F1 **62.92%**
  - **Urgency (`priority`):** accuracy **68.21%**, macro F1 **67.66%**
- **Guardrails & monitoring:**
  - Predictions below **30%** category confidence trigger a human-review warning and fall back to the `General Inquiry` reply template (`src/triage/replies.py`).
  - Every prediction is logged to Azure Table Storage (`predictions` table, with local JSONL fallback at `logs/predictions.jsonl`).
  - The **Monitoring** tab compares live category shares against the training baseline using **Total Variation Distance (TVD)** and flags drift when `TVD >= 0.25` (once at least 20 predictions are logged).

## Run Locally

Requires Python `3.12+` (matching `scikit-learn>=1.10.0`).

```bash
python -m venv .venv
# Activate .venv, then:
pip install -r requirements-dev.txt

# Lint & tests
ruff check app src tests
PYTHONPATH=src pytest -v

# Run app (uses local logs/predictions.jsonl when AZURE_STORAGE_ACCOUNT_URL is unset)
streamlit run app/main.py
```

Retrain the model (after downloading English tickets via `notebooks/01_eda.ipynb` into `data/raw/tickets_en.parquet`):

```bash
PYTHONPATH=src python -m triage.train
```

Docker:

```bash
docker build -t ticket-triage:local .
docker run --rm -p 127.0.0.1:8501:8501 ticket-triage:local
```

## Infrastructure

- **Region:** Deployed in `polandcentral` (region permitted by the `Azure for Students`).
- **Remote state:** Stored in Azure Blob Storage (`rg-suml-tfstate` / `stsumltfstates30137` / `tfstate`), configured in `infra/providers.tf`.
- **App resources (`infra/main.tf`):** Resource Group, Azure Container Registry (`Basic`), Log Analytics Workspace, Container App Environment, Storage Account + `predictions` Table, User-Assigned Managed Identity (`AcrPull` + `Storage Table Data Contributor`), and Container App (`0.5` vCPU, `1Gi` RAM, `0–1` replicas, HTTPS ingress on port `8501`).

## Pipeline

- **`ci.yml` (push & PR to `main`):** Installs `requirements-dev.txt`, runs `ruff check app src tests`, runs `pytest -v`, and smoke-tests `docker build`.
- **`deploy.yml` (push to `main` / manual):** Logs in to Azure via OIDC, builds and pushes `ticket-triage:<git-sha>` to ACR, and updates the Container App.
- **`infra.yml` (PR on `infra/**` / manual on `main`):** Runs `terraform fmt -check`, `init`, `validate`, `plan`, and manual `apply` via OIDC.
