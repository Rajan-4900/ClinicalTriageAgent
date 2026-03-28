from db import SessionLocal, TriageRecord

db = SessionLocal()
records = db.query(TriageRecord).all()

print("\n=== Data currently saved in triage.db ===")
if not records:
    print("No records found yet. Submit a patient in the Streamlit UI first!")
else:
    for r in records:
        print(f"Patient #{r.id} | Age: {r.age} | Vitals: BP {r.bp}, HR {r.heart_rate}, SpO2 {r.spo2}")
        print(f"Symptoms: {r.symptoms}")
        print(f"Result: Priority {r.priority} ({r.department})")
        print("-" * 40)
        
db.close()
