import os
from curl_cائف import requests # type: ignore
from curl_cffi import requests

USERNAME = os.getenv("XTREAM_USER", "ludovic")
PASSWORD = os.getenv("XTREAM_PASS", "8333")
BASE_URL = "http://foxbleu.org:8789/player_api.php"

# دمج الرابط في سطر واحد متصل بشكل قاطع
full_url = f"{BASE_URL}?username={USERNAME}&password={PASSWORD}&action=get_series"

if __name__ == "__main__":
    print("🔗 الرابط المباشر:")
    print(full_url)
    print("\n🔄 جاري إرسال الطلب...", flush=True)
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "*/*"
    }
    
    try:
        response = requests.get(full_url, headers=headers, impersonate="chrome120", timeout=30)
        
        print(f"📊 كود الاستجابة: {response.status_code}", flush=True)
        print(f"📄 طول نص الرد: {len(response.text)}")
        
        if response.status_code == 200:
            print("✅ نجح الاتصال وجلب البيانات!")
            print(response.text[:300])
        else:
            print(f"❌ نص الرد: {response.text[:300]}")
            
    except Exception as e:
        print(f"❌ حدث خطأ في الاتصال: {e}")
