{{ config(materialized='table') }}

SELECT DISTINCT
    customer_id,
    country
FROM {{ ref('stg_orders') }}
WHERE customer_id IS NOT NULL