def grade_prediction(predicted: dict, expected: dict) -> float:
    """
    Grades the predicted output against the expected output.
    Returns:
        +0.5 if priority matches
        +0.5 if department matches
        Total score between 0 and 1
    """
    score = 0.0
    
    if predicted.get("priority") == expected.get("priority"):
        score += 0.5
        
    if predicted.get("department") == expected.get("department"):
        score += 0.5
        
    return score

def summarize_results(scores: list[float]) -> dict:
    """
    Calculates the total tests, average score, and accuracy percentage.
    """
    total_tests = len(scores)
    if total_tests == 0:
        return {"total_tests": 0, "total_score": 0.0, "average_score": 0.0, "accuracy_percentage": 0.0}
        
    total_score = sum(scores)
    average_score = total_score / total_tests
    accuracy = average_score * 100
    
    return {
        "total_tests": total_tests,
        "total_score": total_score,
        "average_score": average_score,
        "accuracy_percentage": accuracy
    }
