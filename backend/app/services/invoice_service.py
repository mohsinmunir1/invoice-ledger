from ..exceptions import InvoiceNotFoundError
from ..models.invoice import Invoice
from ..repositories.invoice_repository import InvoiceRepository
from ..schemas.invoice import InvoiceFilters


class InvoiceService:
    def __init__(self, repository: InvoiceRepository) -> None:
        self._repository = repository

    def list_invoices(self, filters: InvoiceFilters) -> list[Invoice]:
        rows = self._repository.list_invoices(
            status=filters.status.value if filters.status else None,
        )
        return [Invoice.model_validate(row) for row in rows]

    def get_invoice(self, invoice_id: str) -> Invoice:
        row = self._repository.get_by_id(invoice_id)
        if row is None:
            raise InvoiceNotFoundError(invoice_id)
        return Invoice.model_validate(row)
