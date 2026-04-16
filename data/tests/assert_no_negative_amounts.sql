select
    invoice_id,
    subtotal,
    total_tax,
    total_amount
from {{ ref('fct_invoices') }}
where subtotal < 0
   or total_tax < 0
   or total_amount < 0
