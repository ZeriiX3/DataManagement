# Reply: How to ship cents safely

Your proposed change (`datacontract breaking payments.yaml payments_contract_v2_PROPOSED.yaml`) is blocked: it removes `amount` and renames it to `amount_cents`, which is a **breaking change** that every downstream consumer (`fct_orders`, the Finance report, the Sales dashboard) would silently fail or misread.

Ship it like this instead:
1. Add `amount_cents` as a **new optional field** alongside the existing `amount` — this is non-breaking, bump to **v1.1.0**.
2. Announce a deprecation date for `amount` (we propose **2027-02-01**, giving every consumer ~2 months) and update the contract's `description.limitations` to say so.
3. Once every consumer has migrated to `amount_cents` (confirmed via the contract's `team.members`/consumer list, not just an email), remove `amount` in a **v2.0.0** release on that date, which `datacontract breaking` will correctly flag and CODEOWNERS will require our sign-off plus Finance's before merging.
