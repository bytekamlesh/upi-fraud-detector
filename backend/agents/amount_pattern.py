def analyse(txn: dict) -> dict:
    score = 0
    reasons = []

    amount = txn["amount"]

    # Fraudsters often use round numbers
    if amount % 1000 == 0 and amount >= 5000:
        score += 40
        reasons.append(f"Suspiciously round amount: Rs.{amount:.0f}")

    # Just below detection thresholds (e.g. Rs.9999, Rs.4999)
    if amount in range(9800, 10000) or amount in range(4800, 5000):
        score += 45
        reasons.append(f"Amount Rs.{amount:.0f} just below fraud threshold — structuring pattern")

    # Very high amount
    if amount > 20000:
        score += 35
        reasons.append(f"Very high amount Rs.{amount:.0f} for a UPI transaction")

    return {
        "agent": "amount_pattern",
        "score": min(score, 100),
        "reasons": reasons
    }