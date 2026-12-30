import ipaddress, socket
from urllib.parse import urlparse

def normalise(url):
    url = url.strip()
    if "://" not in url:
        url = "https://" + url
    return (urlparse(url).hostname or "").lower().removeprefix("www."), url

def is_public(url):
    p = urlparse(url)
    if p.scheme not in ("http", "https") or not p.hostname:
        return False
    try:
        return all(ipaddress.ip_address(i[4][0]).is_global
                   for i in socket.getaddrinfo(p.hostname, None))
    except (OSError, ValueError):
        return False

def flat(text):
    """Ignore case, spacing and curly punctuation when matching quotes."""
    text = text.translate(str.maketrans("\u2018\u2019\u201c\u201d", "''\"\""))
    return " ".join(text.split()).casefold()

def verify(v, signals):
    """Check each claim's citations; score evidence by distinct origins."""
    good = {s["id"]: s for s in signals if s["ok"]}
    cited = set()
    for c in v.get("claims", []):
        quote = flat(c.get("quote", ""))
        c["signal_ids"] = [i for i in c.get("signal_ids", [])
                           if i in good and len(quote) >= 15 and quote in flat(good[i]["text"])]
        if not c["signal_ids"]:
            c["support"] = "Not established"
        elif c["support"] != "Not established":
            cited.update(c["signal_ids"])
    # home and careers pages share one origin: the company itself
    origins = {"news" if i == "news" else "company" for i in cited}
    quality = [0, 50, 80][len(origins)]
    if quality and len(cited) >= 3:
        quality += 5
    v["evidence_quality"] = quality
    v["fit_score"] = max(0, min(int(v.get("fit_score", 0)), 100))
    v["confidence"] = max(0, min(int(v.get("confidence", 0)), quality))
    if v["confidence"] < 50:
        v["fit"] = "Needs review"
    return v
