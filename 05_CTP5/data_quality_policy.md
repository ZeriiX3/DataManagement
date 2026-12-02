# ShopFast — Data Quality Policy (1 page)

**Version** 1.0 · **Owner** Sara Martin (Head of Sales, Data Council Chair) · **Approved by the Data Council on** 2026-12-02 · **Review** every 12 months

## 1. Purpose
In November 2026, the payments team switched `amount` to cents with no warning: every downstream euro figure became 100x too big, undetected until a human noticed the board report. This policy exists so that a change like that is caught by a test or a contract, automatically, before it reaches anyone who trusts the data.

## 2. Scope
**Year 1: gold-tier data only** — `customers`, `orders`, `payments` and the marts built on them (`fct_orders`, `dim_customers`). Silver/bronze data (product catalogue, support-ticket free text beyond PII redaction) is documented but not yet held to these thresholds; expanding scope is a Year-2 decision once gold data is reliably under control.

## 3. Principles (WHAT, not HOW)
- Every gold table has a named Owner and Steward; no table ships without one.
- Every gold table is tested before anyone queries it, and the test results are visible, not just logged.
- A quality rule is a business decision (the Owner sets the threshold), not an engineering default.
- Personal data is classified and access-limited by default; nobody gets more than their job needs.
- A breaking change to a contract is blocked automatically; it is never caught by a human noticing a wrong number.

## 4. Standards (measurable rules that apply everywhere)
| Dimension | Standard | Threshold |
|---|---|---|
| Completeness | Mandatory fields (keys, amounts, dates) are filled | ≥ 99% filled |
| Uniqueness | Primary keys have no duplicates | 100% unique |
| Validity | Dates are ISO (YYYY-MM-DD); enumerated fields match the contract's allowed values | 100% conformant |
| Timeliness | Gold tables are loaded within the SLA in their data contract | ≥ 95% of loads on time |

## 5. Roles (RACI)
| Activity | Owner | Steward | Custodian | Data Council |
|---|---|---|---|---|
| Decide the threshold (e.g. ≤ 1% missing emails) | A | R | C | I |
| Write the rule in plain words | C | A/R | C | I |
| Code the expectation/contract + run it nightly | I | C | A/R | I |
| Fix the source (form, app export) | A | R | I | I |
| Report the score monthly | I | A/R | C | C |

## 6. Incident handling
Severity follows the CTP 2 table (`quality_scorecard.csv`): **Critical** (money/legal exposure, e.g. the cents incident) stops the load and pages the Custodian on call + Owner within the hour; **High** quarantines bad rows and notifies the Steward next morning; **Medium/Low** load as-is, fix in the next cycle, and are reported in the monthly scorecard.

## 7. Procedures (HOW — links)
`erasure_runbook.md` (CTP 4) · Great Expectations suites `gx_orders.py` / `gx_payments.py` (CTP 2) · data contracts in `contracts/` validated by `datacontract test` and `datacontract breaking` in CI (CTP 5) · `retention_policy.md` (CTP 4/5).

## 8. Exceptions and review
Only the Data Council may grant an exception to a Standard, for a maximum of 90 days, recorded with a reason and a review date — never a silent, permanent carve-out.
