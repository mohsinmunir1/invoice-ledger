from decimal import Decimal

import duckdb
import pytest
from fastapi.testclient import TestClient

from backend.app.config import Settings
from backend.app.dependencies import get_db, get_invoice_repository, get_invoice_service
from backend.app.main import create_app
from backend.app.repositories.invoice_repository import InvoiceRepository
from backend.app.services.invoice_service import InvoiceService

TEST_ROWS = [
    (
        "id-001", "INV-2024-0001", "Acme Corp", "billing@acme.com",
        "2024-01-15", "2024-02-14", "2024-02-10", "USD", "Net 30",
        3, 4500.00, 360.00, 4860.00, "paid", 90, "N/A",
    ),
    (
        "id-002", "INV-2024-0002", "Globex Inc", "ap@globex.com",
        "2024-03-01", "2024-03-31", None, "USD", None,
        2, 2000.00, 100.00, 2100.00, "overdue", 45, "31-60 days",
    ),
    (
        "id-003", "INV-2024-0003", "Initech", "invoices@initech.com",
        "2024-06-01", "2024-07-01", None, "USD", "Net 30",
        4, 8000.00, 640.00, 8640.00, "pending", 10, "current",
    ),
]

COLUMNS = [
    "invoice_id", "invoice_number", "customer_name", "customer_email",
    "issued_date", "due_date", "paid_date", "currency", "notes",
    "total_line_items", "subtotal", "total_tax", "total_amount",
    "payment_status", "days_since_issued", "aging_bucket",
]

CREATE_TABLE_SQL = f"""
CREATE TABLE fct_invoices (
    invoice_id VARCHAR,
    invoice_number VARCHAR,
    customer_name VARCHAR,
    customer_email VARCHAR,
    issued_date DATE,
    due_date DATE,
    paid_date DATE,
    currency VARCHAR,
    notes VARCHAR,
    total_line_items INTEGER,
    subtotal DECIMAL(12,2),
    total_tax DECIMAL(12,2),
    total_amount DECIMAL(12,2),
    payment_status VARCHAR,
    days_since_issued INTEGER,
    aging_bucket VARCHAR
)
"""


@pytest.fixture
def in_memory_db():
    conn = duckdb.connect(":memory:")
    conn.execute(CREATE_TABLE_SQL)
    for row in TEST_ROWS:
        conn.execute(
            "INSERT INTO fct_invoices VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            list(row),
        )
    yield conn
    conn.close()


@pytest.fixture
def test_repository(in_memory_db):
    return InvoiceRepository(in_memory_db)


@pytest.fixture
def test_service(test_repository):
    return InvoiceService(test_repository)


@pytest.fixture
def client(in_memory_db):
    app = create_app()

    def override_db():
        yield in_memory_db

    def override_repo():
        return InvoiceRepository(in_memory_db)

    def override_service():
        return InvoiceService(InvoiceRepository(in_memory_db))

    app.dependency_overrides[get_db] = override_db
    app.dependency_overrides[get_invoice_repository] = override_repo
    app.dependency_overrides[get_invoice_service] = override_service

    with TestClient(app, raise_server_exceptions=False) as c:
        yield c
