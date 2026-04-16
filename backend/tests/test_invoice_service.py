import pytest

from backend.app.exceptions import InvoiceNotFoundError
from backend.app.models.enums import PaymentStatus
from backend.app.models.invoice import Invoice
from backend.app.schemas.invoice import InvoiceFilters


class TestInvoiceService:
    def test_list_all_returns_invoice_models(self, test_service):
        invoices = test_service.list_invoices(InvoiceFilters())
        assert len(invoices) == 3
        assert all(isinstance(inv, Invoice) for inv in invoices)

    def test_list_filtered_by_status(self, test_service):
        invoices = test_service.list_invoices(InvoiceFilters(status=PaymentStatus.OVERDUE))
        assert len(invoices) == 1
        assert invoices[0].payment_status == PaymentStatus.OVERDUE

    def test_get_invoice_found(self, test_service):
        invoice = test_service.get_invoice("id-002")
        assert invoice.invoice_number == "INV-2024-0002"
        assert invoice.customer_name == "Globex Inc"

    def test_get_invoice_not_found_raises(self, test_service):
        with pytest.raises(InvoiceNotFoundError):
            test_service.get_invoice("nonexistent")
