# Presidio precision check (20 DATE_TIME + 20 PERSON findings manually reviewed)

- **DATE_TIME on `message`: 4/20 real dates (20% precision).** 16 of the 20 sampled findings were order numbers (e.g. `705007`), or fragments of a phone/IBAN/card number — DATE_TIME was dropped from `message` entirely (replaced by `PERSON`, `EMAIL_ADDRESS`, `PHONE_NUMBER`, `IBAN_CODE`, `CREDIT_CARD`, `LOCATION`).
- **DATE_TIME on `agent_notes`: genuine birth dates agents wrote to verify identity** (e.g. "Customer born 1949-05-28, verified identity.") — real PII, so `DATE_TIME` was kept for this column even though it was dropped for `message`.
- **PERSON on `message`: 19/20 real names (95% precision).** The one false positive was `Robertnec`, a Faker-generated city name that looks like a surname — tuning entities per column (dropping `DATE_TIME` from `message`) removed 539 noisy findings overall, from 1011 down to 472.
