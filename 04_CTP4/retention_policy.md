# ShopFast — Data Retention Policy

**Version:** 1.0 · **Owner:** Sara Martin (Head of Sales) · **Approved by DPO on:** 2026-12-02 · **Review:** every 12 months

## 1. Purpose and scope
This policy sets how long ShopFast keeps each category of data and what happens to it afterwards, so that data is
not kept "just in case" (GDPR art. 5.1.e, storage limitation). It covers every system identified in the CM 2 inventory
and CTP 3 lineage: the `raw` and `analytics` schemas in PostgreSQL, the CTP 3 dbt/DuckDB layer, CSV exports, and
operational logs/backups.

## 2. Retention schedule
| Data category | Example tables | Retention period | Starts from | Legal or business reason | Action at the end (delete / anonymise / archive) |
|---|---|---|---|---|---|
| Customer account | raw.customers, analytics.customers | 3 years of inactivity | Last order or last login | CNIL guidance on commercial-relationship data for an inactive customer; no ongoing purpose once the relationship ends | Anonymise (sever identifiers) or delete on request, as done for Camille (DSAR-2026-014) |
| Orders & invoices | raw.orders, raw.payments | 10 years | Order / invoice date | French Code de commerce art. L123-22 (accounting records) | Anonymise the personal link (`customer_id` to NULL), keep the accounting facts; delete only after the 10 years |
| Support tickets | raw.support_tickets | 24 months | Ticket closed_at | Proof of service handling for quality/dispute follow-up, balanced against data minimisation | Delete (including any PII the Presidio scan found in free text) |
| Marketing lists | raw.marketing_campaign_export | Until consent withdrawn, or 3 years of no engagement | Consent given / last campaign interaction | GDPR art. 6.1.a (consent) + art. 21 (right to object) | Delete immediately on objection/withdrawal; otherwise after 3 years of inactivity |
| Analytics aggregates | analytics.*, dbt DuckDB marts (fct_orders, dim_customers) | Same clock as the source table they are derived from | Same start event as the source row | A derived copy cannot outlive the record it was built from, or erasure becomes incomplete (see Exercise 4) | Re-run the pipeline after the source is anonymised/deleted so the derived copy matches within the same erasure cycle |
| Logs & backups | Database backups, application logs | Logs: 35 days. Backups: 90-day rolling cycle | Log/backup creation date | Operational necessity (incident response, disaster recovery) vs. minimisation | Automatic rotation/deletion; an erasure request is applied to the live system immediately and is allowed to reach backups only at the next rotation (CNIL-accepted practice), never restored without re-applying the erasure |

## 3. Legal hold
A deletion (scheduled or requested) is suspended only by a **legal hold**, raised by the **DPO or General Counsel**,
for an active dispute, an audit, or a police/judicial request. A legal hold is recorded in `governance.legal_holds`
(case reference, scope, who raised it, start date, review date) — the same governance schema as the erasure log,
and like that log it holds no personal data beyond a case reference. A hold is reviewed every 3 months and lifted
explicitly; it is never left open by default.

## 4. Roles (RACI)
| Task | Owner | DPO | Steward | Custodian |
|---|---|---|---|---|
| Define the retention period per category | C | A/R | C | I |
| Approve an exception or a legal hold | A | R | I | I |
| Run the scheduled purge/anonymisation job | I | I | C | A/R |
| Check the purge actually ran (row counts, log entries) | I | C | A/R | C |

## 5. Evidence
Every scheduled purge and every erasure request writes one row per table into `governance.erasure_log` (table,
action, row count, legal basis, timestamp, executed_by) — the same mechanism used in `erase_10423.sql` — so the
policy's application is provable without ever storing the data subject's name, email or other personal data in the
log itself.
