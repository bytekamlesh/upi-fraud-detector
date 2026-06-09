KNOWN_DEVICES = [
    "Samsung_A52",
    "iPhone_13",
    "Redmi_Note11",
    "OnePlus_9"
]

SUSPICIOUS_CITIES = [
    "Lagos",
    "Minsk",
    "Unknown_Location",
    "Bucharest"
]

def analyse(txn: dict) -> dict:
    score = 0
    reasons = []

    if txn["device"] not in KNOWN_DEVICES:
        score += 50
        reasons.append(f"Unknown device: {txn['device']}")

    if txn["city"] in SUSPICIOUS_CITIES:
        score += 45
        reasons.append(f"Login from suspicious location: {txn['city']}")

    return {
        "agent": "device",
        "score": min(score, 100),
        "reasons": reasons
    }