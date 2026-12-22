from flask import Flask, jsonify, request
import time

app = Flask(__name__)
from flask_cors import CORS
CORS(app)
NOTIFICATIONS = []


@app.route("/health")
def health():
    return jsonify({"service": "notify-service", "status": "UP", "timestamp": time.time()})


@app.route("/notify", methods=["POST"])
def send_notification():
    data = request.get_json() or {}
    msg = data.get("message", "No message")
    entry = {"id": len(NOTIFICATIONS) + 1, "message": msg, "time": time.time()}
    NOTIFICATIONS.append(entry)
    print(f"[NOTIFY] {msg}", flush=True)
    return jsonify({"sent": True, "entry": entry}), 201


@app.route("/notifications")
def list_notifications():
    return jsonify({"notifications": NOTIFICATIONS})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5003)