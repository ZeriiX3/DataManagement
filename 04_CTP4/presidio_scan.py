"""CTP 4 - Exercise 1b: find PII hidden in free text with Microsoft Presidio.
Run from 04_CTP4:  python presidio_scan.py
"""
import pandas as pd
from presidio_analyzer import AnalyzerEngine
from presidio_analyzer.nlp_engine import NlpEngineProvider
from presidio_analyzer.predefined_recognizers import PhoneRecognizer
from presidio_anonymizer import AnonymizerEngine
from presidio_anonymizer.entities import OperatorConfig

# 1. Small English model (fits 8 GB laptops). Default would download the large model.
nlp = NlpEngineProvider(nlp_configuration={"nlp_engine_name": "spacy",
                                           "models": [{"lang_code": "en", "model_name": "en_core_web_sm"}]}).create_engine()
analyzer = AnalyzerEngine(nlp_engine=nlp, supported_languages=["en"])

# TODO 2 (done): the default phone recognizer only knows some countries.
# ShopFast also sells in Belgium and Spain -> add a recognizer for those regions.
print("Default PhoneRecognizer supported_regions:", PhoneRecognizer().supported_regions)
analyzer.registry.add_recognizer(PhoneRecognizer(supported_regions=["BE", "ES"]))

df = pd.read_csv("../shopfast-kit/data/support_tickets.csv", dtype=str).fillna("")

# --- Baseline scan (full entity set, same for every column) -> confirms the "noise" problem ---
BASELINE_ENTITIES = ["PERSON", "EMAIL_ADDRESS", "PHONE_NUMBER", "IBAN_CODE", "CREDIT_CARD", "DATE_TIME", "LOCATION"]
baseline_hits = []
for _, row in df.iterrows():
    for col in ["message", "agent_notes"]:
        for r in analyzer.analyze(text=row[col], language="en", entities=BASELINE_ENTITIES, score_threshold=0.4):
            baseline_hits.append({"ticket_id": row["ticket_id"], "column": col, "entity": r.entity_type,
                                   "text": row[col][r.start:r.end], "score": round(r.score, 2)})
baseline_hits = pd.DataFrame(baseline_hits)
baseline_hits.to_csv("pii_findings.csv", index=False)
print("\n--- Baseline findings (untuned) ---")
print(baseline_hits.groupby(["column", "entity"]).size().to_string())

# TODO 3 (done, see precision_note.md): manually checked 20 DATE_TIME + 20 PERSON findings.
#   DATE_TIME on 'message'      -> 4/20 real dates  (16/20 are order numbers / IBAN or card fragments): LOW precision
#   DATE_TIME on 'agent_notes'  -> genuine birth dates agents wrote down to verify identity: HIGH precision, real PII
#   PERSON     on 'message'     -> 19/20 real names (1 false positive: a generated city name): HIGH precision

# TODO 4 (done): tune entities per column based on that precision check.
ENTITIES_MESSAGE = ["PERSON", "EMAIL_ADDRESS", "PHONE_NUMBER", "IBAN_CODE", "CREDIT_CARD", "LOCATION"]  # DATE_TIME dropped: pure noise here
ENTITIES_AGENT_NOTES = ["DATE_TIME", "PERSON", "LOCATION"]  # DATE_TIME kept: real birth dates leak here

tuned_hits = []
for _, row in df.iterrows():
    for col, entities in [("message", ENTITIES_MESSAGE), ("agent_notes", ENTITIES_AGENT_NOTES)]:
        for r in analyzer.analyze(text=row[col], language="en", entities=entities, score_threshold=0.4):
            tuned_hits.append({"ticket_id": row["ticket_id"], "column": col, "entity": r.entity_type,
                                "start": r.start, "end": r.end, "text": row[col][r.start:r.end], "score": round(r.score, 2)})
tuned_hits = pd.DataFrame(tuned_hits)
tuned_hits.to_csv("pii_findings_tuned.csv", index=False)
print("\n--- Tuned findings (per-column entity list) ---")
print(tuned_hits.groupby(["column", "entity"]).size().to_string())
print(f"\nNoise removed by tuning: {len(baseline_hits) - len(tuned_hits)} findings "
      f"({len(baseline_hits)} -> {len(tuned_hits)})")

# TODO 5 (done): redact with the Anonymizer -> support_tickets_redacted.csv
anonymizer = AnonymizerEngine()
operators = {"DEFAULT": OperatorConfig("replace", {"new_value": "<REDACTED>"})}

def redact(text, entities):
    if not text:
        return text
    results = analyzer.analyze(text=text, language="en", entities=entities, score_threshold=0.4)
    return anonymizer.anonymize(text=text, analyzer_results=results, operators=operators).text

redacted = df.copy()
redacted["message"] = df["message"].map(lambda t: redact(t, ENTITIES_MESSAGE))
redacted["agent_notes"] = df["agent_notes"].map(lambda t: redact(t, ENTITIES_AGENT_NOTES))
redacted.to_csv("support_tickets_redacted.csv", index=False)
print("\nWrote support_tickets_redacted.csv")
