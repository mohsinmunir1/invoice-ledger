with invoices as (
    select * from {{ ref('stg_invoices') }}
),

totals as (
    select * from {{ ref('int_invoice_totals') }}
),

status as (
    select * from {{ ref('int_invoice_status') }}
),

aging as (
    select * from {{ ref('int_invoice_aging') }}
)

select
    invoices.invoice_id,
    invoices.invoice_number,
    invoices.customer_name,
    invoices.customer_email,
    invoices.issued_date,
    invoices.due_date,
    invoices.paid_date,
    invoices.currency,
    invoices.notes,
    totals.total_line_items,
    totals.subtotal,
    totals.total_tax,
    totals.total_amount,
    status.payment_status,
    status.days_since_issued,
    aging.aging_bucket
from invoices
inner join totals on invoices.invoice_id = totals.invoice_id
inner join status on invoices.invoice_id = status.invoice_id
inner join aging on invoices.invoice_id = aging.invoice_id
