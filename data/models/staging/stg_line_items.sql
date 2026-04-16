with source as (
    select * from {{ ref('raw_line_items') }}
)

select
    line_item_id,
    invoice_id,
    trim(description) as description,
    cast(quantity as decimal(12, 2)) as quantity,
    cast(unit_price as decimal(12, 2)) as unit_price,
    cast(tax_rate as decimal(5, 4)) as tax_rate,
    cast(quantity as decimal(12, 2)) * cast(unit_price as decimal(12, 2)) as line_amount,
    cast(quantity as decimal(12, 2)) * cast(unit_price as decimal(12, 2)) * cast(tax_rate as decimal(5, 4)) as tax_amount,
    cast(created_at as timestamp) as created_at
from source
