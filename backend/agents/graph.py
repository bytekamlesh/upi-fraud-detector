def analyse(txn: dict) -> dict:
    score = 0
    reasons = []

    if txn["is_new_recipient"] and txn["amount"] > 3000:
        score += 55
        reasons.append("Large transfer to new/unknown recipient")

    if txn["amount"] > 8000 and txn["is_new_recipient"]:
        score += 30
        reasons.append("Potential mule account pattern detected")

    return {
        "agent": "graph",
        "score": min(score, 100),
        "reasons": reasons
    }