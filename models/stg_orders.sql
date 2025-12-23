{{ config(materialized='table') }}

SELECT
    Invoice        AS invoice_no,
    StockCode      AS stock_code,
    Description    AS description,
    Quantity       AS quantity,
    InvoiceDate    AS invoice_date,
    Price          AS unit_price,
    "Customer ID"  AS customer_id,
    Country        AS country
FROM {{ source('public', 'stg_orders') }}
WHERE Quantity > 0
  AND Price > 0
  AND "Customer ID" IS NOT NULL
