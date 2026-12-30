from datetime import datetime, timezone
from urllib.parse import quote
import xml.etree.ElementTree as ET
import httpx
from playwright.sync_api import sync_playwright
from .logic import is_public

def signal(sid, url, text="", error=""):
    return {"id": sid, "url": url, "ok": bool(text), "text": text[:3000], "error": error,
            "reliability": "medium" if sid == "news" else "high",
            "retrieved": datetime.now(timezone.utc).isoformat()}

def guard(route):
    ok = route.request.resource_type not in ("image", "media", "font") and is_public(route.request.url)
    route.continue_() if ok else route.abort()

def visit(page, sid, url):
    try:
        r = page.goto(url, timeout=30000, wait_until="domcontentloaded")
        if r and r.status >= 400:
            return signal(sid, url, error=f"HTTP {r.status}")
        req = r.request if r else None
        while req:  # redirects skip the route guard, so check every hop
            if not is_public(req.url):
                return signal(sid, url, error="blocked redirect")
            req = req.redirected_from
        page.wait_for_timeout(1500)
        if not is_public(page.url):
            return signal(sid, url, error="blocked address")
        return signal(sid, page.url, page.inner_text("body"))
    except Exception as e:
        return signal(sid, url, error=str(e)[:200])

def browse(url):
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(args=["--disable-dev-shm-usage"])
            page = browser.new_page()
            page.route("**/*", guard)
            home = visit(page, "home", url)
            try:
                link = page.eval_on_selector_all("a[href]", """a => (a.find(x =>
                    /career|jobs|hiring/i.test(x.href + x.innerText)) || {}).href || ''""")
            except Exception:
                link = ""
            careers = visit(page, "careers", link) if link else signal("careers", url, error="no link found")
            browser.close()
            return [home, careers]
    except Exception as e:
        return [signal("home", url, error=str(e)[:200])]

def news(name, domain):
    url = "https://news.google.com/rss/search?q=" + quote(f'"{name}" when:180d')
    try:
        r = httpx.get(url, timeout=20, follow_redirects=True)
        r.raise_for_status()
        items = ET.fromstring(r.content).findall(".//item")[:6]
        text = "\n".join(f'{i.findtext("pubDate")}: {i.findtext("title")}' for i in items)
        return signal("news", url, text, "" if text else "no results")
    except Exception as e:
        return signal("news", url, error=str(e)[:200])
