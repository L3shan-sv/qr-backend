from app import db
from datetime import datetime

class Payment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey("order.id"), nullable=True)  # now nullable
    method = db.Column(db.String(20), nullable=False)  # mpesa / card
    amount = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), default="PENDING")  # PENDING, PAID, FAILED
    provider_ref = db.Column(db.String(100))
    phone = db.Column(db.String(20))  # new field to track phone number
    created_at = db.Column(db.DateTime, default=datetime.utcnow)