import os, sys, time, json, urllib.request, urllib.parse
from playwright.sync_api import sync_playwright

BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "1936436999")
TARGET_URL = "https://ouo.io/7fQjGb"

def send_tg(text):
    if not BOT_TOKEN:
        print("[TG Log]", text)
        return
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {"chat_id": CHAT_ID, "text": text}
    req = urllib.request.Request(url, data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"})
    try:
        urllib.request.urlopen(req, timeout=15)
        print("[TG] Pesan terkirim ke Tuan Ciro!")
    except Exception as e:
        print("[TG Error]", e)

print(f"🚀 Memulai bypass untuk: {TARGET_URL}")
final_url = None

with sync_playwright() as p:
    browser = p.chromium.launch(
        headless=True,
        args=["--no-sandbox", "--disable-setuid-sandbox", "--disable-dev-shm-usage"]
    )
    context = browser.new_context(
        viewport={"width": 1280, "height": 800},
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    )
    page = context.new_page()

    def handle_response(response):
        global final_url
        u = response.url
        if "ouo.io" not in u and "ouo.press" not in u and "challenges.cloudflare.com" not in u and not u.endswith(".js") and not u.endswith(".css"):
            if response.status in [301, 302, 303, 307, 308]:
                loc = response.headers.get("location")
                if loc and "ouo." not in loc:
                    final_url = loc
                    print(f"🎯 Redirect terpantau: {final_url}")

    page.on("response", handle_response)

    try:
        page.goto(TARGET_URL, wait_until="networkidle", timeout=30000)
    except Exception as e:
        print("Goto notice:", e)

    print(f"Current page URL: {page.url} | Title: {page.title()}")

    # Loop observasi dan interaksi
    for sec in range(25):
        time.sleep(1)
        cur = page.url
        if "ouo.io" not in cur and "ouo.press" not in cur and cur.startswith("http"):
            final_url = cur
            print(f"✓ URL berubah ke tujuan luar: {final_url}")
            break

        # Coba klik tombol "Get Link" atau "I'm a human" jika muncul
        try:
            for selector in [
                "button:has-text('Get Link')",
                "a:has-text('Get Link')",
                "#btn-main",
                "input[value='Get Link']",
                "button:has-text('I\'m a human')",
                "#btn-human",
                "form[action*='go'] input[type='submit']"
            ]:
                btn = page.locator(selector).first
                if btn.is_visible():
                    print(f"Mengklik tombol: {selector}")
                    btn.click()
                    time.sleep(2)
        except Exception:
            pass

    if not final_url:
        # Coba cek apakah ada link keluar di DOM
        links = page.evaluate("""() => {
            return Array.from(document.querySelectorAll('a[href]'))
                .map(a => a.href)
                .filter(h => !h.includes('ouo.') && !h.includes('cloudflare') && h.startsWith('http'));
        }""")
        print("DOM External links:", links)
        if links:
            final_url = links[0]

    browser.close()

if final_url:
    msg = f"🔗 Link Bersih Tuan Ciro:

{final_url}"
else:
    msg = f"⚠️ Bypass OUO: Belum berhasil mendapat URL akhir (halaman terakhir: {page.url if 'page' in locals() else 'unknown'})."

print(msg)
send_tg(msg)
