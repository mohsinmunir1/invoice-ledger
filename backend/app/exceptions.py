from fastapi import FastAPI
from fastapi.responses import JSONResponse


class InvoiceNotFoundError(Exception):
    def __init__(self, invoice_id: str) -> None:
        self.invoice_id = invoice_id
        super().__init__(f"Invoice {invoice_id} not found")


class DatabaseUnavailableError(Exception):
    pass


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(InvoiceNotFoundError)
    async def handle_not_found(request, exc):
        return JSONResponse(
            status_code=404,
            content={"detail": str(exc)},
        )

    @app.exception_handler(DatabaseUnavailableError)
    async def handle_db_unavailable(request, exc):
        return JSONResponse(
            status_code=503,
            content={"detail": "Data warehouse unavailable"},
        )
