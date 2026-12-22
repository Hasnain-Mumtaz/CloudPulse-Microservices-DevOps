from flask import Flask, jsonify
import time

app = Flask(__name__)
from flask_cors import CORS
CORS(app)

USERS = [
    {"id": 1, "name": "Hasnain", "role": "CI/CD & AWS Lead"},
    {"id": 2, "name": "Zahid", "role": "Intro & Git Lead"},
    {"id": 3, "name": "Muhazib", "role": "Microservices Dev"},
    {"id": 4, "name": "Imran", "role": "Docker Lead"},
    {"id": 5, "name": "Sami", "role": "Monitoring & Alerts Lead"},
]


@app.route("/health")
def health():
    return jsonify({"service": "user-service", "status": "UP", "timestamp": time.time()})


@app.route("/users")
def get_users():
    return jsonify({"users": USERS})


@app.route("/users/<int:user_id>")
def get_user(user_id):
    user = next((u for u in USERS if u["id"] == user_id), None)
    if not user:
        return jsonify({"error": "User not found"}), 404
    return jsonify(user)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001)