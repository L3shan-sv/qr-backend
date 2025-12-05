# app/routes/card.py
from flask import Blueprint, jsonify

card_bp = Blueprint("card", __name__)

@card_bp.route("/pay", methods=["POST"])
def card_pay():
    # Card payments temporarily disabled
    return jsonify({
        "error": "Card payments are not available at the moment.",
        "status": "DISABLED"
    }), 503