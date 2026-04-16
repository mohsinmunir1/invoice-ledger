with line_items as (
    select * from {{ ref('stg_line_items') }}
)

select
    invoice_id,
    count(*) as total_line_items,
    sum(line_amount) as subtotal,
    sum(tax_amount) as total_tax,
    sum(line_amount + tax_amount) as total_amount,
    min(unit_price) as min_unit_price,
    max(unit_price) as max_unit_price
from line_items
group by invoice_id
