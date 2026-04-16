from datetime import date
from decimal import Decimal

from pydantic import BaseModel, ConfigDict

from .enums import PaymentStatus, AgingBucket


class Invoice(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    invoice_id: str
    invoice_number: str
    customer_name: str
    customer_email: str
    issued_date: date
    due_date: date
    paid_date: date | None
    currency: str
    notes: str | None
    total_line_items: int
    subtotal: Decimal
    total_tax: Decimal
    total_amount: Decimal
    payment_status: PaymentStatus
    aging_bucket: AgingBucket
    days_since_issued: int
