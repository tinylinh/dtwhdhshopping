{{ config(materialized='table') }}

SELECT
    invoice_no,
    TO_CHAR(invoice_date, 'YYYYMMDD')::INTEGER AS date_id,
    stock_code AS product_id,
    customer_id,
    quantity,
    unit_price,
    (quantity * unit_price) AS sales_amount
FROM {{ ref('stg_orders') }}
WHERE quantity > 0
  AND unit_price > 0
  AND customer_id IS NOT NULL