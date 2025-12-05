from flask import Blueprint, request, jsonify
from app import db
from app.models.order import Order
from app.models.split import Split
from app.models.payment import Payment

checkout_bp = Blueprint("checkout", __name__)

@checkout_bp.route("/", methods=["POST"])
def create_order():
    """
    Expected JSON:
    {
        "user_id": 1,
        "total": 1000,
        "split_with": [2,3],  # optional: IDs of users sharing the bill
        "method": "mpesa"  # or "card"
    }
    """
    data = request.json
    user_id = data.get("user_id")
    total = data.get("total")
    split_with = data.get("split_with", [])
    method = data.get("method", "mpesa")

    if not user_id or not total:
        return jsonify({"error": "Missing user_id or total"}), 400

    # Create order
    order = Order(user_id=user_id, total=total)
    db.session.add(order)
    db.session.commit()

    # Split the bill
    split_users = [user_id] + split_with
    split_amount = total / len(split_users)
    for uid in split_users:
        split = Split(order_id=order.id, user_id=uid, amount=split_amount)
        db.session.add(split)

    # Create initial payment record for main user
    payment = Payment(order_id=order.id, method=method, amount=total)
    db.session.add(payment)
    db.session.commit()

    return jsonify({
        "order_id": order.id,
        "total": total,
        "split_amount": split_amount,
        "split_with": split_with,
        "payment_id": payment.id,
        "payment_method": method
    }), 201
