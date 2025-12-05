from flask import Blueprint, request, jsonify
from app.utils.mpesa import initiate_stk_push

mpesa_test_bp = Blueprint("mpesa_test", __name__)

@mpesa_test_bp.route("/test-pay", methods=["POST"])
def test_pay():
    data = request.json
    phone = data.get("phone")
    amount = data.get("amount")

    if not phone or not amount:
        return jsonify({"error": "Phone and amount required"}), 400

    try:
        response = initiate_stk_push(phone, amount, order_id="TEST123")
        return jsonify(response), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500
