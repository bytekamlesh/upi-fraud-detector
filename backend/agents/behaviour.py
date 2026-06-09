def analyse(txn: dict) -> dict:
    score = 0
    reasons = []

    if txn.get("typing_anomaly"):
        score += 45
        reasons.append("Abnormal typing pattern detected")

    session = txn.get("session_duration_seconds", 60)
    if session < 10:
        score += 35
        reasons.append(f"Suspiciously short session: {session} seconds")

    return {
        "agent": "behaviour",
        "score": min(score, 100),
        "reasons": reasons
    }