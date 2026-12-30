from html import escape as e

CSS = """body{font-family:system-ui,sans-serif;max-width:760px;margin:auto;padding:16px;line-height:1.5}
article{border:1px solid #8886;border-radius:8px;padding:12px 16px;margin:12px 0}
button{padding:8px 16px;cursor:pointer}:root{color-scheme:light dark}a{overflow-wrap:anywhere}"""

def card(name, v, signals):
    claims = "".join(
        f"<li><b>{e(c['support'])}</b> [{e(', '.join(c['signal_ids']))}] {e(c['text'])}</li>"
        for c in v.get("claims", []))
    sources = "".join(
        f"<li>{e(s['id'])}: " + (f"<a href='{e(s['url'])}' rel='noopener'>{e(s['url'][:70])}</a>"
        if s["ok"] and s["url"].startswith(("https://", "http://")) else "not available")
        + f" (retrieved {e(s['retrieved'][:10])})</li>" for s in signals)
    return (f"<article><h2>{e(name or 'Unnamed')}: {e(v['fit'])}</h2>"
            f"<p>Fit score {v.get('fit_score')} · Confidence {v.get('confidence')} · "
            f"Evidence quality {v.get('evidence_quality')}</p><ul>{claims}</ul>"
            f"<p><b>Follow-up:</b> {e(v.get('follow_up', ''))}</p>"
            f"<details><summary>Sources</summary><ul>{sources}</ul></details></article>")

def render(rows, failed, running, sheet_id):
    cards = "".join(card(*r) for r in rows) or "<p>No verdicts yet.</p>"
    errors = "".join(f"<li>{e(w)}: {e(err or '')} (attempt {n})</li>" for w, err, n in failed)
    return (f"<!doctype html><meta charset='utf-8'><meta name='viewport' content='width=device-width'>"
            f"<title>Company Intelligence</title><style>{CSS}</style><h1>Company Intelligence</h1>"
            f"<p>Fit = a good prospect for AI automation services.</p>"
            f"<p>1. Add a company and website to the <a href='https://docs.google.com/spreadsheets/d/{e(sheet_id)}'>Google Sheet</a>. "
            f"2. Press Run now. 3. Wait a few minutes and refresh.</p>"
            f"<form method='post' action='/run-now'><button>Run now</button> "
            f"{'A run is in progress.' if running else ''}</form>{cards}"
            + (f"<h2>Failed jobs</h2><ul>{errors}</ul>" if errors else ""))
