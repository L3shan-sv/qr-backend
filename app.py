import base64
import requests
from datetime import datetime
import os
from dotenv import load_dotenv
from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_socketio import SocketIO, join_room, emit

load_dotenv()

# ====== ENV VARIABLES ======
MPESA_CONSUMER_KEY = os.getenv("MPESA_CONSUMER_KEY")
MPESA_CONSUMER_SECRET = os.getenv("MPESA_CONSUMER_SECRET")
MPESA_SHORTCODE = os.getenv("MPESA_SHORTCODE")
MPESA_PASSKEY = os.getenv("MPESA_PASSKEY")
MPESA_CALLBACK_URL = os.getenv("MPESA_CALLBACK_URL").strip()  # Remove spaces

# ====== SANDBOX URLS ======
OAUTH_URL = "https://sandbox.safaricom.co.ke/oauth/v1/generate?grant_type=client_credentials"
STK_PUSH_URL = "https://sandbox.safaricom.co.ke/mpesa/stkpush/v1/processrequest"

# ====== FLASK + SOCKET.IO ======
app = Flask(__name__)
CORS(app)
socketio = SocketIO(app, cors_allowed_origins="*")  # allow all origins for dev

# ====== Mapping CheckoutRequestID -> order.id ======
checkout_id_mapping = {}

# ====== MPESA FUNCTIONS ======
def get_access_token():
    response = requests.get(OAUTH_URL, auth=(MPESA_CONSUMER_KEY, MPESA_CONSUMER_SECRET))
    response.raise_for_status()
    token = response.json().get("access_token")
    print("ACCESS TOKEN:", token)
    return token

def generate_password(shortcode, passkey, timestamp):
    data_to_encode = shortcode + passkey + timestamp
    encoded = base64.b64encode(data_to_encode.encode()).decode()
    return encoded

def stk_push(phone_number, amount):
    access_token = get_access_token()
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    password = generate_password(MPESA_SHORTCODE, MPESA_PASSKEY, timestamp)

    payload = {
        "BusinessShortCode": MPESA_SHORTCODE,
        "Password": password,
        "Timestamp": timestamp,
        "TransactionType": "CustomerPayBillOnline",
        "Amount": amount,
        "PartyA": phone_number,
        "PartyB": MPESA_SHORTCODE,
        "PhoneNumber": phone_number,
        "CallBackURL": MPESA_CALLBACK_URL,
        "AccountReference": "TestPayment",
        "TransactionDesc": "Payment Test"
    }

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }

    response = requests.post(STK_PUSH_URL, json=payload, headers=headers)
    print("STATUS CODE:", response.status_code)
    print("RESPONSE TEXT:", response.text)
    response.raise_for_status()
    return response.json()

# ====== FLASK ROUTES ======
@app.route("/")
def home():
    return "MPESA STK Push Backend Running!"

@app.route("/api/create-order", methods=["POST"])
def create_order():
    """Receive frontend order request and trigger STK Push"""
    data = request.json
    phone = data.get("phone")
    amount = data.get("amount")
    order_id = data.get("orderId")  # frontend order ID
    items = data.get("items")       # optional

    if not phone or not amount:
        return jsonify({"error": "Missing phone or amount"}), 400

    try:
        res = stk_push(phone, amount)
        checkout_id = res.get("CheckoutRequestID")
        if checkout_id and order_id:
            checkout_id_mapping[checkout_id] = order_id  # map checkout → frontend order

        # Emit immediately that payment was sent
        if order_id:
            socketio.emit("paymentStatus", {"checkoutId": order_id, "status": "SENT"}, room=order_id)
        return jsonify(res)
    except Exception as e:
        if order_id:
            socketio.emit("paymentStatus", {"checkoutId": order_id, "status": "FAILED"}, room=order_id)
        return jsonify({"error": str(e)}), 400

@app.route("/mpesa/callback", methods=["POST"])
def mpesa_callback():
    """Receive MPESA callback from Safaricom"""
    data = request.json
    print("MPESA CALLBACK DATA:", data)

    try:
        callback = data.get("Body", {}).get("stkCallback", {})
        checkout_id = callback.get("CheckoutRequestID")
        result_code = callback.get("ResultCode")
        order_id = checkout_id_mapping.get(checkout_id)

        if order_id:
            status = "PAID" if result_code == 0 else "FAILED"
            socketio.emit("paymentStatus", {"checkoutId": order_id, "status": status}, room=order_id)
            checkout_id_mapping.pop(checkout_id, None)
    except Exception as e:
        print("Error parsing callback:", e)

    return jsonify({"success": True})

# ====== SOCKET.IO EVENTS ======
@socketio.on("joinOrderRoom")
def handle_join_order(data):
    room = data if isinstance(data, str) else data.get("orderId")
    join_room(room)
    print(f"Client joined room {room}")

# ====== RUN SERVER ======
if __name__ == "__main__":
    socketio.run(app, debug=True, host="0.0.0.0", port=5000)