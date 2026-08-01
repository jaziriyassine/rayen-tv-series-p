import os
import json
import time
from curl_cffi import requests
import firebase_admin
from firebase_admin import credentials, db

BASE_API = "http://foxbleu.org:8789/player_api.php"
USERNAME = "ludovic"
PASSWORD = "8333"

TELE_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELE_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

def init_firebase():
    """تهيئة اتصال فايربيس"""
    if not firebase_admin._apps:
        cred_json = os.getenv("FIREBASE_SERVICE_ACCOUNT")
        db_url = os.getenv("FIREBASE_DB_URL")
        if cred_json and db_url:
            cred_dict = json.loads(cred_json)
            cred = credentials.Certificate(cred_dict)
            firebase_admin.initialize_app(cred, {'databaseURL': db_url})

def send_telegram(text):
    """إرسال إشعار عبر تيليجرام"""
    if TELE_TOKEN and TELE_CHAT_ID:
        url = f"https://api.telegram.org/bot{TELE_TOKEN}/sendMessage"
        payload = {"chat_id": TELE_CHAT_ID, "text": text, "parse_mode": "HTML"}
        try:
            requests.post(url, json=payload, timeout=10)
        except Exception:
            pass

if __name__ == "__main__":
    print("🔄 جاري جلب قائمة المسلسلات الأساسية...", flush=True)
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "*/*"
    }
    
    list_url = f"{BASE_API}?username={USERNAME}&password={PASSWORD}&action=get_series"
    
    try:
        response = requests.get(list_url, headers=headers, impersonate="chrome120", timeout=60)
        
        if response.status_code == 200:
            series_list = response.json()
            total = len(series_list)
            print(f"✅ تم جلب القائمة بنجاح، الإجمالي: {total} مسلسل.")
            
            init_firebase()
            ref = db.reference("series_full_details")
            
            print("🔄 جاري البدء في جلب تفاصيل الحلقات وروابط التشغيل لكل مسلسل...", flush=True)
            
            session = requests.Session()
            success_count = 0
            
            # ملاحظة: لجلب الكل، قم بإزالة التحديد [:20]، ولكن انتبه أن جلب 8000+ مسلسل سيأخذ وقتاً طويلاً.
            # يمكنك تعديل العدد أو تشغيله تدريجياً.
            for index, item in enumerate(series_list[:20], start=1):
                series_id = item.get("series_id")
                series_name = item.get("name")
                
                info_url = f"{BASE_API}?username={USERNAME}&password={PASSWORD}&action=get_series_info&series_id={series_id}"
                
                try:
                    info_res = session.get(info_url, headers=headers, impersonate="chrome120", timeout=30)
                    if info_res.status_code == 200:
                        detail_data = info_res.json()
                        
                        # تخزين البيانات الكاملة (المعلومات + المواسم + الحلقات وروابط التشغيل) في Firebase
                        ref.child(str(series_id)).set(detail_data)
                        success_count += 1
                        print(f"[{index}/{total}] ✅ تم جلب حلقات: {series_name}")
                    else:
                        print(f"[{index}/{total}] ⚠️ فشل جلب تفاصيل: {series_name}")
                except Exception as ex:
                    print(f"[{index}/{total}] ❌ خطأ في مسلسل {series_name}: {ex}")
                
                # مهلة صغيرة لعدم إرهاق السيرفر وحظر الـ IP
                time.sleep(0.3)
                
            print(f"\n🎉 تمت العملية! تم حفظ تفاصيل وحلقات {success_count} مسلسل في Firebase بنجاح.")
            send_telegram(f"✅ <b>تم تحديث وحفظ الحلقات وروابط التشغيل بنجاح!</b>\n📊 العدد المعالج: <code>{success_count}</code> مسلسل.")
            
        else:
            print(f"❌ فشل جلب القائمة الرئيسية، الكود: {response.status_code}")
            
    except Exception as e:
        print(f"❌ حدث خطأ عام: {e}")
