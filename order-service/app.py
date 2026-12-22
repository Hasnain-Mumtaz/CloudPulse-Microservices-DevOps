from flask import Flask, jsonify, request
import requests
import time

app = Flask(__name__)
from flask_cors import CORS
CORS(app)
ORDERS = []


@app.route("/health")
def health():
    return jsonify({"service": "order-service", "status": "UP", "timestamp": time.time()})


@app.route("/orders", methods=["GET"])
def list_orders():
    return jsonify({"orders": ORDERS})


@app.route("/orders", methods=["POST"])
def create_order():
    data = request.get_json() or {}
    user_id = data.get("user_id", 1)
    item = data.get("item", "Cloud Server Plan")

    # 1) Call user-service
    user_res = requests.get(f"http://user-service:5001/users/{user_id}", timeout=3)
    if user_res.status_code != 200:
        return jsonify({"error": "Invalid user"}), 400
    user = user_res.json()

    order = {"id": len(ORDERS) + 1, "user": user["name"], "item": item, "status": "CONFIRMED"}
    ORDERS.append(order)

    # 2) Call notify-service
    requests.post(
        "http://notify-service:5003/notify",
        json={"message": f"Order #{order['id']} confirmed for {user['name']} ({item})"},
        timeout=3,
    )
    return jsonify(order), 201


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5002)