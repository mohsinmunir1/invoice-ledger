.PHONY: setup seeds dbt-build api ui test clean

setup:
	bash setup.sh

seeds:
	cd data && ../.venv/bin/python generate_seeds.py

dbt-build:
	cd data && ../.venv/bin/dbt seed --profiles-dir . --full-refresh && \
		../.venv/bin/dbt run --profiles-dir . && \
		../.venv/bin/dbt test --profiles-dir .

api:
	.venv/bin/uvicorn backend.app.main:app --reload --port 8001

ui:
	cd frontend && npm run dev

test:
	.venv/bin/pytest backend/tests/ -v

clean:
	rm -rf .venv data/target data/logs data/warehouse.duckdb frontend/node_modules
