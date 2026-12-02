"""CTP 4 - Exercise 3 (completed): pseudonymisation is not anonymisation.
Part A: an UNSALTED hash of an email can be reversed by anyone who has a list of emails.
Part B: k-anonymity of a 'harmless' export (postal code + birth year + tier).
"""
import hashlib, hmac
import pandas as pd

c = pd.read_csv("../shopfast-kit/data/customers.csv", dtype=str).drop_duplicates()
c["email"] = c["email"].str.strip().str.lower()
c = c[c["email"].notna()]

# ---------- Part A ----------
c["email_sha256"] = c["email"].map(lambda e: hashlib.sha256(e.encode()).hexdigest())          # what a junior engineer ships

SECRET = b"ctp4-training-secret-key-never-commit-the-real-one"  # TODO A1: key kept outside Git in real life (env var / secret manager)
c["email_hmac"] = c["email"].map(lambda e: hmac.new(SECRET, e.encode(), hashlib.sha256).hexdigest())

leaked = pd.read_csv("../shopfast-kit/data/marketing_campaign_export.csv", dtype=str)  # attacker has a list of emails
lookup = {hashlib.sha256(e.strip().lower().encode()).hexdigest(): e for e in leaked["email"].dropna()}
reid_plain = c["email_sha256"].map(lookup).notna().sum()
print(f"Part A - re-identified with a list of {len(lookup)} emails: plain SHA-256 = {reid_plain}")

# TODO A2 (done): try the same attack on email_hmac.
lookup_hmac = {hmac.new(SECRET, e.strip().lower().encode(), hashlib.sha256).hexdigest(): e for e in leaked["email"].dropna()}
reid_hmac_with_secret = c["email_hmac"].map(lookup_hmac).notna().sum()
# An attacker WITHOUT the secret key cannot even build this lookup table: they would have to guess SECRET,
# or brute-force every email against every possible key, which is infeasible (the whole point of a keyed HMAC).
lookup_attacker_no_secret = {hashlib.sha256(e.strip().lower().encode()).hexdigest(): e for e in leaked["email"].dropna()}
reid_hmac_attacker = c["email_hmac"].map(lookup_attacker_no_secret).notna().sum()
print(f"Part A - re-identified on email_hmac, attacker WITH the secret key = {reid_hmac_with_secret} (same as plain hash: the key alone doesn't protect you if it leaks too)")
print(f"Part A - re-identified on email_hmac, attacker WITHOUT the secret key = {reid_hmac_attacker} "
      "(0: hashing the leaked emails with plain SHA-256 produces completely different values than our keyed HMAC, "
      "so the attacker's precomputed lookup table is useless without the secret)")

# ---------- Part B ----------
import re
c["birth_year"] = c["birth_date"].map(lambda v: int(re.search(r"(\d{4})", str(v)).group(1)) if re.search(r"(\d{4})", str(v)) else None)
qi = ["postal_code", "birth_year", "loyalty_tier"]          # quasi-identifiers of a 'harmless' export
k = c.groupby(qi)["customer_id"].transform("count")       # k = size of the group each row belongs to
print(f"Part B - {int((k == 1).sum())} of {len(c)} rows are unique (k=1) on {qi}")

# TODO B1 (done): generalise - postal code -> 2-digit department, birth year -> decade.
c["department"] = c["postal_code"].str[:2]
c["birth_decade"] = (c["birth_year"] // 10) * 10
qi1 = ["department", "birth_decade", "loyalty_tier"]
k1 = c.groupby(qi1)["customer_id"].transform("count")
print(f"Part B TODO B1 - after generalising to {qi1}: {int((k1 == 1).sum())} of {len(c)} rows are unique (k=1); "
      f"{int((k1 < 5).sum())} rows are in a group smaller than 5")

# TODO B2 (done): generalise further - country instead of department - until k >= 5 for most rows.
c["country_norm"] = c["country"].str.strip().str.upper().replace({
    "FRANCE": "FR", "FRA": "FR", "GERMANY": "DE", "ALLEMAGNE": "DE", "DEU": "DE",
    "SPAIN": "ES", "ESPAGNE": "ES", "BELGIUM": "BE", "BELGIQUE": "BE", "BEL": "BE",
})
qi2 = ["country_norm", "birth_decade", "loyalty_tier"]
k2 = c.groupby(qi2)["customer_id"].transform("count")
print(f"Part B TODO B2 - after generalising to {qi2}: {int((k2 == 1).sum())} of {len(c)} rows are unique (k=1); "
      f"{int((k2 < 5).sum())} rows are in a group smaller than 5")

# TODO B3 (done): suppress the remaining rows with k < 5.
before = len(c)
c_anonymous = c[k2 >= 5].copy()
after = len(c_anonymous)
print(f"Part B TODO B3 - suppressing groups with k < 5: kept {after} of {before} rows, lost {before - after} "
      f"({(before - after) / before:.1%})")

# --- 3 lines: when is an export anonymous enough to leave ShopFast? (see anonymity_note.md) ---
