with source as (
    select * from {{ ref('raw_invoices') }}
)

select
    invoice_id,
    invoice_number,
    trim(customer_name) as customer_name,
    trim(lower(customer_email)) as customer_email,
    cast(issued_date as date) as issued_date,
    cast(due_date as date) as due_date,
    cast(nullif(paid_date, '') as date) as paid_date,
    upper(trim(currency)) as currency,
    nullif(trim(notes), '') as notes,
    cast(created_at as timestamp) as created_at
from source
