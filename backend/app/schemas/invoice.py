from pydantic import BaseModel

from ..models.enums import PaymentStatus
from ..models.invoice import Invoice


class InvoiceListResponse(BaseModel):
    data: list[Invoice]
    count: int


class InvoiceFilters(BaseModel):
    status: PaymentStatus | None = None
