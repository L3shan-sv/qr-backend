from flask import Blueprint, request, jsonify
from app.utils.mpesa import initiate_stk_push
from app import db
from app.models.payment import Payment

mpesa_bp = Blueprint("mpesa", __name__)

# ----------------- Real Payment Route -----------------
@mpesa_bp.route("/pay", methods=["POST"])
def pay():
    data = request.json
    payment_id = data.get("payment_id")
    phone = data.get("phone")
    print(f"🧪 [MPESA] /pay hit → Payment ID: {payment_id}, Phone: {phone}")

    payment = Payment.query.get(payment_id)
    if not payment:
        return jsonify({"error": "Payment not found"}), 404

    try:
        response = initiate_stk_push(phone, payment.amount, payment.order_id)
        payment.provider_ref = response.get("CheckoutRequestID")
        db.session.commit()
        print(f"🚀 [MPESA] Payment initiated → CheckoutRequestID: {payment.provider_ref}")
        return jsonify(response), 200
    except Exception as e:
        print("❌ [MPESA] Error initiating payment:", e)
        return jsonify({"error": str(e)}), 500

# ----------------- Test STK Push Route -----------------
@mpesa_bp.route("/test-pay", methods=["POST"])
def test_pay():
    data = request.json
    phone = data.get("phone")
    amount = data.get("amount")
    print(f"🧪 [MPESA] /test-pay hit → Phone: {phone}, Amount: {amount}")

    if not phone or not amount:
        return jsonify({"error": "phone and amount are required"}), 400

    order_id = 12345  # dummy order_id
    try:
        response = initiate_stk_push(phone, amount, order_id)
        print(f"🚀 [MPESA] Test STK Push Response: {response}")
        return jsonify(response)
    except Exception as e:
        print("❌ [MPESA] Error in test-pay:", e)
        return jsonify({"error": str(e)}), 500

# ----------------- Callback Route -----------------
@mpesa_bp.route("/callback", methods=["POST"])
def callback():
    data = request.json
    print("📥 [MPESA] Callback received:", data)

    try:
        body = data['Body']['stkCallback']
        result_code = body['ResultCode']
        checkout_id = body['CheckoutRequestID']
        print(f"🔔 [MPESA] Processing Callback for CheckoutRequestID {checkout_id}")

        payment = Payment.query.filter_by(provider_ref=checkout_id).first()
        if not payment:
            # Create payment record if it doesn't exist (for test-pay cases)
            payment = Payment(
                order_id=None,
                amount=0,
                method="mpesa",
                provider_ref=checkout_id,
                status="FAILED"
            )
            db.session.add(payment)

        if result_code == 0:
            metadata = {item['Name']: item.get('Value') for item in body['CallbackMetadata']['Item']}
            payment.status = "PAID"
            payment.amount = metadata.get("Amount", 0)
            payment.phone = metadata.get("PhoneNumber", "Unknown")
            payment.provider_ref = metadata.get("MpesaReceiptNumber")
            print(f"💰 [MPESA] Status: PAID | Amount: {payment.amount} | Phone: {payment.phone} | Receipt: {payment.provider_ref}")
        else:
            payment.status = "FAILED"
            payment.amount = 0
            payment.phone = "Unknown"
            print(f"💰 [MPESA] Status: FAILED | Amount: {payment.amount} | Phone: {payment.phone} | Receipt: {checkout_id}")

        db.session.commit()
        print(f"✅ [MPESA] Payment record CREATED → Status: {payment.status}")

        return jsonify({"ok": True})
    except Exception as e:
        print("❌ [MPESA] CALLBACK ERROR:", e)
        return jsonify({"ok": False}), 500

# ----------------- History Route -----------------
@mpesa_bp.route("/history", methods=["GET"])
def history():
    payments = Payment.query.order_by(Payment.created_at.desc()).all()
    result = []

    print("📜 [MPESA] Fetching payment history...")
    for p in payments:
        status_emoji = "✅" if p.status == "PAID" else "❌"
        print(f"{status_emoji} ID: {p.id} | Status: {p.status} | Amount: {p.amount} | Phone: {p.phone} | Receipt: {p.provider_ref} | Created: {p.created_at}")
        result.append({
            "id": p.id,
            "status": p.status,
            "status_emoji": status_emoji,
            "amount": p.amount,
            "phone": p.phone or "Unknown",
            "receipt": p.provider_ref,
            "created_at": p.created_at.strftime("%Y-%m-%d %H:%M:%S")
        })

    return {"payments": result}, 200