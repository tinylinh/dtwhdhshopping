{{ config(materialized='table') }}

SELECT DISTINCT
    TO_CHAR(invoice_date, 'YYYYMMDD')::INTEGER AS date_id,
    invoice_date AS date,
    EXTRACT(YEAR FROM invoice_date) AS year,
    EXTRACT(MONTH FROM invoice_date) AS month,
    EXTRACT(DAY FROM invoice_date) AS day,
    EXTRACT(QUARTER FROM invoice_date) AS quarter,
    EXTRACT(DOW FROM invoice_date) AS day_of_week
FROM {{ ref('stg_orders') }}
WHERE invoice_date IS NOT NULL