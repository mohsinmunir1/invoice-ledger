# Invoice Ledger

A self-contained vertical slice: raw mock data → dbt transformations → FastAPI endpoint → React/TypeScript UI. Demonstrates clean boundaries, idempotency, and zero hidden side effects.

## Architecture

```
raw_invoices.csv ──┐
                   ├──▶ dbt seed ──▶ staging ──▶ intermediate ──▶ marts
raw_line_items.csv ┘     (load)      (clean)     (transform)      (join+enrich)
                                                                       │
                                                                  warehouse.duckdb
                                                                       │
                                                              FastAPI (read-only)
                                                                       │
                                                              React/TypeScript UI
```

**DuckDB file** is the single interface between dbt and the API. The API opens it with `read_only=True` — it physically cannot mutate the warehouse.

## Prerequisites

| Tool | Version | Check |
|---|---|---|
| Python | 3.12+ | `python3 --version` |
| Node.js | 20+ | `node --version` |
| npm | 10+ | `npm --version` |
| git | any | `git --version` |

No Docker required. Everything runs locally.

## Quick Start

```bash
git clone <repo-url> && cd invoice-ledger

bash setup.sh        # creates venv, installs deps, runs dbt pipeline, installs frontend
```

Then start the services in two terminals:

```bash
make api             # FastAPI on http://localhost:8001
make ui              # React dev server on http://localhost:5173
```

Open http://localhost:5173 to see the UI.

### Manual Setup (step by step)

```bash
# 1. Python environment
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 2. Generate seed data
cd data
python generate_seeds.py         # outputs seeds/raw_invoices.csv + seeds/raw_line_items.csv

# 3. Run dbt pipeline
dbt seed --profiles-dir . --full-refresh
dbt run --profiles-dir .
dbt test --profiles-dir .
cd ..

# 4. Frontend
cd frontend
npm install
npm run dev                      # starts on http://localhost:5173

# 5. API (separate terminal)
source .venv/bin/activate
make api                         # starts on http://localhost:8001
```

## Project Structure

```
invoice-ledger/
├── README.md
├── Makefile                      # setup, seeds, dbt-build, api, ui, test, clean
├── setup.sh                      # one-command setup from scratch
├── requirements.txt              # dbt-duckdb, fastapi, uvicorn, duckdb, pydantic, pytest
│
├── data/                         # dbt project
│   ├── dbt_project.yml
│   ├── profiles.yml              # local DuckDB profile (--profiles-dir .)
│   ├── generate_seeds.py         # deterministic mock data generator
│   ├── seeds/
│   │   ├── raw_invoices.csv      # 25 invoices
│   │   └── raw_line_items.csv    # 83 line items (2-5 per invoice)
│   ├── models/
│   │   ├── staging/              # stg_invoices, stg_line_items (views)
│   │   ├── intermediate/         # int_invoice_totals, _status, _aging (ephemeral)
│   │   └── marts/                # fct_invoices (table)
│   └── tests/
│       └── assert_no_negative_amounts.sql
│
├── backend/                      # FastAPI (clean architecture)
│   ├── app/
│   │   ├── main.py               # app factory, lifespan, CORS, health check
│   │   ├── config.py             # pydantic-settings (env var overrides)
│   │   ├── database.py           # read-only DuckDB connection
│   │   ├── dependencies.py       # composition root (DI wiring)
│   │   ├── exceptions.py         # domain exceptions → HTTP status mapping
│   │   ├── models/               # domain: Invoice, PaymentStatus, AgingBucket
│   │   ├── schemas/              # API contracts: InvoiceListResponse, InvoiceFilters
│   │   ├── repositories/         # SQL against fct_invoices (returns dicts)
│   │   ├── services/             # business logic, model validation
│   │   └── routers/v1/           # thin HTTP layer (3-5 lines per endpoint)
│   └── tests/                    # 15 tests across 3 levels
│
└── frontend/                     # React + TypeScript (Vite)
    └── src/
        ├── types/invoice.ts      # mirrors backend Pydantic schemas
        ├── api/invoices.ts       # typed fetch wrapper
        ├── hooks/useInvoices.ts  # custom hook (useState + useEffect)
        ├── components/           # InvoiceLedger, InvoiceTable, StatusBadge
        └── styles/index.css      # dashboard-style CSS (no framework)
```

## Seed Data

`generate_seeds.py` produces deterministic mock data:

- **25 invoices** across 10 fictional customers
- **83 line items** (2-5 per invoice): development, consulting, design services
- `random.seed(42)` + UUID5 = identical output on every run
- ~60% of invoices have a `paid_date`, rest are pending/overdue
- Dates span Jan–Nov 2024, terms of 15/30/45/60 days

## Data Pipeline (dbt)

| Layer | Models | Materialization | Purpose |
|---|---|---|---|
| **Seeds** | `raw_invoices`, `raw_line_items` | table (dbt seed) | Load CSVs into DuckDB |
| **Staging** | `stg_invoices`, `stg_line_items` | view | Clean, cast types, normalize strings, compute `line_amount` and `tax_amount` |
| **Intermediate** | `int_invoice_totals` | ephemeral | Aggregate line items → subtotal, tax, total per invoice |
| | `int_invoice_status` | ephemeral | Derive payment status from dates (paid / paid_late / pending / overdue) |
| | `int_invoice_aging` | ephemeral | Aging buckets for unpaid invoices (current, 1-30, 31-60, 61-90, 90+ days) |
| **Marts** | `fct_invoices` | table | Denormalized fact table joining all above — the only table the API reads |

### dbt Tests (11 total)
- `unique` + `not_null` on all primary keys (`invoice_id`, `line_item_id`)
- `relationships` from `stg_line_items.invoice_id` → `stg_invoices.invoice_id`
- `accepted_values` on `payment_status` (`paid`, `paid_late`, `pending`, `overdue`)
- `accepted_values` on `aging_bucket` (`N/A`, `current`, `1-30 days`, `31-60 days`, `61-90 days`, `90+ days`)
- Custom singular test: no negative `subtotal`, `total_tax`, or `total_amount` in `fct_invoices`

## API Endpoints

| Method | Path | Description | Response |
|---|---|---|---|
| `GET` | `/health` | Health check | `{"status": "ok"}` |
| `GET` | `/api/v1/invoices/` | List invoices | `{"data": [...], "count": 25}` |
| `GET` | `/api/v1/invoices/?status=overdue` | Filter by status | `{"data": [...], "count": N}` |
| `GET` | `/api/v1/invoices/{invoice_id}` | Single invoice | `{...invoice fields}` |

**Status filter values:** `paid`, `paid_late`, `pending`, `overdue`

**Error responses:**
- `404` — invoice ID not found
- `422` — invalid query parameter (e.g. bad status value)
- `503` — database file unavailable

Swagger docs available at http://localhost:8001/docs when the API is running.

### Backend Architecture (5-layer clean architecture)

```
routers  →  services  →  repositories  →  database
   ↓            ↓              ↓
schemas      models          models
             exceptions
```

Dependencies point inward. Routers never import duckdb. Services never import fastapi.

## Frontend

Built with React 18 + TypeScript + Vite. No CSS framework — hand-written dashboard styling.

**Features:**
- Dark gradient header with status filter dropdown
- Summary stat cards (total invoices, total amount, overdue count, collected count)
- Sortable invoice table with customer avatars, status badges with indicator dots
- Loading spinner, empty state, error banner
- Responsive layout (desktop → tablet → mobile)
- Vite dev proxy: `/api` → `http://localhost:8001` (no CORS issues)

## Configuration

All settings are overridable via environment variables with the `INVOICE_LEDGER_` prefix:

| Variable | Default | Description |
|---|---|---|
| `INVOICE_LEDGER_DB_PATH` | `data/warehouse.duckdb` | Path to DuckDB warehouse file |
| `INVOICE_LEDGER_CORS_ORIGINS` | `["http://localhost:5173"]` | Allowed CORS origins |
| `INVOICE_LEDGER_API_V1_PREFIX` | `/api/v1` | API route prefix |

## Testing

```bash
make test            # backend pytest suite (15 tests)
make dbt-build       # includes dbt test (11 tests)
```

### Backend Test Strategy

| Test File | What It Tests | Fixture |
|---|---|---|
| `test_invoice_repository.py` | SQL correctness (filter, missing ID) | In-memory DuckDB with 3 known rows |
| `test_invoice_service.py` | Business logic (None → exception, model validation) | Service with real repository |
| `test_invoices_api.py` | HTTP contract (status codes, JSON shape) | `TestClient` with `dependency_overrides` |

All backend tests use an in-memory DuckDB — no dependency on the warehouse file.

## Idempotency Guarantees

| Layer | Mechanism | Detail |
|---|---|---|
| Mock data | `random.seed(42)` + UUID5 | Same CSVs every run |
| dbt seed | `--full-refresh` | Truncate + reload |
| dbt run | `materialized: table` | Drop + recreate marts |
| FastAPI | `read_only=True` + GET only | Cannot mutate warehouse |
| Frontend | Pure fetch, no mutations | No side effects |

## How Hidden Side Effects Are Avoided

Every layer is designed to make side effects impossible, not just unlikely:

| Layer | Constraint | What It Prevents |
|---|---|---|
| **dbt** | `--full-refresh` on seed; `materialized: table` drops and recreates | No stale or partially-updated state between runs |
| **DuckDB file** | Single `.duckdb` file is the only interface between dbt and the API | No shared mutable state, no network calls, no implicit coupling |
| **FastAPI** | `duckdb.connect(read_only=True)` | The API physically cannot write to the warehouse — enforced at the database driver level, not by convention |
| **CORS** | `allow_methods=["GET"]` only | No POST/PUT/DELETE even if an endpoint were accidentally added |
| **Frontend** | Pure `fetch()` calls, no local state mutations, no optimistic updates | UI is a read-only projection of API data |
| **Seed generator** | `random.seed(42)` + `uuid.uuid5()` | Deterministic output — no randomness leaking between runs |
| **Tests** | In-memory DuckDB (`:memory:`), `dependency_overrides` | Tests never touch the real warehouse file, no shared test state |

The result: you can run `make clean && bash setup.sh` any number of times and get byte-identical outputs. No run leaves behind state that affects the next run.

## Architecture Decisions

### Why These Boundaries

The spec asks for three layers — dbt, FastAPI, React — and the key design question is where each layer's responsibility ends:

- **dbt owns all data transformation.** The API never computes totals, derives statuses, or applies business rules. If the payment status logic changes, only the dbt model changes. The API doesn't even know the rules exist.
- **FastAPI owns the contract.** Pydantic models strictly validate every row leaving the database and define the exact JSON shape the frontend receives. The API adds no business logic — it validates, serializes, and serves.
- **React owns presentation.** It receives a typed contract and renders it. No data transformation, no derived calculations for display (currency formatting is presentation, not business logic).

This means each layer can be tested, replaced, or scaled independently. The dbt project could feed a different API. The API could serve a different frontend. The frontend could point at a different backend. No layer makes assumptions about the internals of another.



**Why DuckDB** — Zero-config, file-based. Single `.duckdb` file is the contract between dbt and API. No database server to install or manage.

**Why ephemeral intermediates** — Compile into CTEs inside `fct_invoices`. No unnecessary physical tables in the warehouse, but each model is independently testable by dbt.

**Why repository pattern** — Clean boundary between SQL and business logic. Repositories return raw dicts; `model_validate()` happens in the service layer at the domain boundary.

**Why no ORM** — Read-only access to a single denormalized table. Pydantic handles validation and serialization. An ORM would add complexity with zero benefit.

**Why domain exceptions** — `InvoiceNotFoundError` raised in the service layer, translated to HTTP 404 by centralized exception handlers. No `HTTPException` in services — keeps them framework-agnostic.

**Why composition root** — `dependencies.py` wires the full DI graph. Tests override via `dependency_overrides` — no monkeypatching, no mocks.

**Why Vite dev proxy** — Frontend proxies `/api` to the backend. Single origin in dev, no CORS configuration needed during development.

**Why single venv** — Pragmatic for a walking skeleton. One `pip install` covers dbt + FastAPI. Production would separate these.

## Makefile Targets

| Target | Description |
|---|---|
| `make setup` | Run full setup from scratch via `setup.sh` |
| `make seeds` | Regenerate seed CSVs from `generate_seeds.py` |
| `make dbt-build` | Seed + run + test the full dbt pipeline |
| `make api` | Start FastAPI dev server on port 8001 |
| `make ui` | Start Vite dev server on port 5173 |
| `make test` | Run backend pytest suite (15 tests) |
| `make clean` | Remove venv, dbt artifacts, DuckDB file, node_modules |

## What This Is NOT

- Not a production system — no auth, no write endpoints, no migrations
- Not a microservice — single process, single database file
- Not a full accounting system — read-only view of pre-generated data

It is a walking skeleton that demonstrates: dbt modeling depth, clean API architecture, type-safe frontend integration, and end-to-end idempotency.
