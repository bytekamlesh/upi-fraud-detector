import asyncio
import json
import random
import time

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

load_dotenv()

from agents import velocity, device, graph, behaviour, orchestrator, time_pattern, amount_pattern
from simulator import generate_transaction

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)

@app.get("/")
def root():
    return {"status": "UPI Fraud Detector is running"}

@app.websocket("/ws")
async def websocket_endpoint(ws: WebSocket):
    await ws.accept()
    print("Dashboard connected!")

    try:
        while True:
            # 70% normal, 30% fraud
            is_fraud = random.random() < 0.40
            txn = generate_transaction(fraud=is_fraud)

            # Run all 4 agents
            results = [
                velocity.analyse(txn),
                device.analyse(txn),
                graph.analyse(txn),
                behaviour.analyse(txn),
                time_pattern.analyse(txn),
                amount_pattern.analyse(txn),
            ]

            # Orchestrator makes final decision
            verdict = orchestrator.decide(txn, results)

            # Build payload for frontend
            payload = {
                "txn_id":       txn["txn_id"],
                "user":         txn["user_name"],
                "amount":       txn["amount"],
                "recipient":    txn["recipient"],
                "city":         txn["city"],
                "device":       txn["device"],
                "verdict":      verdict["verdict"],
                "risk_score":   verdict["risk_score"],
                "explanation":  verdict["explanation"],
                "agent_results": verdict["agent_results"],
                "time":         time.strftime("%H:%M:%S"),
            }

            await ws.send_text(json.dumps(payload))
            print(f"Sent txn {txn['txn_id']} → {verdict['verdict']}")

            # New transaction every 4 seconds
            await asyncio.sleep(4)

    except WebSocketDisconnect:
        print("Dashboard disconnected.")
    except Exception as e:
        print(f"Error: {e}")