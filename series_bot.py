import os
import json
import requests
import firebase_admin
from firebase_admin import credentials, db

# ----------------------------------------------------
# إعدادات السيرفر و Firebase و Telegram
# ----------------------------------------------------
BASE_URL = "http://foxbleu.org:8789/player_api.php"
USERNAME = os.getenv("XTREAM_USER", "ludovic")
PASSWORD = os.getenv("XTREAM_PASS", "8333")
FIREBASE_DATABASE_URL = os.getenv("FIREBASE_DB_URL")
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

def init_firebase():
    if not firebase_admin._apps:
        firebase_creds_json = os.getenv("FIREBASE_SERVICE_ACCOUNT")
        if not firebase_creds_json:
            raise ValueError("❌ خطأ: متغير البيئة FIREBASE_SERVICE_ACCOUNT غير موجود أو فارغ تماماً في GitHub Secrets!")
        try:
            cred_dict = json.loads(firebase_creds_json)
        except json.JSONDecodeError as e:
            raise ValueError(f"❌ خطأ: محتوى FIREBASE_SERVICE_ACCOUNT ليس بصيغة JSON صحيحة! التفاصيل: {e}")
            
        cred = credentials.Certificate(cred_dict)
        firebase_admin.initialize_app(cred, {'databaseURL': FIREBASE_DATABASE_URL})

def send_telegram_notification(title, poster_url):
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        return
    caption = f"📺 **مسلسل جديد أُضيف!**\n\n📌 **الاسم:** {title}"
    api_url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendPhoto"
    data = {"chat_id": TELEGRAM_CHAT_ID, "caption": caption, "parse_mode": "Markdown", "photo": poster_url}
    try:
        requests.post(api_url, data=data)
    except:
        pass

def fetch_series_list():
    headers = {"User-Agent": "okhttp/5.0.0-alpha.2"}
    params = {
        "username": USERNAME,
        "password": PASSWORD,
        "action": "get_series"  # جلب قائمة المسلسلات الأساسية
    }
    try:
        response = requests.get(BASE_URL, params=params, headers=headers, timeout=30)
        print(f"📡 Status Code: {response.status_code}")
        print(f"📄 Response Preview: {response.text[:300]}") # طباعة أول 300 حرف لمعرفة محتوى الرد
        
        if response.status_code == 200:
            try:
                data = response.json()
                if isinstance(data, list):
                    return data
                else:
                    print("⚠️ السيرفر لم يرجع قائمة (List)، الرد كان:", data)
                    return []
            except json.JSONDecodeError:
                print("❌ خطأ: رد السيرفر ليس بصيغة JSON صالحة (ربما صفحة حماية أو خطأ 403/500).")
                return []
    except Exception as e:
        print(f"❌ حدث استثناء أثناء الاتصال بالسيرفر: {e}")
    
    return []

def fetch_series_info(series_id):
    headers = {"User-Agent": "okhttp/5.0.0-alpha.2"}
    params = {
        "username": USERNAME,
        "password": PASSWORD,
        "action": "get_series_info",
        "series_id": series_id  # لجلب تفاصيل الحلقات والمواسم للمسلسل الواحد
    }
    try:
        response = requests.get(BASE_URL, params=params, headers=headers, timeout=30)
        if response.status_code == 200:
            return response.json()
    except:
        pass
    return {}

def sync_series_to_firebase():
    init_firebase()
    print("🔄 جاري فحص وجلب قائمة المسلسلات...")
    series_list = fetch_series_list()
    
    if not series_list:
        print("❌ لم يتم العثور على مسلسلات أو حدث خطأ في الاتصال.")
        return

    ref = db.reference("series")
    existing_data = ref.get() or {}
    updates = {}
    new_count = 0

    for item in series_list:
        series_id = str(item.get("series_id"))
        if not series_id:
            continue
            
        title = item.get("name", "Unknown")
        poster = item.get("cover", "")
        
        # جلب تفاصيل الحلقات للمسلسل
        detailed_info = fetch_series_info(series_id)
        episodes_data = detailed_info.get("episodes", {})
        
        series_entry = {
            "title": title,
            "series_id": series_id,
            "poster": poster,
            "genre": item.get("genre", ""),
            "plot": item.get("plot", ""),
            "episodes": episodes_data
        }
        
        updates[series_id] = series_entry
        
        if series_id not in existing_data:
            new_count += 1
            print(f"✨ مسلسل جديد مكتشف: {title}")
            send_telegram_notification(title, poster)

    if updates:
        ref.update(updates)
        print(f"✅ تم تحديث {len(updates)} مسلسل في Firebase بنجاح (المسلسلات الجديدة: {new_count}).")

if __name__ == "__main__":
    sync_series_to_firebase()
