import os, requests, re, html
from datetime import datetime

GEMINI_KEY = os.environ["GEMINI_API_KEY"]
TELEGRAM_TOKEN = os.environ["TELEGRAM_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]

BAD_WORDS = ["תוכן שיווקי", "מבצע", "מחכים לכם", "is.gd", "סוף שנה", "באתר ובסניפים", "להתחדש", "הזורע", "סלונים", "חדרי שינה"]

def clean(t):
    t = html.unescape(t)
    t = re.sub(r"<[^>]+>", "", t)
    return t.strip()

def get_amit():
    try:
        r = requests.get("https://www.amitsegal.co.il/feed/", timeout=20)
        titles = re.findall(r"<title>(.*?)</title>", r.text)[:7]
        out = []
        for t in titles[1:]:
            t = clean(t)
            if t and len(t) > 10: out.append(f"- {t}")
        return "עמית סגל:\n" + "\n".join(out)
    except Exception as e:
        return f"עמית סגל: שגיאה {e}"

def get_abuali():
    try:
        r = requests.get("https://t.me/s/abualiexpress", timeout=20, headers={"User-Agent":"Mozilla/5.0"})
        texts = re.findall(r'<div class="tgme_widget_message_text[^>]*>(.*?)</div>', r.text, re.DOTALL)
        out = []
        for t in texts[-15:]:
            t = clean(t)[:400]
            if not t: continue
            if any(b in t for b in BAD_WORDS): continue
            if len(t) < 30: continue
            out.append(f"- {t}")
        return "אבו עלי אקספרס:\n" + "\n".join(out[-8:])
    except Exception as e:
        return f"אבו עלי: שגיאה {e}"

text = get_amit() + "\n\n" + get_abuali()

prompt = f"""אתה מסכם חדשות. התעלם לגמרי מפרסומות, מבצעים ושיווק.

תסכם בעברית בלבד, מסודר ככה:

📰 *סיכום חדשות - {datetime.now().strftime('%d/%m')}*

*פוליטיקה:*
- 2-3 משפטים קצרים

*ביטחון / עזה:*
- 2-3 משפטים קצרים

*עוד כותרות:*
- ...

כל משפט בשורה נפרדת, בלי לחזור על אותו דבר, בלי להמציא. אם משהו הוא פרסומת - אל תכניס אותו.

החדשות:
{text[:12000]}"""

url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent?key={GEMINI_KEY}"
res = requests.post(url, json={"contents":[{"parts":[{"text":prompt}]}]}, timeout=60)
data = res.json()
try:
    summary = data["candidates"][0]["content"]["parts"][0]["text"]
except:
    summary = f"שגיאה: {str(data)[:500]}"

turl = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
requests.post(turl, json={"chat_id": CHAT_ID, "text": summary[:4000], "parse_mode": "Markdown"})
print("sent")
