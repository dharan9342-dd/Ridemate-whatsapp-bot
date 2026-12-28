import os
import requests
from flask import Flask, request

app = Flask(__name__)

VERIFY_TOKEN = os.environ.get("VERIFY_TOKEN", "ridemate123")
WHATSAPP_TOKEN = os.environ.get("WHATSAPP_TOKEN", "")
PHONE_NUMBER_ID = os.environ.get("PHONE_NUMBER_ID", "")

users = {}

def send_message(to, text):
    url = f"https://graph.facebook.com/v21.0/{PHONE_NUMBER_ID}/messages"
    headers = {
        "Authorization": f"Bearer {WHATSAPP_TOKEN}",
        "Content-Type": "application/json"
    }
    data = {
        "messaging_product": "whatsapp",
        "to": to,
        "type": "text",
        "text": {"body": text}
    }
    requests.post(url, headers=headers, json=data)

def menu():
    return (
        "Welcome to RIDEMATE\n\n"
        "Enna venum nu number anupunga:\n"
        "1. Bike Taxi\n"
        "2. Other Places Ride\n"
        "3. Food, Parcel & Other Needs"
    )

@app.route("/", methods=["GET"])
def home():
    return "RIDEMATE Bot Running"

@app.route("/webhook", methods=["GET"])
def verify():
    if request.args.get("hub.verify_token") == VERIFY_TOKEN:
        return request.args.get("hub.challenge"), 200
    return "Invalid token", 403

@app.route("/webhook", methods=["POST"])
def webhook():
    data = request.get_json()
    try:
        value = data["entry"][0]["changes"][0]["value"]
        if "messages" not in value:
            return "ok", 200
        msg = value["messages"][0]
        phone = msg["from"]
        text = msg.get("text", {}).get("body", "").strip().lower()
    except Exception:
        return "ok", 200

    step = users.get(phone, "menu")

    if text in ["hi", "hello", "menu", "start"]:
        users[phone] = "menu"
        send_message(phone, menu())
    elif step == "menu" and text == "1":
        users[phone] = "bike_pickup"
        send_message(phone, "Bike Taxi\n\nPickup location anupunga.\nExample: Mettur Bus Stand")
    elif step == "menu" and text == "2":
        users[phone] = "ride_pickup"
        send_message(phone, "Other Places Ride\n\nEnga irundhu enga ponum nu anupunga.\nExample: Mettur to Salem")
    elif step == "menu" and text == "3":
        users[phone] = "need_details"
        send_message(phone, "Food, Parcel & Other Needs\n\nEnna venum, enga deliver pannanum nu anupunga.")
    elif step in ["bike_pickup", "ride_pickup", "need_details"]:
        users[phone] = "menu"
        send_message(phone, "Request kedachiduchu. RIDEMATE team konja nerathula confirm pandrom.\n\nMarubadiyum start panna Hi anupunga.")
    else:
        users[phone] = "menu"
        send_message(phone, menu())

    return "ok", 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
