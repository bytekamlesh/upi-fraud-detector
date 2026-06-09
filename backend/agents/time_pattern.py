import datetime

def analyse(txn: dict) -> dict:
    score = 0
    reasons = []

    hour = datetime.datetime.fromtimestamp(txn["timestamp"]).hour

    if 1 <= hour <= 4:
        score += 50
        reasons.append(f"Transaction at {hour}:00 AM — unusual late night activity")

    if hour == 0:
        score += 30
        reasons.append("Transaction at midnight — high risk time window")

    return {
        "agent": "time_pattern",
        "score": min(score, 100),
        "reasons": reasons
    }