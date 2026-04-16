with invoices as (
    select * from {{ ref('stg_invoices') }}
)

select
    invoice_id,
    case
        when paid_date is not null and paid_date <= due_date then 'paid'
        when paid_date is not null and paid_date > due_date then 'paid_late'
        when paid_date is null and due_date >= current_date then 'pending'
        when paid_date is null and due_date < current_date then 'overdue'
    end as payment_status,
    current_date - issued_date as days_since_issued
from invoices
