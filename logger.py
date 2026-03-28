import json
import os
from datetime import datetime

LOG_FILE = "logs.json"

def log_triage(patient_input: dict, predicted_output: dict, score: float = None):
    """
    Appends the triage request and response to a JSON-lines file (logs.json).
    Using append mode ('a') ensures we don't overwrite the existing file.
    """
    log_entry = {
        "timestamp": datetime.now().isoformat(),
        "patient_input": patient_input,
        "predicted_output": predicted_output,
        "score": score
    }
    
    # Append the new log entry as a single JSON line
    with open(LOG_FILE, "a") as f:
        f.write(json.dumps(log_entry) + "\n")
