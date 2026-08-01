import os
import urllib.parse
from curl_cffi import requests

BASE_URL = "http://foxbleu.org:8789/player_api.php"
USERNAME = os.getenv("XTREAM_USER", "ludovic")
PASSWORD = os.getenv("XTREAM_PASS", "8333")

if __name__ == "__main__":
    params = {
        "username": USERNAME, 
        "password": PASSWORD, 
        "action": "get_series"
    }
    
    # بناء الرابط كاملاً للطباعة والتوضيح
    query_string = urllib.parse.urlencode(params)
    full_url = f"{BASE_URL}?{query_string}"
    
    print(f"🔗 الرابط المستهدف:\n{full_url}\n", flush=True)
    print("🔄 جاري إرسال الطلب المباشر للـ API...", flush=True)
    
    headers = {
        "User-Agent": "Dalvik/2.1.0 (Linux; U; Android 15; 23021RAAEG Build/AQ3A.240829.003)",
        "Host": "foxbleu.org:8789",
        "Connection": "Keep-Alive",
        "Accept-Encoding": "gzip"
    }
    
    try:
        response = requests.get(BASE_URL, params=params, headers=headers, timeout=30)
        
        print(f"📊 كود الاستجابة: {response.status_code}", flush=True)
        print(f"🔗 الرابط الفعلي الذي تمت معالجته: {response.url}", flush=True)
        print(f"📄 طول نص الرد: {len(response.text)}")
        
        if response.status_code == 200:
            print("✅ نجح الاتصال وجلب البيانات!")
            print(response.text[:300])
        else:
            print(f"❌ نص الرد: {response.text}")
            
    except Exception as e:
        print(f"❌ حدث خطأ في الاتصال: {e}")
