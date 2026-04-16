import duckdb


class InvoiceRepository:
    def __init__(self, conn: duckdb.DuckDBPyConnection) -> None:
        self._conn = conn

    def list_invoices(self, status: str | None = None) -> list[dict]:
        if status:
            rows = self._conn.execute(
                "SELECT * FROM fct_invoices WHERE payment_status = $1 ORDER BY issued_date DESC",
                [status],
            ).fetchall()
        else:
            rows = self._conn.execute(
                "SELECT * FROM fct_invoices ORDER BY issued_date DESC"
            ).fetchall()

        columns = [desc[0] for desc in self._conn.description]
        return [dict(zip(columns, row)) for row in rows]

    def get_by_id(self, invoice_id: str) -> dict | None:
        rows = self._conn.execute(
            "SELECT * FROM fct_invoices WHERE invoice_id = $1",
            [invoice_id],
        ).fetchall()

        if not rows:
            return None

        columns = [desc[0] for desc in self._conn.description]
        return dict(zip(columns, rows[0]))
