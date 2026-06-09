WEIGHTS = {
    "velocity":       0.30,
    "device":         0.25,
    "graph":          0.20,
    "behaviour":      0.10,
    "time_pattern":   0.10,
    "amount_pattern": 0.05
}

def decide(txn: dict, agent_results: list) -> dict:

    weighted_score = sum(
        r["score"] * WEIGHTS[r["agent"]]
        for r in agent_results
    )

    all_reasons = []
    for r in agent_results:
        if r["reasons"]:
            all_reasons.extend(r["reasons"])

    if weighted_score >= 25:
        verdict = "BLOCK"
        if all_reasons:
            explanation = (
                f"Transaction BLOCKED — {all_reasons[0]}. "
                f"Risk score {weighted_score:.0f}/100 exceeds safe threshold."
            )
        else:
            explanation = (
                "Transaction blocked due to multiple high-risk signals. "
                f"Overall risk score: {weighted_score:.0f}/100."
            )

    elif weighted_score >= 10:
        verdict = "CHALLENGE"
        if all_reasons:
            explanation = (
                f"Suspicious activity detected — {all_reasons[0]}. "
                "User prompted for additional OTP verification."
            )
        else:
            explanation = (
                "Unusual patterns detected on this transaction. "
                "Additional verification has been requested."
            )

    else:
        verdict = "ALLOW"
        explanation = (
            f"Transaction from {txn['user_name']} of Rs.{txn['amount']:.0f} approved. "
            "All agents report normal behaviour — no fraud signals detected."
        )

    return {
        "verdict":      verdict,
        "risk_score":   round(weighted_score, 1),
        "explanation":  explanation,
        "agent_results": agent_results
    }