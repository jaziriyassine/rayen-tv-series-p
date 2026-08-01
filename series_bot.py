import os
import json
from curl_cffi import requests
import firebase_admin
from firebase_admin import credentials, db

# الرابط المباشر الناجح
URL = "http://foxbleu.org:8789/player_api.php?username=ludovic&password=8333&action=get_series"

TELE_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELE_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

def init_firebase():
    """تهيئة اتصال فايربيس باستخدام متغيرات البيئة"""
    if not firebase_admin._apps:
        cred_json = os.getenv("FIREBASE_SERVICE_ACCOUNT")
        db_url = os.getenv("FIREBASE_DB_URL")
        if cred_json and db_url:
            cred_dict = json.loads(cred_json)
            cred = credentials.Certificate(cred_dict)
            firebase_admin.initialize_app(cred, {'databaseURL': db_url})

def send_telegram(text):
    """إرسال إشعار عبر تيليجرام"""
    if TELE_TOKEN and TELE_CHAT_ID:
        url = f"https://api.telegram.org/bot{TELE_TOKEN}/sendMessage"
        payload = {"chat_id": TELE_CHAT_ID, "text": text, "parse_mode": "HTML"}
        try:
            requests.post(url, json=payload, timeout=10)
        except Exception:
            pass

if __name__ == "__main__":
    print("🔄 جاري جلب قائمة المسلسلات من السيرفر...", flush=True)
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "*/*"
    }
    
    try:
        response = requests.get(URL, headers=headers, impersonate="chrome120", timeout=60)
        
        print(f"📊 كود الاستجابة: {response.status_code}", flush=True)
        
        if response.status_code == 200:
            series_list = response.json()
            total_series = len(series_list)
            print(f"✅ تم جلب {total_series} مسلسل بنجاح!")
            
            # 1. حفظ البيانات في Firebase
            print("📦 جاري مزامنة البيانات مع Firebase...", flush=True)
            init_firebase()
            ref = db.reference("series_data")
            # يمكنك رفع القائمة كاملة أو معالجتها
            ref.set({"total": total_series, "items": series_list[:50]} ) # مثال: حفظ أول 50 أو الكل حسب الرغبة
            
            # 2. إرسال إشعار بالنجاح
            msg = f"✅ <b>تم تحديث المسلسلات بنجاح!</b>\n📊 العدد الإجمالي: <code>{total_series}</code> مسلسل."
            send_telegram(msg)
            print("🎉 تمت العملية ومزامنة البوت بنجاح تام!")
            
        else:
            print(f"❌ فشل الجلب، كود الاستجابة: {response.status_code}")
            
    except Exception as e:
        error_msg = f"❌ حدث خطأ في سكريبت المسلسلات: {e}"
        print(error_msg)
        send_telegram(error_msg)
