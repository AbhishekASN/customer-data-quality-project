-- ============================================================
-- Reconciliation & data-quality queries
-- Run against the SQLite database built from the three raw
-- source exports (customers_source, orders_source, returns_source)
-- ============================================================

-- 1. Duplicate order lines (same Order ID + Product ID + Sales + Quantity)
SELECT "Order ID", "Product ID", COUNT(*) AS n_copies
FROM orders_source
GROUP BY "Order ID", "Product ID", "Sales", "Quantity"
HAVING COUNT(*) > 1;

-- 2. Duplicate customer records (same Customer ID appearing more than once)
SELECT "Customer ID", COUNT(*) AS n_copies
FROM customers_source
GROUP BY "Customer ID"
HAVING COUNT(*) > 1;

-- 3. Orphan returns: Order IDs in the returns feed that don't exist
--    anywhere in the orders feed (a classic multi-source reconciliation break)
SELECT DISTINCT r."Order ID"
FROM returns_source r
LEFT JOIN orders_source o ON r."Order ID" = o."Order ID"
WHERE o."Order ID" IS NULL;

-- 4. Orders missing a matching customer record (referential integrity check)
SELECT DISTINCT o."Customer ID"
FROM orders_source o
LEFT JOIN customers_source c ON o."Customer ID" = c."Customer ID"
WHERE c."Customer ID" IS NULL;

-- 5. Rows with negative Quantity (data entry errors)
SELECT "Order ID", "Product ID", "Quantity"
FROM orders_source
WHERE "Quantity" < 0;

-- 6. Customers with missing State (completeness check)
SELECT COUNT(*) AS missing_state_count
FROM customers_source
WHERE "State" IS NULL OR TRIM("State") = '';

-- 7. Final reconciled view: one row per order line, joined to its
--    cleaned customer record, flagged with whether it was returned
SELECT
    o."Order ID",
    o."Order Date",
    o."Sales",
    o."Profit",
    c."Customer Name",
    c."State",
    c."Region",
    CASE WHEN r."Order ID" IS NOT NULL THEN 1 ELSE 0 END AS was_returned
FROM orders_source o
LEFT JOIN customers_source c ON o."Customer ID" = c."Customer ID"
LEFT JOIN returns_source r ON o."Order ID" = r."Order ID";
