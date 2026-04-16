from enum import StrEnum


class PaymentStatus(StrEnum):
    PAID = "paid"
    PAID_LATE = "paid_late"
    PENDING = "pending"
    OVERDUE = "overdue"


class AgingBucket(StrEnum):
    NA = "N/A"
    CURRENT = "current"
    DAYS_1_30 = "1-30 days"
    DAYS_31_60 = "31-60 days"
    DAYS_61_90 = "61-90 days"
    DAYS_90_PLUS = "90+ days"
