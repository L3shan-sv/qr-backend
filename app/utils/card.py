from flask import Blueprint

card_bp = Blueprint("card", __name__)

# Example route
@card_bp.route("/card/pay", methods=["POST"])
def card_pay():
    return {"message": "Card payment route working"}
