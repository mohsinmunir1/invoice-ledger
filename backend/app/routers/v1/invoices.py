from fastapi import APIRouter, Depends, Query

from ...dependencies import get_invoice_service
from ...models.enums import PaymentStatus
from ...models.invoice import Invoice
from ...schemas.invoice import InvoiceFilters, InvoiceListResponse
from ...services.invoice_service import InvoiceService

router = APIRouter(prefix="/invoices", tags=["invoices"])


@router.get("/", response_model=InvoiceListResponse)
def list_invoices(
    status: PaymentStatus | None = Query(None),
    service: InvoiceService = Depends(get_invoice_service),
) -> InvoiceListResponse:
    filters = InvoiceFilters(status=status)
    invoices = service.list_invoices(filters)
    return InvoiceListResponse(data=invoices, count=len(invoices))


@router.get("/{invoice_id}", response_model=Invoice)
def get_invoice(
    invoice_id: str,
    service: InvoiceService = Depends(get_invoice_service),
) -> Invoice:
    return service.get_invoice(invoice_id)
