# Impact Analysis: Payments team switching `amount` to cents

**What breaks:** `stg_payments.amount` feeds `fct_orders` (gross/refunded/net revenue) and then `dim_customers.lifetime_net_revenue_eur` — every euro figure downstream becomes 100x too big, silently, because a naive check (not null, unique, right currency) still passes on cent values.
**Who is downstream (`dbt ls --select source:shopfast_raw.payments+`):** `stg_payments` → `fct_orders` → `dim_customers` → the **Sales dashboard**, the **Finance monthly revenue report**, and the **churn-prediction ML model**.
**Who to warn:** Sara Martin (Sales dashboard owner), Paul Girard (Finance report owner, Head of Finance), Karim Benali (Steward, churn model owner) — all three before the change ships, not after the board asks why revenue jumped 100x.
**What test to add:** a range/distribution test on `stg_payments.amount` (e.g. `dbt_utils.accepted_range` with a sensible max, plus a check that the raw text always carries 2 decimals) — exactly the kind of check the naive not-null/unique/allowed-values suite misses, as shown in the CTP2 `gx_payments.py` exercise.
**Who approves the change:** Paul Girard (Head of Finance), as owner of `stg_payments` in `_staging.yml` — no unit change to a financial column ships without Finance sign-off and an updated `data_dictionary_template.csv` entry.
