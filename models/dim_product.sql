{{ config(materialized='table') }}

SELECT DISTINCT
    stock_code AS product_id,
    description AS product_name
FROM {{ ref('stg_orders') }}
WHERE stock_code IS NOT NULL