import os

class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-key")

    # --- Database ---
    # Use the instance folder database
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL",
        "sqlite:///instance/database.db"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # ---- M-Pesa Config ----
    MPESA_SHORTCODE = os.environ.get("MPESA_SHORTCODE")
    MPESA_PASSKEY = os.environ.get("MPESA_PASSKEY")
    MPESA_CONSUMER_KEY = os.environ.get("MPESA_CONSUMER_KEY")
    MPESA_CONSUMER_SECRET = os.environ.get("MPESA_CONSUMER_SECRET")
    MPESA_CALLBACK_URL = os.environ.get(
        "MPESA_CALLBACK_URL",
        "https://your-ngrok-url.ngrok.app/mpesa/callback"  # fallback
    )

    # ---- Stripe Config ----
    STRIPE_SECRET = os.environ.get("STRIPE_SECRET")
