import os, requests, re
from datetime import datetime

GEMINI_KEY = os.environ["GEMINI_API_KEY"]
TELEGRAM_TOKEN = os.environ["TELEGRAM_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]

def get_amit():
    try:
        r = requests.get("https://www.amitsegal.co.il/feed/", timeout=20)
        titles = re.findall(r"<title>(.*?)</title>", r.text)[:8]
        return "עמית סגל:\n" + "\n".join([f"- {t}" for t in titles[1:]])
    except Exception as e:
        return f"עמית סגל: שגיאה {e}"

def get_abuali():
    try:
        r = requests.get("https://t.me/s/abualiexpress", timeout=20, headers={"User-Agent":"Mozilla/5.0"})
        texts = re.findall(r'<div class="tgme_widget_message_text[^>]*>(.*?)</div>', r.text, re.DOTALL)
        clean = []
        for t in texts[-8:]:
            t = re.sub(r"<[^>]+>", "", t)
            t = t.strip()[:300]
            if t: clean.append(f"- {t}")
        return "אבו עלי אקספרס:\n" + "\n".join(clean)
    except Exception as e:
        return f"אבו עלי: שגיאה {e}"

text = get_amit() + "\n\n" + get_abuali()
print(text[:1000])

prompt = f"סכם בעברית פשוטה וקצרה את החדשות הבאות, עם כותרת 'סיכום חדשות להיום' ובולטים. אל תמציא פרטים:\n\n{text[:12000]}"
url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={GEMINI_KEY}"
res = requests.post(url, json={"contents":[{"parts":[{"text":prompt}]}]}, timeout=60)
data = res.json()
try:
    summary = data["candidates"][0]["content"]["parts"][0]["text"]
except:
    summary = f"שגיאה מג'מיני: {str(data)[:1000]}\n\nחדשות גולמיות:\n{text[:3000]}"

turl = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
requests.post(turl, json={"chat_id": CHAT_ID, "text": summary[:4000]})
print("sent")
