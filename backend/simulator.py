import random
import time
import uuid
from faker import Faker

fake = Faker("en_IN")

USER_PROFILES = {
    "user_001": {
        "name": "Rahul Sharma",
        "avg_txn": 500,
        "usual_city": "Jaipur",
        "usual_device": "Samsung_A52"
    },
    "user_002": {
        "name": "Priya Mehta",
        "avg_txn": 1200,
        "usual_city": "Mumbai",
        "usual_device": "iPhone_13"
    },
    "user_003": {
        "name": "Amit Verma",
        "avg_txn": 300,
        "usual_city": "Delhi",
        "usual_device": "Redmi_Note11"
    },
}

def generate_transaction(fraud=False):
    user_id = random.choice(list(USER_PROFILES.keys()))
    profile = USER_PROFILES[user_id]

    txn = {
        "txn_id": str(uuid.uuid4())[:8].upper(),
        "user_id": user_id,
        "user_name": profile["name"],
        "amount": round(random.uniform(100, 800), 2),
        "recipient": fake.name(),
        "city": profile["usual_city"],
        "device": profile["usual_device"],
        "timestamp": time.time(),
        "txn_count_last_hour": random.randint(1, 3),
        "is_new_recipient": False,
        "typing_anomaly": False,
        "session_duration_seconds": random.randint(30, 120),
    }

    if fraud:
        fraud_type = random.choice(["velocity", "device", "graph", "behaviour"])

        if fraud_type == "velocity":
            txn["amount"] = round(random.uniform(8000, 25000), 2)
            txn["txn_count_last_hour"] = random.randint(12, 30)

        elif fraud_type == "device":
            txn["device"] = "Unknown_Device_XYZ"
            txn["city"] = random.choice(["Lagos", "Minsk", "Unknown_Location"])

        elif fraud_type == "graph":
            txn["is_new_recipient"] = True
            txn["amount"] = round(random.uniform(5000, 15000), 2)

        elif fraud_type == "behaviour":
            txn["typing_anomaly"] = True
            txn["session_duration_seconds"] = random.randint(3, 8)

    return txn