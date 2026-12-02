# When is an export anonymous enough to leave ShopFast?

- **Every quasi-identifier group must reach k >= 5** (country + birth decade + loyalty tier, not postal code + exact birth year), and any group still smaller than 5 after generalising must be **suppressed outright**, not just hidden — on our customer file that meant losing 13.5% of rows (160/1185) once generalised down to country.
- **Any identifier kept must be a keyed HMAC, not a plain hash** — a plain SHA-256 of emails was reversed for 604/1233 customers with nothing more than 600 emails leaked from last year's marketing export, while the same attack against an HMAC with a secret key re-identified zero.
- If either check still fails (a group under 5, or a hash reversible from a public list), the export is pseudonymised at best — GDPR still applies in full, and it does not leave ShopFast.
