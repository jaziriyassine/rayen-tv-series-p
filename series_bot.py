import os
import json
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
import firebase_admin
from firebase_admin import credentials, db

BASE_URL = "http://foxbleu.org:8789/player_api.php"
USERNAME = os.getenv("XTREAM_USER", "ludovic")
PASSWORD = os.getenv("XTREAM_PASS", "8333")
FIREBASE_DATABASE_URL = os.getenv("FIREBASE_DB_URL")

# إعداد جلسة مع ميزة إعادة المحاولة التلقائية عند فشل الاتصال
def create_session():
    session = requests.Session()
    retries = Retry(total=5, backoff_factor=1, status_forcelist=[500, 502, 503, 504, 512])
    session.mount('http://', HTTPAdapter(max_retries=retries))
    session.mount('https://', HTTPAdapter(max_retries=retries))
    return session

if __name__ == "__main__":
    print("🔄 جاري الاتصال بالسيرفر...", flush=True)
    session = create_session()
    
    headers = {
        "User-Agent": "okhttp/5.0.0-alpha.2",
        "Accept": "application/json"
    }
    params = {"username": USERNAME, "password": PASSWORD, "action": "get_series"}
    
    try:
        res = session.get(BASE_URL, params=params, headers=headers, timeout=30)
        print(f"📊 كود الاستجابة: {res.status_code}", flush=True)
        if res.status_code == 200:
            print("✅ نجح الاتصال وجلب القائمة!")
        else:
            print(f"❌ ما زال السيرفر يرفض الطلب. الرد: {res.text[:200]}")
    except Exception as e:
        print(f"❌ حدث خطأ في الاتصال: {e}")
