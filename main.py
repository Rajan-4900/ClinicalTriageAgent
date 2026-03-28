from fastapi import FastAPI
from triage import PatientInput, TriageOutput, evaluate_patient
from logger import log_triage
from db import save_triage_record

app = FastAPI(title="Clinical Triage Agent")

@app.post("/triage", response_model=TriageOutput)
def triage_endpoint(patient: PatientInput):
    """
    Endpoint to evaluate a patient and return triage priority and department.
    """
    result = evaluate_patient(patient)
    
    # Log the request and predicted response (score is None at API level)
    log_triage(patient.model_dump(), result.model_dump())
    
    # Save the request to SQLite DB
    save_triage_record(patient.model_dump(), result.model_dump())
    
    return result
