import requests
from flask import Flask, request
import pandas as pd
import os

PAGE_ACCESS_TOKEN = "توکن_صفحه_اینستاگرام"
VERIFY_TOKEN = "my_secret_123"
CSV_FILE = "products.csv"  # تغییر به CSV

app = Flask(__name__)

@app.route("/")
def home():
    return "🤖 ربات اینستاگرام فعال است!"

@app.route("/webhook", methods=["GET"])
def verify():
    if request.args.get("hub.verify_token") == VERIFY_TOKEN:
        return request.args.get("hub.challenge")
    return "Invalid verification token"

@app.route("/webhook", methods=["POST"])
def webhook():
    data = request.get_json()
    print("📨 دریافت پیام:", data)
    
    try:
        for entry in data["entry"]:
            for messaging in entry["messaging"]:
                sender_id = messaging["sender"]["id"]
                if "message" in messaging:
                    text = messaging["message"].get("text", "").upper()
                    response = get_design_info(text)
                    send_message(sender_id, response)
    except Exception as e:
        print("❌ خطا:", e)
    
    return "ok"

def get_design_info(code):
    try:
        # استفاده از CSV بجای Excel
        df = pd.read_csv(CSV_FILE)
        product = df[df["Code"].str.upper() == code]
        
        if product.empty:
            return "❌ کد طرح پیدا نشد! لطفاً کد صحیح را وارد کنید."
        
        row = product.iloc[0]
        return f"""🎨 اطلاعات طرح درخواستی:

🆔 کد طرح: {row['Code']}
📋 نوع طرح: {row['Type']}  
🎨 تعداد رنگ: {row['ColorsCount']}
💰 قیمت: {row['Price']} تومان

✅ برای خرید پیام بدید"""
    except Exception as e:
        return f"❌ خطا در دریافت اطلاعات: {str(e)}"

def send_message(user_id, text):
    url = f"https://graph.facebook.com/v17.0/me/messages?access_token={PAGE_ACCESS_TOKEN}"
    payload = {
        "recipient": {"id": user_id},
        "message": {"text": text}
    }
    response = requests.post(url, json=payload)
    print("📤 ارسال پاسخ:", response.status_code)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)