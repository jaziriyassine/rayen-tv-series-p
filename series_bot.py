import os
import json
import requests

BASE_URL = "http://foxbleu.org:8789"
API_URL = f"{BASE_URL}/player_api.php"
USERNAME = os.getenv("XTREAM_USER", "ludovic")
PASSWORD = os.getenv("XTREAM_PASS", "8333")

if __name__ == "__main__":
    print("🔄 محاولة الاتصال بإنشاء جلسة وكوكيز...", flush=True)
    
    # استخدام Session للحفاظ على الكوكيز
    session = requests.Session()
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Linux; Android 15; 23021RAAEG) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36",
        "Accept": "application/json, text/plain, */*"
    }
    
    try:
        # 1. زيارة الصفحة الرئيسية أولاً لتجاوز حماية الـ CDN الكوكيز
        session.get(BASE_URL, headers=headers, timeout=15)
        
        # 2. إرسال طلب الـ API الفعلي
        params = {"username": USERNAME, "password": PASSWORD, "action": "get_series"}
        res = session.get(API_URL, params=params, headers=headers, timeout=30)
        
        print(f"📊 كود الاستجابة: {res.status_code}", flush=True)
        if res.status_code == 200:
            print("✅ نجح الاتصال وتم جلب البيانات بنجاح!")
            print(res.text[:300])
        else:
            print(f"❌ ما زال الـ CDN يرفض الطلب. الرد: {res.text[:200]}")
            
    except Exception as e:
        print(f"❌ حدث خطأ: {e}")
