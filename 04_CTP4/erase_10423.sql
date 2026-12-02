-- CTP 4 - Exercise 4: erase customer 10423 / 11233 (Camille Rousseau), request DSAR-2026-014.
-- Run as shopfast_admin: docker exec -i shopfast-db psql -U shopfast_admin -d shopfast < erase_10423.sql
-- DPO decisions: raw.customers / marketing_campaign_export / support_tickets -> DELETE (no legal reason to keep).
--                raw.orders / payments / analytics.orders -> ANONYMISE (sever the customer_id link), because French
--                commercial law requires invoicing/accounting records to be kept 10 years (GDPR art. 17(3)(b):
--                erasure does not override a legal retention obligation) -- only the PERSONAL link must go, not the
--                accounting fact itself.

CREATE SCHEMA IF NOT EXISTS governance;
CREATE TABLE IF NOT EXISTS governance.erasure_log (
    log_id        serial PRIMARY KEY,
    request_ref   text NOT NULL,          -- case reference only (e.g. 'DSAR-2026-014'), never the customer's name/email
    table_name    text NOT NULL,
    action        text NOT NULL,          -- 'deleted' | 'anonymised'
    rows_affected integer NOT NULL,
    legal_basis   text NOT NULL,
    executed_at   timestamptz NOT NULL DEFAULT now(),
    executed_by   text NOT NULL
);

BEGIN;

-- 1. Support tickets: full erasure requested, no legal reason to keep.
WITH del AS (
    DELETE FROM raw.support_tickets WHERE customer_id IN ('10423', '11233') RETURNING 1
)
INSERT INTO governance.erasure_log (request_ref, table_name, action, rows_affected, legal_basis, executed_by)
SELECT 'DSAR-2026-014', 'raw.support_tickets', 'deleted', count(*), 'GDPR art. 17 - erasure requested, no overriding legal basis to keep', 'karim.benali (custodian)'
FROM del;

-- 2. Marketing export: consent withdrawn + erasure requested.
WITH del AS (
    DELETE FROM raw.marketing_campaign_export WHERE customer_id IN ('10423', '11233') RETURNING 1
)
INSERT INTO governance.erasure_log (request_ref, table_name, action, rows_affected, legal_basis, executed_by)
SELECT 'DSAR-2026-014', 'raw.marketing_campaign_export', 'deleted', count(*), 'GDPR art. 17 + art. 21 objection to marketing - consent withdrawn', 'karim.benali (custodian)'
FROM del;

-- 3. Orders & payments: ANONYMISE, do not delete -- 10-year French invoicing retention (Code de commerce art. L123-22).
WITH anon AS (
    UPDATE raw.payments p SET card_last4 = NULL
    FROM raw.orders o
    WHERE o.order_id = p.order_id AND o.customer_id IN ('10423', '11233')
    RETURNING 1
)
INSERT INTO governance.erasure_log (request_ref, table_name, action, rows_affected, legal_basis, executed_by)
SELECT 'DSAR-2026-014', 'raw.payments', 'anonymised (card_last4 removed)', count(*), '10-year invoicing retention (Code de commerce L123-22) - card data not needed for that purpose, removed', 'karim.benali (custodian)'
FROM anon;

WITH anon AS (
    UPDATE raw.orders SET customer_id = NULL
    WHERE customer_id IN ('10423', '11233')
    RETURNING 1
)
INSERT INTO governance.erasure_log (request_ref, table_name, action, rows_affected, legal_basis, executed_by)
SELECT 'DSAR-2026-014', 'raw.orders', 'anonymised (customer_id unlinked)', count(*), '10-year invoicing retention (Code de commerce L123-22) - order kept for accounting, personal link removed', 'karim.benali (custodian)'
FROM anon;

-- 4. Customer account: full erasure requested, both accounts.
WITH del AS (
    DELETE FROM raw.customers WHERE customer_id IN ('10423', '11233') RETURNING 1
)
INSERT INTO governance.erasure_log (request_ref, table_name, action, rows_affected, legal_basis, executed_by)
SELECT 'DSAR-2026-014', 'raw.customers', 'deleted', count(*), 'GDPR art. 17 - erasure requested, no overriding legal basis to keep the account', 'karim.benali (custodian)'
FROM del;

-- 5. Mirror the same decisions in the analytics clean layer (CTP4 Exercise 2), same transaction.
WITH anon AS (
    UPDATE analytics.orders SET customer_id = NULL
    WHERE customer_id IN (10423, 11233)
    RETURNING 1
)
INSERT INTO governance.erasure_log (request_ref, table_name, action, rows_affected, legal_basis, executed_by)
SELECT 'DSAR-2026-014', 'analytics.orders', 'anonymised (customer_id unlinked)', count(*), '10-year invoicing retention, mirrors raw.orders', 'karim.benali (custodian)'
FROM anon;

WITH del AS (
    DELETE FROM analytics.customers WHERE customer_id IN (10423, 11233) RETURNING 1
)
INSERT INTO governance.erasure_log (request_ref, table_name, action, rows_affected, legal_basis, executed_by)
SELECT 'DSAR-2026-014', 'analytics.customers', 'deleted', count(*), 'GDPR art. 17, mirrors raw.customers', 'karim.benali (custodian)'
FROM del;

COMMIT;

-- Proof: read back the log for this case (no personal data in it).
SELECT table_name, action, rows_affected, legal_basis, executed_at FROM governance.erasure_log WHERE request_ref = 'DSAR-2026-014' ORDER BY log_id;
