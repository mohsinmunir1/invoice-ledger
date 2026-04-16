with invoices as (
    select * from {{ ref('stg_invoices') }}
),

status as (
    select * from {{ ref('int_invoice_status') }}
)

select
    invoices.invoice_id,
    case
        when status.payment_status in ('paid', 'paid_late') then 'N/A'
        when current_date - invoices.due_date <= 0 then 'current'
        when current_date - invoices.due_date between 1 and 30 then '1-30 days'
        when current_date - invoices.due_date between 31 and 60 then '31-60 days'
        when current_date - invoices.due_date between 61 and 90 then '61-90 days'
        else '90+ days'
    end as aging_bucket
from invoices
inner join status on invoices.invoice_id = status.invoice_id
