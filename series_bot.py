import os
from curl_cffi import requests

BASE_URL = "http://foxbleu.org:8789/player_api.php"
USERNAME = os.getenv("XTREAM_USER", "ludovic")
PASSWORD = os.getenv("XTREAM_PASS", "8333")

if __name__ == "__main__":
    print("🔄 جاري الاتصال باستخدام محاكي المتصفح (Chrome 120)...", flush=True)
    
    params = {
        "username": USERNAME, 
        "password": PASSWORD, 
        "action": "get_series"
    }
    
    try:
        # استخدام بصمة متصفح حقيقي لتجاوز حماية الـ CDN/Proxy
        response = requests.get(
            BASE_URL, 
            params=params, 
            impersonate="chrome120", 
            timeout=30
        )
        
        print(f"📊 كود الاستجابة: {response.status_code}", flush=True)
        print(f"📄 طول نص الرد: {len(response.text)}")
        
        if response.status_code == 200:
            print("✅ نجح الاتصال وجلب البيانات بنجاح!")
            print(response.text[:300])
        else:
            print(f"❌ نص الرد: {response.text}")
            
    except Exception as e:
        print(f"❌ حدث خطأ في الاتصال: {e}")
