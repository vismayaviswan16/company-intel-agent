from html import escape as e

CSS = """
:root{color-scheme:light dark;--bg:#eef1f4;--card:#fff;--ink:#17222e;--mute:#5b6877;--line:#d5dbe2;
--blue:#2457d6;--fit:#13795b;--no:#b23a48;--review:#96650a}
@media(prefers-color-scheme:dark){:root{--bg:#10161e;--card:#19212c;--ink:#e7edf4;--mute:#9aa7b7;
--line:#2d3947;--blue:#7ea2ff;--fit:#4fc99f;--no:#f08591;--review:#e5b454}}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 system-ui,sans-serif}
main{max-width:780px;margin:auto;padding:32px 16px}
h1,h2{font-family:'Source Serif 4',Georgia,serif;line-height:1.2;margin:0}
h1{font-size:2rem}h2{font-size:1.45rem}a{color:var(--blue);overflow-wrap:anywhere}
.mute{color:var(--mute)}
.bar{display:flex;gap:12px;align-items:center;flex-wrap:wrap;margin:20px 0 28px}
button{font:600 1rem system-ui;background:var(--blue);color:var(--card);border:0;border-radius:6px;padding:10px 22px;cursor:pointer}
button:disabled{opacity:.55;cursor:wait}button:focus-visible{outline:3px solid var(--ink);outline-offset:2px}
article{background:var(--card);border:1px solid var(--line);border-left:6px solid var(--c);border-radius:8px;padding:20px;margin:16px 0}
.fit{--c:var(--fit)}.no{--c:var(--no)}.review{--c:var(--review)}
.head{display:flex;justify-content:space-between;gap:12px;align-items:center;flex-wrap:wrap}
.verdict{color:var(--c);border:2px solid var(--c);border-radius:6px;padding:2px 12px;font-weight:700}
.scores{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:14px;margin:16px 0}
meter{width:100%;height:10px}
ul{list-style:none;padding:0;margin:0}li{border-top:1px solid var(--line);padding:10px 0}
.tag{font-size:.85rem;font-weight:700;color:var(--mute)}
.ask{background:var(--bg);border-radius:6px;padding:12px 14px;margin:12px 0}
summary{cursor:pointer;color:var(--blue)}
"""

def score(label, n):
    n = int(n or 0)
    return f"<div>{label} <b>{n}</b>/100<br><meter min='0' max='100' value='{n}'></meter></div>"

def card(name, v, signals):
    kind = {"Fit": "fit", "Not a fit": "no"}.get(v.get("fit"), "review")
    claims = "".join(
        f"<li><div class='tag'>{e(c['support'])} · from {e(', '.join(c['signal_ids']) or 'no source')}</div>{e(c['text'])}</li>"
        for c in v.get("claims", []))
    sources = "".join(
        f"<li>{e(s['id'])}: " + (f"<a href='{e(s['url'])}' rel='noopener'>{e(s['url'][:70])}</a>"
        if s["ok"] and s["url"].startswith(("https://", "http://")) else "not available")
        + f" <span class='mute'>(retrieved {e(s['retrieved'][:10])})</span></li>" for s in signals)
    return (f"<article class='{kind}'><div class='head'><h2>{e(name or 'Unnamed')}</h2>"
            f"<span class='verdict'>{e(v.get('fit', ''))}</span></div><div class='scores'>"
            + score("Fit score", v.get("fit_score")) + score("Confidence", v.get("confidence"))
            + score("Evidence quality", v.get("evidence_quality"))
            + f"</div><ul>{claims}</ul><div class='ask'><b>Ask them:</b> {e(v.get('follow_up', ''))}</div>"
            f"<details><summary>Sources ({len(signals)})</summary><ul>{sources}</ul></details></article>")

def render(rows, failed, running, sheet_id):
    cards = "".join(card(*r) for r in rows) or "<p>No verdicts yet. Add a company to the Sheet and press Run now.</p>"
    errors = "".join(f"<li>{e(w)}<div class='tag'>{e(err or '')} · attempt {n} of 5</div></li>" for w, err, n in failed)
    refresh = "<meta http-equiv='refresh' content='15'>" if running else ""
    button = "<button disabled>Researching…</button> <span class='mute'>This page refreshes by itself.</span>" \
        if running else "<button>Run now</button>"
    return ("<!doctype html><html lang='en'><meta charset='utf-8'>"
            f"<meta name='viewport' content='width=device-width,initial-scale=1'>{refresh}<title>Company Intelligence</title>"
            "<link rel='stylesheet' href='https://fonts.googleapis.com/css2?family=Source+Serif+4:wght@700&display=swap'>"
            f"<style>{CSS}</style><main><h1>Company Intelligence</h1>"
            "<p class='mute'>Is this company a good prospect for AI automation services?</p>"
            f"<p>Add a company and website to the <a href='https://docs.google.com/spreadsheets/d/{e(sheet_id)}'>Google Sheet</a>, then press Run now.</p>"
            f"<form class='bar' method='post' action='/run-now'>{button}</form>{cards}"
            + (f"<h2>Could not research</h2><ul>{errors}</ul>" if errors else "") + "</main></html>")
