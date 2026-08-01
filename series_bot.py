import os
import json
import time
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

BASE_URL = "http://foxbleu.org:8789/player_api.php"
USERNAME = os.getenv("XTREAM_USER", "ludovic")
PASSWORD = os.getenv("XTREAM_PASS", "8333")

def create_session():
    session = requests.Session()
    # زيادة وقت الانتظار وتقليل الحساسية لمنع حظر الـ Proxy
    retries = Retry(total=3, backoff_factor=2, status_forcelist=[500, 502, 503, 504, 512])
    session.mount('http://', HTTPAdapter(max_retries=retries))
    session.mount('https://', HTTPAdapter(max_retries=retries))
    return session

if __name__ == "__main__":
    print("🔄 جاري الاتصال بالسيرفر بطريقة مطابقة للتطبيق...", flush=True)
    session = create_session()
    
    # الترويسات الدقيقة المستخرجة من التطبيق الأصلي
    headers = {
        "User-Agent": "okhttp/5.0.0-alpha.2",
        "Host": "foxbleu.org:8789",
        "Connection": "Keep-Alive",
        "Accept-Encoding": "gzip"
    }
    
    params = {
        "username": USERNAME, 
        "password": PASSWORD, 
        "action": "get_series"
    }
    
    try:
        # إضافة مهلة زمنية وتجنب الضغط السريع
        time.sleep(1)
        res = session.get(BASE_URL, params=params, headers=headers, timeout=30)
        
        print(f"📊 كود الاستجابة: {res.status_code}", flush=True)
        if res.status_code == 200:
            print("✅ نجح الاتصال وجلب القائمة!")
            data = res.json()
            print(f"📦 عدد المسلسلات الكلي: {len(data)}")
        else:
            print(f"❌ الرد من السيرفر: {res.text[:300]}")
            
    except Exception as e:
        print(f"❌ حدث خطأ في الاتصال: {e}")
