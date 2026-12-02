-- CTP 4 - Exercise 2 (completed, run as shopfast_admin after 00_setup_analytics.sql)
-- Goal: each job sees only what it needs. Check with:  python test_access.py

-- 1. Group roles = jobs, not people (done for you)
DO $$ BEGIN
  IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'analyst')      THEN CREATE ROLE analyst NOLOGIN; END IF;
  IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'marketing')    THEN CREATE ROLE marketing NOLOGIN; END IF;
  IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'data_science') THEN CREATE ROLE data_science NOLOGIN; END IF;
  IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'support_fr')   THEN CREATE ROLE support_fr NOLOGIN; END IF;
END $$;
GRANT analyst TO ana; GRANT marketing TO mkt; GRANT data_science TO ds; GRANT support_fr TO sup_fr;

-- 2. Nobody but the admin reads schema raw; the 4 group roles get USAGE on schema analytics.
REVOKE ALL ON SCHEMA raw FROM PUBLIC;
REVOKE ALL ON ALL TABLES IN SCHEMA raw FROM PUBLIC;
GRANT USAGE ON SCHEMA analytics TO analyst, marketing, data_science, support_fr;

-- 3. View analytics.v_customers_masked for analysts: masked columns only, no raw table access.
DROP VIEW IF EXISTS analytics.v_customers_masked;
CREATE VIEW analytics.v_customers_masked AS
SELECT
    customer_id,
    left(first_name, 1) || '.'                              AS first_initial,
    regexp_replace(email, '^(.)[^@]*(@.*)$', '\1***\2')      AS email_masked,
    country_code,
    loyalty_tier,
    (birth_year / 10) * 10 || 's'                            AS birth_decade
FROM analytics.customers;
GRANT SELECT ON analytics.v_customers_masked TO analyst;
GRANT SELECT ON analytics.orders TO analyst;

-- 4. View analytics.v_marketing_audience: consented customers only, columns a campaign needs.
DROP VIEW IF EXISTS analytics.v_marketing_audience;
CREATE VIEW analytics.v_marketing_audience AS
SELECT customer_id, first_name, email, country_code, loyalty_tier
FROM analytics.customers
WHERE has_marketing_consent = true;
GRANT SELECT ON analytics.v_marketing_audience TO marketing;

-- 5. View analytics.v_ds_churn_features: customer_id replaced by a salted hash, plus order features.
DROP VIEW IF EXISTS analytics.v_ds_churn_features;
CREATE VIEW analytics.v_ds_churn_features AS
SELECT
    encode(sha256(convert_to(c.customer_id::text || ':ctp4-training-salt', 'UTF8')), 'hex') AS customer_pseudo_id,
    c.country_code,
    c.loyalty_tier,
    c.has_marketing_consent,
    count(o.order_id)                     AS lifetime_orders,
    max(o.order_date)                     AS last_order_date,
    coalesce(sum(o.total_amount_eur), 0)  AS lifetime_amount_eur
FROM analytics.customers c
LEFT JOIN analytics.orders o ON o.customer_id = c.customer_id
GROUP BY c.customer_id, c.country_code, c.loyalty_tier, c.has_marketing_consent;
GRANT SELECT ON analytics.v_ds_churn_features TO data_science;

-- 6. support_fr: column-level access to French customers only (row-level security).
GRANT SELECT (customer_id, first_name, last_name, phone, country_code) ON analytics.customers TO support_fr;
ALTER TABLE analytics.customers ENABLE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS support_fr_france_only ON analytics.customers;
CREATE POLICY support_fr_france_only ON analytics.customers
    FOR SELECT TO support_fr
    USING (country_code = 'FR');
