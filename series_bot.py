import os
import json
from curl_cffi import requests

BASE_URL = "http://foxbleu.org:8789/player_api.php"
USERNAME = os.getenv("XTREAM_USER", "ludovic")
PASSWORD = os.getenv("XTREAM_PASS", "8333")

if __name__ == "__main__":
    print("🔄 محاولة الاتصال عبر محاكي بصمة المتصفح...", flush=True)
    
    params = {
        "username": USERNAME, 
        "password": PASSWORD, 
        "action": "get_series"
    }
    
    try:
        # استخدام impersonate لخداع الـ CDN وجعله يظن أن الطلب صادر من متصفح كروم حقيقي
        response = requests.get(BASE_URL, params=params, impersonate="chrome120", timeout=30)
        
        print(f"📊 كود الاستجابة: {response.status_code}", flush=True)
        if response.status_code == 200:
            print("✅ نجح الاتصال وتم جلب البيانات بنجاح!")
            data = response.json()
            print(f"📦 إجمالي عدد المسلسلات: {len(data)}")
            
            # عرض أول مسلسل للتأكد
            if data:
                print(f"🎬 أول مسلسل: {data[0].get('name')}")
        else:
            print(f"❌ الرد من السيرفر: {response.text[:200]}")
            
    except Exception as e:
        print(f"❌ حدث خطأ: {e}")
