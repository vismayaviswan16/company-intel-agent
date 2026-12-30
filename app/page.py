
from html import escape as e

CSS = """
:root {
    color-scheme: light;

    --bg: #F3F0E9;
    --card: #FAF8F3;
    --surface: #EAE6DE;

    --ink: #343B43;
    --mute: #85847D;
    --line: #DED9CF;

    --blue: #667D88;
    --blue-hover: #536B76;

    --score: #82969A;

    --fit: #527B65;
    --no: #A16D69;
    --review: #927A4F;

    --fit-bg: #E5EDE5;
    --no-bg: #F1E6E2;
    --review-bg: #F0EADD;
}

* {
    box-sizing: border-box;
}

html {
    background: var(--bg);
}

body {
    margin: 0;
    background: var(--bg);
    color: var(--ink);
    font: 15px/1.65 Inter, system-ui, sans-serif;
    -webkit-font-smoothing: antialiased;
}

main {
    max-width: 850px;
    margin: auto;
    padding: 52px 22px;
}

h1, h2 {
    font-family: Inter, system-ui, sans-serif;
    line-height: 1.25;
    letter-spacing: -0.035em;
    margin: 0;
}

h1 {
    font-size: 2.3rem;
    font-weight: 650;
    letter-spacing: -0.055em;
    color: var(--ink);
}

h2 {
    font-size: 1.25rem;
    font-weight: 600;
    color: var(--ink);
}

/* Company names */
.head h2 {
    color: #343B43 !important;
    font-weight: 650;
}

a {
    color: var(--blue);
    text-decoration: none;
    overflow-wrap: anywhere;
    font-weight: 600;
}

a:hover {
    color: var(--blue-hover);
    text-decoration: underline;
}

.mute {
    color: var(--mute);
}

.bar {
    display: flex;
    gap: 14px;
    align-items: center;
    flex-wrap: wrap;
    margin: 26px 0 34px;
}

button {
    font: 600 14px Inter, system-ui, sans-serif;
    background: var(--blue);
    color: #FFFFFF;
    border: 1px solid var(--blue);
    border-radius: 6px;
    padding: 11px 22px;
    cursor: pointer;
    transition: background .2s, transform .2s;
}

button:hover:not(:disabled) {
    background: var(--blue-hover);
    border-color: var(--blue-hover);
    transform: translateY(-1px);
}

button:disabled {
    opacity: .5;
    cursor: wait;
}

button:focus-visible {
    outline: 2px solid var(--blue);
    outline-offset: 4px;
}

article {
    background: var(--card);
    border: 1px solid var(--line);
    border-left: 3px solid var(--c);
    border-radius: 9px;
    padding: 24px;
    margin: 18px 0;
    box-shadow: 0 2px 8px rgba(52, 59, 67, 0.035);
    transition: border-color .2s;
}

article:hover {
    border-color: #C9C3B8;
    border-left-color: var(--c);
}

.fit {
    --c: var(--fit);
    --status-bg: var(--fit-bg);
}

.no {
    --c: var(--no);
    --status-bg: var(--no-bg);
}

.review {
    --c: var(--review);
    --status-bg: var(--review-bg);
}

.head {
    display: flex;
    justify-content: space-between;
    gap: 14px;
    align-items: center;
    flex-wrap: wrap;
}

.verdict {
    color: var(--c);
    background: var(--status-bg);
    border: 1px solid transparent;
    border-radius: 5px;
    padding: 4px 12px;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: .04em;
}

.scores {
    display: grid;
    grid-template-columns: repeat(
        auto-fit, minmax(170px, 1fr)
    );
    gap: 18px;
    margin: 24px 0;
    padding: 18px 0;
    border-top: 1px solid var(--line);
    border-bottom: 1px solid var(--line);
}

.scores > div {
    color: var(--mute);
    font-size: 13px;
}

.scores b {
    color: var(--ink);
    font-size: 20px;
    margin-left: 5px;
}

meter {
    width: 100%;
    height: 7px;
    margin-top: 8px;
    accent-color: var(--score);
}

.fit meter {
    accent-color: var(--fit);
}

.no meter {
    accent-color: var(--no);
}

.review meter {
    accent-color: var(--review);
}

ul {
    list-style: none;
    padding: 0;
    margin: 0;
}

li {
    border-top: 1px solid var(--line);
    padding: 13px 0;
    overflow-wrap: anywhere;
    color: var(--ink);
}

.tag {
    font-size: 11px;
    font-weight: 700;
    letter-spacing: .07em;
    text-transform: uppercase;
    color: var(--mute);
    margin-bottom: 5px;
}

.ask {
    background: var(--surface);
    border: 1px solid var(--line);
    border-radius: 6px;
    padding: 15px 17px;
    margin: 18px 0;
    font-size: 14px;
    color: var(--ink);
}

.ask b {
    color: var(--blue);
}

details {
    border-top: 1px solid var(--line);
    padding-top: 15px;
    font-size: 13px;
    color: var(--ink);
}

summary {
    cursor: pointer;
    color: var(--blue);
    font-weight: 600;
}

summary:hover {
    color: var(--blue-hover);
}

@media (max-width: 600px) {
    main {
        padding: 32px 16px;
    }

    h1 {
        font-size: 1.85rem;
    }

    article {
        padding: 18px;
    }

    .scores {
        grid-template-columns: 1fr;
        gap: 12px;
    }
}
"""


def score(label, n):
    n = max(0, min(100, int(n or 0)))

    return (
        f"<div>"
        f"{e(label)} <b>{n}</b>/100"
        f"<br>"
        f"<meter min='0' max='100' value='{n}'></meter>"
        f"</div>"
    )


def card(name, v, signals):

    kind = {
        "Fit": "fit",
        "Not a fit": "no"
    }.get(v.get("fit"), "review")

        claims = "".join(
        f"<li><div class='tag'>{e(c['support'])} · from {e(', '.join(c['signal_ids']) or 'no source')}</div>{e(c['text'])}"
        f"<div class='mute'>Quote: “{e(c.get('quote', ''))}”"
        f"{'' if c['signal_ids'] else ' (unverified)'}</div></li>"
        for c in v.get("claims", []))

    sources = "".join(
        f"<li>"
        f"{e(s.get('id', 'Unknown'))}: "
        + (
            f"<a href='{e(s.get('url', ''))}' "
            f"target='_blank' rel='noopener noreferrer'>"
            f"{e(s.get('url', '')[:70])}"
            f"</a>"
            if s.get("ok")
            and s.get("url", "").startswith(("https://", "http://"))
            else "not available"
        )
        + f" <span class='mute'>"
        f"(retrieved {e(s.get('retrieved', '')[:10])})"
        f"</span></li>"
        for s in signals
    )

    return (
        f"<article class='{kind}'>"

        f"<div class='head'>"
        f"<h2>{e(name or 'Unnamed')}</h2>"
        f"<span class='verdict'>"
        f"{e(v.get('fit', 'Review'))}"
        f"</span>"
        f"</div>"

        f"<div class='scores'>"

        + score("Fit score", v.get("fit_score"))
        + score("Confidence", v.get("confidence"))
        + score("Evidence quality", v.get("evidence_quality"))

        + f"</div>"

        f"<ul>{claims}</ul>"

        f"<div class='ask'>"
        f"<b>Ask them:</b> "
        f"{e(v.get('follow_up', ''))}"
        f"</div>"

        f"<details>"
        f"<summary>Sources ({len(signals)})</summary>"
        f"<ul>{sources}</ul>"
        f"</details>"

        f"</article>"
    )


def render(rows, failed, running, sheet_id):

    cards = "".join(
        card(*r) for r in rows
    ) or (
        "<p class='mute'>"
        "No verdicts yet. Add a company to the Sheet "
        "and press Run now."
        "</p>"
    )

    errors = "".join(
        f"<li>"
        f"{e(w)}"
        f"<div class='tag'>"
        f"{e(err or '')} · attempt {n} of 5"
        f"</div>"
        f"</li>"
        for w, err, n in failed
    )

    refresh = (
        "<meta http-equiv='refresh' content='15'>"
        if running else ""
    )

    button = (
        "<button disabled>Researching…</button>"
        "<span class='mute'>"
        "This page refreshes by itself."
        "</span>"
        if running
        else
        "<button type='submit'>Run now</button>"
    )

    return (
        "<!doctype html>"
        "<html lang='en'>"
        "<head>"
        "<meta charset='utf-8'>"

        f"<meta name='viewport' "
        f"content='width=device-width,initial-scale=1'>"

        f"{refresh}"

        "<title>Company Intelligence</title>"

        "<link rel='preconnect' href='https://fonts.googleapis.com'>"
        "<link rel='preconnect' href='https://fonts.gstatic.com' "
        "crossorigin>"

        "<link href='https://fonts.googleapis.com/css2?"
        "family=Inter:wght@400;500;600;700&display=swap' "
        "rel='stylesheet'>"

        f"<style>{CSS}</style>"
        "</head>"

        "<body>"
        "<main>"

        "<h1>Company Intelligence</h1>"

        "<p class='mute'>"
        "Is this company a good prospect for AI automation services?"
        "</p>"

        f"<p>"
        f"Add a company and website to the "
        f"<a href='https://docs.google.com/spreadsheets/d/"
        f"{e(sheet_id)}' target='_blank' rel='noopener'>"
        f"Google Sheet</a>, then press Run now."
        f"</p>"

        f"<form class='bar' method='post' action='/run-now'>"
        f"{button}"
        f"</form>"

        f"{cards}"

        + (
            f"<section>"
            f"<h2>Could not research</h2>"
            f"<ul>{errors}</ul>"
            f"</section>"
            if errors else ""
        )

        + "</main>"
        "</body>"
        "</html>"
    )
