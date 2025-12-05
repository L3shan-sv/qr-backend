import requests
from requests.auth import HTTPBasicAuth
from base64 import b64encode
from datetime import datetime
from app.config import Config

def get_access_token():
    print("🔑 [MPESA] Requesting OAuth Access Token...")
    url = "https://sandbox.safaricom.co.ke/oauth/v1/generate?grant_type=client_credentials"
    res = requests.get(
        url, 
        auth=HTTPBasicAuth(Config.MPESA_CONSUMER_KEY, Config.MPESA_CONSUMER_SECRET)
    )
    res.raise_for_status()
    token = res.json().get("access_token")
    print(f"✅ [MPESA] Access Token Received: {token}")
    return token

def initiate_stk_push(phone, amount, order_id):
    print(f"📲 [MPESA] Initiating STK Push → Phone: {phone}, Amount: {amount}, Order ID: {order_id}")
    
    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
    password = b64encode(
        (Config.MPESA_SHORTCODE + Config.MPESA_PASSKEY + timestamp).encode()
    ).decode()

    payload = {
        "BusinessShortCode": Config.MPESA_SHORTCODE,
        "Password": password,
        "Timestamp": timestamp,
        "TransactionType": "CustomerPayBillOnline",
        "Amount": amount,
        "PartyA": phone,
        "PartyB": Config.MPESA_SHORTCODE,
        "PhoneNumber": phone,
        "CallBackURL": Config.MPESA_CALLBACK_URL,
        "AccountReference": f"ORDER-{order_id}",
        "TransactionDesc": "Payment"
    }

    print("📦 [MPESA] STK Payload Prepared Successfully")
    
    headers = {"Authorization": f"Bearer {get_access_token()}"}
    url = "https://sandbox.safaricom.co.ke/mpesa/stkpush/v1/processrequest"

    try:
        res = requests.post(url, json=payload, headers=headers)
        res.raise_for_status()
        print("🚀 [MPESA] STK Push Request Sent Successfully")
        print(f"📄 [MPESA] STK Response: {res.json()}")
        return res.json()
    except requests.exceptions.HTTPError as e:
        print(f"❌ [MPESA] STK Push HTTP Error: {e}")
        print(f"📄 [MPESA] Response Text: {e.response.text}")
        return {"error": str(e)}
    except Exception as e:
        print(f"❌ [MPESA] STK Push Unexpected Error: {e}")
        return {"error": str(e)}