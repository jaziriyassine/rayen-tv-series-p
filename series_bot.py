import os
import json
import requests
import firebase_admin
from firebase_admin import credentials, db

BASE_URL = "http://foxbleu.org:8789/player_api.php"
USERNAME = os.getenv("XTREAM_USER", "ludovic")
PASSWORD = os.getenv("XTREAM_PASS", "8333")
FIREBASE_DATABASE_URL = os.getenv("FIREBASE_DB_URL")
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

def init_firebase():
    if not firebase_admin._apps:
        cred_json = os.getenv("FIREBASE_SERVICE_ACCOUNT")
        cred = credentials.Certificate(json.loads(cred_json))
        firebase_admin.initialize_app(cred, {'databaseURL': FIREBASE_DATABASE_URL})

def send_telegram(title, poster):
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        return
    caption = f"📺 **مسلسل جديد أُضيف!**\n\n📌 **الاسم:** {title}"
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendPhoto"
    data = {"chat_id": TELEGRAM_CHAT_ID, "caption": caption, "parse_mode": "Markdown", "photo": poster}
    try:
        requests.post(url, data=data)
    except:
        pass

if __name__ == "__main__":
    init_firebase()
    print("🔄 جاري جلب المسلسلات...")
    
    headers = {"User-Agent": "okhttp/5.0.0-alpha.2"}
    params = {"username": USERNAME, "password": PASSWORD, "action": "get_series"}
    
    res = requests.get(BASE_URL, params=params, headers=headers, timeout=30)
    if res.status_code == 200:
        series_list = res.json()
        ref = db.reference("series")
        existing = ref.get() or {}
        updates = {}
        new_count = 0
        
        for item in series_list:
            s_id = str(item.get("series_id"))
            title = item.get("name", "Unknown")
            poster = item.get("cover", "")
            
            # جلب تفاصيل الحلقات للمسلسل
            info_params = {"username": USERNAME, "password": PASSWORD, "action": "get_series_info", "series_id": s_id}
            info_res = requests.get(BASE_URL, params=info_params, headers=headers, timeout=15)
            episodes = info_res.json().get("episodes", {}) if info_res.status_code == 200 else {}
            
            updates[s_id] = {
                "title": title, "series_id": s_id, "poster": poster,
                "genre": item.get("genre", ""), "plot": item.get("plot", ""), "episodes": episodes
            }
            
            if s_id not in existing:
                new_count += 1
                send_telegram(title, poster)
                
        if updates:
            ref.update(updates)
            print(f"✅ تم تحديث المسلسلات بنجاح. الجديدة: {new_count}")
