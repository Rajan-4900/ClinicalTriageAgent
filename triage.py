from pydantic import BaseModel
import os
import json

class PatientInput(BaseModel):
    name: str
    age: int
    symptoms: str
    bp: int
    spo2: int
    heart_rate: int
    pain: int

class TriageOutput(BaseModel):
    priority: int
    department: str

def evaluate_patient_rules(patient: PatientInput) -> TriageOutput:
    """Original Rule-Based Fallback Logic"""
    symptoms_lower = patient.symptoms.lower()
    
    # Recognize keywords
    has_breathing_problem = "breathing problem" in symptoms_lower
    has_chest_pain = "chest pain" in symptoms_lower
    has_fever = "fever" in symptoms_lower
    has_headache = "headache" in symptoms_lower
    has_vomiting = "vomiting" in symptoms_lower
    
    has_normal_vitals = (
        60 <= patient.heart_rate <= 100 and
        90 <= patient.bp <= 120 and
        patient.spo2 >= 95
    )
    
    # Rule 1: Breathing problem or low SPO2
    if has_breathing_problem or patient.spo2 < 92:
        return TriageOutput(priority=1, department="Emergency")
        
    # Rule 2: Chest pain
    if has_chest_pain:
        return TriageOutput(priority=1, department="Cardiology")
        
    # Rule 3: Fever and normal vitals
    if has_fever and has_normal_vitals:
        return TriageOutput(priority=4, department="General")
        
    # Rule 4: Abnormal vitals (High BP or HR)
    if patient.bp > 140 or patient.heart_rate > 110:
        return TriageOutput(priority=2, department="General")
        
    # Rule 5: Otherwise
    return TriageOutput(priority=3, department="General")

def evaluate_patient(patient: PatientInput) -> TriageOutput:
    """Tries to use AI for triage evaluation, falls back to rules if missing API key or error."""
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        print("No OPENAI_API_KEY found. Falling back to rule-based logic.")
        return evaluate_patient_rules(patient)
        
    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key)
        
        prompt = f"""
        You are a highly advanced Clinical Triage Agent logic engine.
        Evaluate this patient and return ONLY a valid JSON object representing the triage decision.
        
        Patient details:
        Name: {patient.name}
        Age: {patient.age}
        Symptoms: {patient.symptoms}
        BP: {patient.bp}
        Heart Rate: {patient.heart_rate}
        SpO2: {patient.spo2}
        Pain (0-10): {patient.pain}
        
        Rules:
        - Analyze vitals and symptoms carefully to determine the urgency.
        - Output a strict JSON formatted string.
        - Must include exactly two keys:
           "priority": an integer from 1 to 5 (where 1 is highest criticality/most urgent)
           "department": a string representing the medical department (e.g., "Emergency", "Cardiology", "General", "Neurology")
        """
        
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "system", "content": prompt}],
            response_format={ "type": "json_object" },
            temperature=0.0
        )
        
        result_str = response.choices[0].message.content
        result_json = json.loads(result_str)
        
        return TriageOutput(
            priority=int(result_json.get("priority", 3)),
            department=str(result_json.get("department", "General"))
        )
        
    except Exception as e:
        print(f"AI Triage failed: {e}. Falling back to rules.")
        return evaluate_patient_rules(patient)

if __name__ == "__main__":
    # A quick test to verify the logic directly when running this file
    sample_patient = PatientInput(
        age=60, symptoms="severe chest pain", 
        bp=140, spo2=95, heart_rate=110, pain=8
    )
    print("Testing triage.py directly:")
    print(f"Input: {sample_patient}")
    print(f"Result: {evaluate_patient(sample_patient)}")
