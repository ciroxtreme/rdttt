import re, json, time, os, urllib.request, urllib.parse
from playwright.sync_api import sync_playwright

BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "1936436999")
TARGET_URL = "https://ouo.io/7fQjGb"

def send_tg(text):
    print("[TG Log]", text)
    if not BOT_TOKEN:
        return
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {"chat_id": CHAT_ID, "text": text}
    req = urllib.request.Request(url, data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"})
    try:
        urllib.request.urlopen(req, timeout=15)
        print("[TG] Sukses terkirim!")
    except Exception as e:
        print("[TG Error]", e)

print("Memulai Playwright dengan Camoufox / Stealth...")
final_destination = None

with sync_playwright() as p:
    browser = p.chromium.launch(
        headless=True,
        args=[
            "--no-sandbox",
            "--disable-setuid-sandbox",
            "--disable-dev-shm-usage",
            "--disable-blink-features=AutomationControlled"
        ]
    )
    context = browser.new_context(
        viewport={"width": 1280, "height": 800},
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    )
    # Anti-bot stealth init script
    context.add_init_script("""
        Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
        window.chrome = { runtime: {} };
    """)
    page = context.new_page()

    def on_resp(res):
        global final_destination
        loc = res.headers.get("location")
        if loc and "ouo." not in loc:
            final_destination = loc
            print(f"🔥 REDIRECT DETECTED: {loc}")

    page.on("response", on_resp)

    try:
        page.goto(TARGET_URL, wait_until="commit", timeout=25000)
    except Exception as e:
        print("goto err:", e)

    # Tunggu challenge selesai otomatis oleh Cloudflare
    for s in range(40):
        time.sleep(1)
        cur = page.url
        title = page.title()
        if "ouo.io" not in cur and "ouo.press" not in cur and cur.startswith("http"):
            final_destination = cur
            break
        
        # Cek jika Cloudflare sudah tembus dan form muncul
        if "Just a moment" not in title:
            print(f"[{s}s] CF Tembus! Title: {title} | URL: {cur}")
            # Coba cari tombol get link atau form submit
            try:
                for sel in ["#btn-main", "button", "input[type='submit']", "a:has-text('Get Link')"]:
                    btn = page.locator(sel).first
                    if btn.is_visible():
                        print(f"Clicking {sel}...")
                        btn.click()
                        time.sleep(2)
            except Exception:
                pass
        else:
            if s % 5 == 0:
                print(f"[{s}s] Waiting CF challenge... Title: {title}")

    if not final_destination:
        # Cek href luar di halaman
        links = page.evaluate("""() => {
            return Array.from(document.querySelectorAll('a[href]'))
                .map(a => a.href)
                .filter(h => !h.includes('ouo.') && !h.includes('cloudflare') && h.startsWith('http'));
        }""")
        if links:
            final_destination = links[0]

    browser.close()

if final_destination:
    msg = f"🎉 LINK BERHASIL DIBUKA!\n\nLink tujuan asli:\n{final_destination}"
else:
    msg = "⚠️ Gagal mengekstrak link tujuan dari ouo.io."

send_tg(msg)
