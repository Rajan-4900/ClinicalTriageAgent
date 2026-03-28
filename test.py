import requests
import json
from grader import grade_prediction, summarize_results

# Hardcoded test patients
test_patients = [
    {
        "input": {
            "name": "Test Patient 1",
            "age": 60, "symptoms": "severe chest pain radiating to arm", 
            "bp": 140, "spo2": 95, "heart_rate": 110, "pain": 8
        },
        "expected": {"priority": 1, "department": "Cardiology"} # Meets 'chest pain' criteria
    },
    {
        "input": {
            "name": "Test Patient 2",
            "age": 45, "symptoms": "severe breathing problem", 
            "bp": 115, "spo2": 90, "heart_rate": 95, "pain": 4
        },
        "expected": {"priority": 1, "department": "Emergency"} # Meets 'breathing problem' or 'spo2 < 92' criteria
    },
    {
        "input": {
            "name": "Test Patient 3",
            "age": 28, "symptoms": "mild fever and chills", 
            "bp": 110, "spo2": 98, "heart_rate": 85, "pain": 2
        },
        "expected": {"priority": 4, "department": "General"} # Meets 'fever' + 'normal vitals' criteria
    },
    {
        "input": {
            "name": "Test Patient 4",
            "age": 35, "symptoms": "stomach pain", 
            "bp": 118, "spo2": 99, "heart_rate": 75, "pain": 6
        },
        "expected": {"priority": 3, "department": "General"} # Neither rule matched, falls to Otherwise
    },
    {
        "input": {
            "name": "Test Patient 5",
            "age": 50, "symptoms": "high fever and headache", 
            "bp": 145, "spo2": 96, "heart_rate": 105, "pain": 7
        },
        "expected": {"priority": 2, "department": "General"} # Abnormal vitals (BP > 140 or HR > 110)
    }
]

API_URL = "http://127.0.0.1:8000/triage"

def run_tests():
    print("Testing Clinical Triage Agent...\n")
    scores = []
    
    for i, test in enumerate(test_patients, 1):
        print(f"--- Patient {i} ---")
        print(f"Input:    {json.dumps(test['input'])}")
        
        try:
            response = requests.post(API_URL, json=test['input'])
            response.raise_for_status()
            
            predicted = response.json()
            expected = test['expected']
            
            score = grade_prediction(predicted, expected)
            scores.append(score)
            
            print(f"Predicted: {json.dumps(predicted)}")
            print(f"Expected:  {json.dumps(expected)}")
            print(f"Score:     {score:.1f} / 1.0\n")
            
        except requests.exceptions.ConnectionError:
            print(f"Error: Could not connect to API at {API_URL}.")
            print("Make sure the FastAPI server is running (e.g., 'uvicorn main:app --reload')\n")
            return
        except Exception as e:
            print(f"Error during request: {e}\n")
            return
            
    summary = summarize_results(scores)
    print(f"=== Final Evaluation Summary ===")
    print(f"Total Tests: {summary['total_tests']}")
    print(f"Total Score: {summary['total_score']:.1f} / {summary['total_tests']:.1f}")
    print(f"Avg Score:   {summary['average_score']:.2f}")
    print(f"Accuracy:    {summary['accuracy_percentage']:.1f}%")

if __name__ == "__main__":
    run_tests()
