import os, requests, feedparser
from datetime import datetime, timedelta
import google.generativeai as genai

GEMINI_KEY = os.environ["GEMINI_API_KEY"]
TELEGRAM_TOKEN = os.environ["TELEGRAM_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]

genai.configure(api_key=GEMINI_KEY)
model = genai.GenerativeModel("gemini-2.0-flash")

def get_news(feed_url, name):
    feed = feedparser.parse(feed_url)
    now = datetime.now()
    items = []
    for e in feed.entries[:20]:
        try:
            pub = datetime(*e.published_parsed[:6])
            if now - pub < timedelta(hours=36):
                items.append(f"- {e.title}\n  {e.link}")
        except: pass
    return f"\n\n=== {name} ===\n" + ("\n".join(items) if items else "אין חדשות חדשות")

feeds = [
    ("https://www.amitsegal.co.il/feed/", "עמית סגל"),
    ("https://t.me/s/abualiexpress", "אבו עלי - דרך RSS"),
]
# אבו עלי מטלגרם - נשתמש בערוץ RSS חלופי
text = ""
text += get_news("https://www.amitsegal.co.il/feed/", "עמית סגל")
# הוספת אבו עלי דרך nitter/rsshub - אם לא עובד, הסיכום יהיה מעמית סגל
text += get_news("https://rsshub.app/telegram/channel/abualiexpress", "אבו עלי אקספרס")

prompt = f"סכם בעברית פשוטה וקצרה את החדשות האלו מהיום, עם כותרות ובולטים. תתחיל ב-סיכום חדשות להיום:\n\n{text[:15000]}"
summary = model.generate_content(prompt).text

url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
requests.post(url, json={"chat_id": CHAT_ID, "text": summary[:4000], "parse_mode": "Markdown"})
print("sent")
