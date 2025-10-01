import csv
from pathlib import Path
from .connection import get_conn

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
def _load_csv(name: str):
    path = DATA_DIR / name
    with open(path, "r", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def run_all():
    conn=get_conn(); cur=conn.cursor()
    # Reference
    for r in _load_csv("icd_codes.csv"):
        cur.execute("INSERT OR REPLACE INTO icd_codes (code, description) VALUES (?,?)",(r["code"],r["description"]))
    for r in _load_csv("cpt_codes.csv"):
        cur.execute("INSERT OR REPLACE INTO cpt_codes (code, description) VALUES (?,?)",(r["code"],r["description"]))
    for r in _load_csv("benefit_categories.csv"):
        cur.execute("INSERT OR REPLACE INTO benefit_categories (code, name) VALUES (?,?)",(r["code"],r["name"]))
    # Core
    for r in _load_csv("members.csv"):
        cur.execute("""INSERT OR REPLACE INTO members (member_id, first_name, last_name, birth_date, gender, address_line, city, state, postal_code, phone)
        VALUES (?,?,?,?,?,?,?,?,?,?)""",(r["member_id"],r["first_name"],r["last_name"],r["birth_date"],r["gender"],r["address_line"],r["city"],r["state"],r["postal_code"],r["phone"]))
    for r in _load_csv("providers.csv"):
        cur.execute("""INSERT OR REPLACE INTO providers (provider_id, first_name, last_name, org_name, specialty, npi, phone, address_line, city, state, postal_code)
        VALUES (?,?,?,?,?,?,?,?,?,?,?)""",(r["provider_id"],r["first_name"],r["last_name"],r["org_name"],r["specialty"],r["npi"],r["phone"],r["address_line"],r["city"],r["state"],r["postal_code"]))
    for r in _load_csv("benefits.csv"):
        cur.execute("""INSERT OR REPLACE INTO benefits (benefit_id, member_id, plan_name, coverage_start, coverage_end, deductible_amount, oop_max, copay_primary, copay_specialist)
        VALUES (?,?,?,?,?,?,?,?,?)""",(r["benefit_id"],r["member_id"],r["plan_name"],r["coverage_start"],r["coverage_end"],float(r["deductible_amount"]),float(r["oop_max"]),float(r["copay_primary"]),float(r["copay_specialist"])))
    for r in _load_csv("benefit_items.csv"):
        cur.execute("""INSERT OR REPLACE INTO benefit_items (benefit_id, category_code, copay, coinsurance, limit_text)
        VALUES (?,?,?,?,?)""",(r["benefit_id"],r["category_code"],float(r["copay"]),float(r["coinsurance"]),r["limit_text"]))
    for r in _load_csv("claims.csv"):
        cur.execute("""INSERT OR REPLACE INTO claims (claim_id, member_id, provider_id, service_date, diagnosis_code, procedure_code, billed_amount, allowed_amount, member_responsibility, status)
        VALUES (?,?,?,?,?,?,?,?,?,?)""",(r["claim_id"],r["member_id"],r["provider_id"],r["service_date"],r["diagnosis_code"],r["procedure_code"],float(r["billed_amount"]),float(r["allowed_amount"]),float(r["member_responsibility"]),r["status"]))
    for r in _load_csv("clinical_notes.csv"):
        cur.execute("""INSERT OR REPLACE INTO clinical_notes (note_id, member_id, provider_id, note_type, note_date, note_title, note_text)
        VALUES (?,?,?,?,?,?,?)""",(r["note_id"],r["member_id"],r["provider_id"],r["note_type"],r["note_date"],r["note_title"],r["note_text"]))
    conn.commit(); conn.close(); print("CSV ingestion complete.")

if __name__=='__main__':
    from .init_db import init_db
    init_db(); run_all()
