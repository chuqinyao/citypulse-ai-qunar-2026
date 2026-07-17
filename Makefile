.PHONY: setup data test build dev-backend dev-frontend backtest train

setup:
	python3 -m venv .venv
	.venv/bin/pip install -r backend/requirements.txt
	cd frontend && npm install

data:
	.venv/bin/python scripts/generate_demo_data.py
	.venv/bin/python scripts/run_backtest.py

test:
	cd backend && ../.venv/bin/python -m pytest -q

build:
	cd frontend && npm run build

train:
	.venv/bin/python scripts/train_model.py

backtest:
	.venv/bin/python scripts/run_backtest.py

dev-backend:
	cd backend && ../.venv/bin/uvicorn app.main:app --reload --port 8000

dev-frontend:
	cd frontend && npm run dev

