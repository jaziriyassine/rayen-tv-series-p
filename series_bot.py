import os
import json
from curl_cffi import requests

BASE_URL = "http://foxbleu.org:8789"
API_URL = f"{BASE_URL}/player_api.php"
USERNAME = os.getenv("XTREAM_USER", "ludovic")
PASSWORD = os.getenv("XTREAM_PASS", "8333")

if __name__ == "__main__":
    print("🔄 محاولة الاتصال بإنشاء جلسة متصفح وتجاوز الحماية...", flush=True)
    
    session = requests.Session()
    
    headers = {
        "User-Agent": "okhttp/5.0.0-alpha.2",
        "Referer": f"{BASE_URL}/",
        "Accept": "application/json, text/plain, */*"
    }
    
    try:
        # 1. زيارة الصفحة الرئيسية أولاً لجلب الكوكيز
        session.get(BASE_URL, headers=headers, impersonate="chrome120", timeout=15)
        
        # 2. إرسال طلب الـ API
        params = {
            "username": USERNAME, 
            "password": PASSWORD, 
            "action": "get_series"
        }
        
        response = session.get(API_URL, params=params, headers=headers, impersonate="chrome120", timeout=30)
        
        print(f"📊 كود الاستجابة: {response.status_code}", flush=True)
        
        # طباعة الرد الكامل حرفياً لنرى محتواه
        print("\n--- 📄 نص الرد القادم من السيرفر ---")
        print(response.text)
        print("------------------------------------\n")
        
        if response.status_code == 200:
            print("✅ نجح الاتصال وتم جلب البيانات بنجاح!")
        else:
            print("❌ السيرفر رفض الطلب بالرمز أعلاه.")
            
    except Exception as e:
        print(f"❌ حدث خطأ في الاتصال: {e}")
