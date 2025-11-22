import stripe
from flask import Flask, request
import requests
import os

app = Flask(__name__)

# 从 Render 的环境变量里读取
STRIPE_SECRET = os.getenv("STRIPE_SECRET")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET")
BOT_TOKEN = os.getenv("BOT_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")  # 老板你的Telegram ID

stripe.api_key = STRIPE_SECRET

@app.route("/webhook", methods=["POST"])
def webhook():
    payload = request.data
    sig_header = request.headers.get("Stripe-Signature")

    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, WEBHOOK_SECRET
        )
    except Exception as e:
        print("Signature error:", e)
        return "Invalid signature", 400

    if event["type"] == "checkout.session.completed":
        session = event["data"]["object"]

        amount = session.get("amount_total", 0) / 100
        currency = session.get("currency", "usd").upper()

        message = f"💰 付款成功！\n金额: {amount} {currency}"

        requests.get(
            f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
            params={"chat_id": CHAT_ID, "text": message}
        )

    return "OK", 200

@app.route("/", methods=["GET"])
def home():
    return "Server running!", 200

if name == "__main__":
    app.run(port=5000)
