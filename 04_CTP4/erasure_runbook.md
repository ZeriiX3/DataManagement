# Erasure runbook — request DSAR-2026-014 (Camille Rousseau)

**Deadline:** one month from receipt (GDPR art. 12.3) → request received 2026-12-01, due 2027-01-01.
**Owner of the decision:** Sara Martin (Head of Sales)   **DPO informed on:** 2026-12-01   **Executed by (custodian):** Karim Benali (Analytics Engineer)

## 1. Identify the person (all accounts!)
| System / table | How we searched | IDs found |
|---|---|---|
| raw.customers | Matched the email in Camille's request (`camille.rousseau@orange.fr`) against `lower(trim(email))` for every row, not just an exact-ID lookup — this is what surfaced the second account | `customer_id = 10423` (used in orders/tickets/marketing) and `customer_id = 11233` (duplicate account, different name casing, same email) |

## 2. Inventory of her data (lineage from CTP 3 + inventory from the CM 2 lab)
| Where | What | Action: DELETE / ANONYMISE / KEEP | Legal reason if kept | Rows |
|---|---|---|---|---|
| raw.customers | Both accounts (10423, 11233): name, email, phone, birth_date, address | DELETE | - | 2 |
| raw.orders | 9 orders (7 under 10423, 2 under 11233) | ANONYMISE (`customer_id` set to NULL; order kept) | 10-year invoicing retention, Code de commerce art. L123-22 | 9 |
| raw.payments | 9 payments tied to those orders | ANONYMISE (`card_last4` set to NULL; amount/date/method kept) | Same 10-year invoicing retention; card data itself serves no accounting purpose, so it was removed on top | 9 |
| raw.support_tickets | Tickets 30421 (her own erasure request, restated) and 30422 (delivery address) — found by `customer_id`, **not** by name search: two other tickets (30008, 30268) mention a different "Camille" and were correctly left untouched | DELETE | - | 2 |
| raw.marketing_campaign_export | 1 row (campaign `spring_2026`), under 10423 only | DELETE | - | 1 |
| analytics.* (CTP4 clean layer, Postgres) | Same 2 customer rows + 9 orders, mirrored from raw | DELETE (customers) / ANONYMISE (orders), same reasons as above | 10-year invoicing retention for `analytics.orders` | 2 + 9 |
| dbt DuckDB file (CTP3, `dim_customers` / `fct_orders`) | Same 2 customer rows + 9 order rows, derived from the raw CSVs | DELETE (`dim_customers`) / ANONYMISE (`fct_orders.customer_id`), same reasons | Same 10-year retention for the order fact | 2 + 9 |
| CSV files, exports, OpenRefine projects | `02_CTP2/customers_clean.csv` (CTP2 cleaned export) had both rows; the OpenRefine recipe itself holds no personal data (only transformation rules) | DELETE the 2 rows from the CSV | - | 2 |
| Today's own working files (`pii_findings.csv`, `pii_findings_tuned.csv`, `support_tickets_redacted.csv`) | Our own Presidio scan output had re-captured her ticket text as a new copy of her PII | DELETE the rows for ticket_id 30421/30422 | - | 8 + 6 + 2 |
| Backups and logs | Not applicable in this local training environment (single Docker volume, no backup job configured). **In production, this is the real gap**: a backup taken before today still holds her full record and must be covered by the backup-retention rule in `retention_policy.md`, since it cannot be edited in place. | N/A here / flag for production | - | - |

## 3. Execution (SQL file name, date, who)
`erase_10423.sql`, executed 2026-12-02, by Karim Benali (custodian), as one transaction (`BEGIN … COMMIT`) against `shopfast-db`. Every statement also inserts one row into `governance.erasure_log` (table, action, row count, legal basis, timestamp) in the same transaction, referenced only by case number `DSAR-2026-014` — no name, email or customer_id in the log.

## 4. Verification (queries proving nothing is left, Presidio re-scan)
- `select count(*) from raw.customers where customer_id in ('10423','11233')` → **0**
- `select count(*) from raw.support_tickets where customer_id in ('10423','11233')` → **0**
- `select count(*) from raw.marketing_campaign_export where customer_id in ('10423','11233')` → **0**
- `select count(*) from raw.orders where customer_id in ('10423','11233')` (i.e. still linked) → **0** (the 9 orders still exist, with `customer_id = NULL`, `total_amount_eur` unchanged — confirmed by reading the rows back)
- `select count(*) from raw.payments ... where card_last4 is not null` for her former orders → **0**
- Free-text re-scan on the live platform: `select count(*) from raw.support_tickets where message ilike '%camille.rousseau%' or message ilike '%14 rue paul bert%'` → **0** (this replaces re-running Presidio on a now-deleted ticket text; the live platform is confirmed clean, which is what GDPR actually requires)
- `select * from governance.erasure_log where request_ref = 'DSAR-2026-014'` checked by hand and grepped for "camille"/"rousseau"/"orange.fr" → **no match**: the log itself carries no personal data

## 5. Answer to the customer (5 lines)

> Dear Ms Rousseau,
>
> We found and deleted both of your ShopFast accounts (you had registered twice under the same email), your support messages, and removed you from our marketing list — you will not be contacted again.
> We kept your 9 past orders and their payments, but removed every personal link to you, because French law requires us to keep invoicing records for 10 years; no name, email or card number remains attached to them.
> This was completed today, 2026-12-02, well within the one-month legal deadline.
> It is logged under case DSAR-2026-014 for our own audit trail, which itself contains no personal data about you.
> Thank you for your trust in ShopFast — please reach out to privacy@shopfast.example if you have any question about what was kept or why.
