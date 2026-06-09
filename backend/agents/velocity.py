def analyse(txn: dict) -> dict:
    score = 0
    reasons = []

    if txn["amount"] > 3000:
        score += 35
        reasons.append(f"High amount Rs.{txn['amount']:.0f}")

    if txn["amount"] > 8000:
        score += 35
        reasons.append(f"Very high amount Rs.{txn['amount']:.0f}")

    if txn["txn_count_last_hour"] > 8:
        score += 30
        reasons.append(f"{txn['txn_count_last_hour']} transactions in last hour")

    return {
        "agent": "velocity",
        "score": min(score, 100),
        "reasons": reasons
    }