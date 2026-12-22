from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
import time

app = Flask(__name__)
CORS(app)

USER_SERVICE_URL = "http://user-service:5001"
NOTIFY_SERVICE_URL = "http://notify-service:5003"

orders = []
next_id = 1

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "healthy", "service": "order-service", "count": len(orders)}), 200

@app.route("/orders", methods=["GET"])
def get_orders():
    return jsonify({"orders": orders}), 200

@app.route("/orders", methods=["POST"])
def create_order():
    global next_id
    data = request.get_json() or {}
    user_id = data.get("user_id", 1)
    item = data.get("item", "Cloud Server Plan")

    # 1. User service se user fetch karein
    user_name = f"User #{user_id}"
    try:
        u_res = requests.get(f"{USER_SERVICE_URL}/users", timeout=3)
        if u_res.ok:
            users = u_res.json().get("users", [])
            match = next((u for u in users if u["id"] == int(user_id)), None)
            if match:
                user_name = match["name"]
    except Exception:
        pass

    order = {
        "id": next_id,
        "item": item,
        "user": user_name,
        "user_id": int(user_id),
        "status": "CONFIRMED",
        "created_at": time.strftime("%H:%M:%S")
    }
    orders.append(order)
    next_id += 1

    # 2. Notify service ko event bhejein
    try:
        requests.post(
            f"{NOTIFY_SERVICE_URL}/notify",
            json={"message": f"Order #{order['id']} confirmed for {user_name} ({item})"},
            timeout=3
        )
    except Exception:
        pass

    return jsonify({"order": order}), 201

@app.route("/orders/<int:order_id>", methods=["PUT", "PATCH"])
def update_order(order_id):
    data = request.get_json() or {}
    for o in orders:
        if o["id"] == order_id:
            if "item" in data and data["item"].strip():
                o["item"] = data["item"].strip()
            if "status" in data:
                o["status"] = data["status"]
            try:
                requests.post(
                    f"{NOTIFY_SERVICE_URL}/notify",
                    json={"message": f"Order #{order_id} updated → {o['status']} ({o['item']})"},
                    timeout=3
                )
            except Exception:
                pass
            return jsonify({"order": o}), 200
    return jsonify({"error": "Order not found"}), 404

@app.route("/orders/<int:order_id>", methods=["DELETE"])
def delete_order(order_id):
    global orders
    before = len(orders)
    orders = [o for o in orders if o["id"] != order_id]
    if len(orders) == before:
        return jsonify({"error": "Order not found"}), 404
    try:
        requests.post(
            f"{NOTIFY_SERVICE_URL}/notify",
            json={"message": f"Order #{order_id} deleted from system"},
            timeout=3
        )
    except Exception:
        pass
    return jsonify({"deleted": order_id}), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5002)
