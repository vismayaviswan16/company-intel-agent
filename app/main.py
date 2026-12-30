import json, os, secrets, threading, uuid
import gspread, psycopg
from fastapi import FastAPI, Header, HTTPException
from .logic import normalise, is_public, verify
from .signals import browse, news
from .judge import judge
import time
from .page import render
from fastapi.responses import HTMLResponse, RedirectResponse

lock = threading.Lock()
class SiteUnreachable(Exception):
    pass
HEAD = ["company", "website", "status", "fit", "fit_score", "confidence",
        "evidence_quality", "claims", "follow_up", "row_id"]
SCHEMA = """
create table if not exists verdicts(id serial primary key, domain text, name text,
  signals jsonb, verdict jsonb, created timestamptz default now());
create table if not exists jobs(row_id text primary key, sheet_id text, tab_id text,
  name text, website text, state text default 'pending', attempts int default 0,
  lease_until timestamptz default now(), error text);
"""

def db():
    return psycopg.connect(os.environ["DATABASE_URL"])

def sheet():
    creds = json.loads(os.environ["GOOGLE_CREDENTIALS_JSON"])
    return gspread.service_account_from_dict(creds).open_by_key(os.environ["SHEET_ID"]).sheet1

def write(ws, row_id, values):
    # match on row_id, so sorting or duplicate companies cannot misdirect a write
    for n, row in enumerate(ws.get_all_values()[1:], start=2):
        if len(row) > 9 and row[9] == row_id:
            ws.update(values=[values], range_name=f"C{n}", value_input_option="RAW")

def enqueue():
    ws, seen, ids = sheet(), set(), []
    ws.update(values=[HEAD], range_name="A1")
    with db() as c:
        c.execute(SCHEMA)
        for n, r in enumerate(ws.get_all_values()[1:], start=2):
            r = (r + [""] * 10)[:10]
            website, row_id = r[1].strip(), r[9]
            if not website:
                continue
            if not row_id or row_id in seen:  # new or copy-pasted row
                row_id = uuid.uuid4().hex[:12]
                ws.update(values=[[row_id]], range_name=f"J{n}")
            seen.add(row_id)
            ids.append(row_id)
            c.execute("""insert into jobs(row_id,sheet_id,tab_id,name,website) values(%s,%s,%s,%s,%s)
                on conflict(row_id) do update set name=excluded.name, website=excluded.website,
                state='pending', attempts=0, lease_until=now()
                where jobs.website <> excluded.website""",
                (row_id, os.environ["SHEET_ID"], str(ws.id), r[0], website))
    return ids

def state(row_id, value, error=None, wait=600):
    # lease_until doubles as the crash-recovery timeout and the retry delay
    with db() as c:
        c.execute("""update jobs set state=%s, error=%s,
            lease_until=now()+make_interval(secs=>%s) where row_id=%s""", (value, error, wait, row_id))

def claim():
    with db() as c:
        return c.execute("""update jobs set state='researching', attempts=attempts+1,
            lease_until=now()+interval '10 minutes'
            where row_id = (select row_id from jobs where sheet_id=%s and state<>'completed'
              and attempts<5 and (state='pending' or lease_until<now())
              limit 1 for update skip locked)
            returning row_id,name,website,attempts""", (os.environ["SHEET_ID"],)).fetchone()

def process(ws, row_id, name, website):
    domain, url = normalise(website)
    if not is_public(url):
        raise ValueError("website is unreachable or not public")
    with db() as c:
        old = c.execute("select verdict from verdicts where domain=%s order by id desc limit 1",
                        (domain,)).fetchone()
    if old:
        v = old[0]
    else:
        signals = browse(url)
        if not signals[0]["ok"]:  # raise, so the job retries and nothing is saved
            raise SiteUnreachable(signals[0]["error"])
        signals.append(news(name or domain, domain))
        state(row_id, "evaluating")
        v = verify(judge(name or domain, signals), signals)
        with db() as c:
            c.execute("insert into verdicts(domain,name,signals,verdict) values(%s,%s,%s,%s)",
                      (domain, name, json.dumps(signals), json.dumps(v)))
        claims = "\n".join(f'{x["support"]} {x["signal_ids"]}: {x["text"]} | quote: "{x.get("quote", "")}"' for x in v["claims"])
    write(ws, row_id, ["done", v["fit"], v["fit_score"], v["confidence"],
                       v["evidence_quality"], claims, v["follow_up"]])
    state(row_id, "completed")

def work():
    if not lock.acquire(blocking=False):
        return
    try:
        ws = sheet()
        while job := claim():
            row_id, name, website, attempts = job
            try:
                process(ws, row_id, name, website)
            except Exception as e:
                print(f"{website}: {type(e).__name__}: {e}")
                state(row_id, "failed", type(e).__name__, 300 * 2 ** attempts)
                try:
                    write(ws, row_id, ["error", "", "", "", "", f"{type(e).__name__} (attempt {attempts}/5)"])
                except Exception as e2:
                    print(e2)
    finally:
        lock.release()

app = FastAPI(title="Company Intelligence Agent")

@app.get("/", response_class=HTMLResponse)
def home():
    with db() as c:
        c.execute(SCHEMA)
        rows = c.execute("""select name,verdict,signals from (select distinct on (domain) *
            from verdicts order by domain, id desc) t order by id desc limit 50""").fetchall()
        failed = c.execute("select website,error,attempts from jobs where state='failed' limit 20").fetchall()
    return render(rows, failed, lock.locked(), os.getenv("SHEET_ID", ""))

last_click = 0.0

@app.post("/run-now")
def run_now():
    global last_click
    if time.time() - last_click > 120:  # public button, so limit how often it runs
        last_click = time.time()
        enqueue()
        threading.Thread(target=work, daemon=True).start()
    return RedirectResponse("/", status_code=303)

@app.post("/run", status_code=202)
def trigger(x_token: str = Header("")):
    token = os.getenv("RUN_TOKEN", "")
    if not token or not secrets.compare_digest(x_token.encode(), token.encode()):
        raise HTTPException(401)
    ids = enqueue()
    threading.Thread(target=work, daemon=True).start()
    return {"job_ids": ids}

@app.get("/jobs/{row_id}")
def job(row_id: str):
    with db() as c:
        r = c.execute("select state,attempts,error from jobs where row_id=%s", (row_id,)).fetchone()
    if not r:
        raise HTTPException(404)
    return dict(zip(("state", "attempts", "error"), r))

@app.get("/companies/{domain}")
def company(domain: str):
    with db() as c:
        rows = c.execute("select name,verdict,signals,created from verdicts where domain=%s order by id desc",
                         (domain,)).fetchall()
    if not rows:
        raise HTTPException(404)
    return [dict(zip(("name", "verdict", "signals", "created"), r)) for r in rows]
