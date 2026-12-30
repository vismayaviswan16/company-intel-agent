# Company-Intelligence Agent

Companies go into a Google Sheet. The agent researches each one, judges whether it is a good prospect, stores the evidence and writes the verdict back.

**Live app:** https://company-intel-agent-op5g.onrender.com

## What "fit" means

A company is a **fit** if it is a good prospect for AI automation services.

- Raises fit: repetitive operational work, hiring for manual roles, growth.
- Lowers fit: strong in-house AI, little operational work.

Verdicts are **Fit**, **Needs review** or **Not a fit**.

## Try it

1. Add a company name (column A) and website (column B) to the Google Sheet linked on the app page. Leave row 1 as headings.
2. Press **Run now** (limited to once every 2 minutes), or wait for the schedule.
3. Refresh after a few minutes. The free server sleeps when idle, so the first load can be slow.

## Architecture

```
Google Sheet -> FastAPI -> jobs table -> worker
                                          |- Playwright: home and careers pages
                                          |- Google News RSS: recent headlines
                                          |- Gemini: structured verdict
                                          |- citation checks and confidence cap
                                          '- Postgres -> Sheet and web page
```

- **Triggers:** GitHub Actions calls `POST /run` on a 15-minute cron (GitHub may delay it). The web page has a **Run now** button.
- **Workflows:** `ci.yml` runs tests on every push; `pipeline.yml` starts the pipeline.

## Judgment and grounding

Each claim carries a support status and the IDs of the sources it relies on.

- Citations to missing or failed sources are removed, and the claim is marked **Not established**.
- Company pages count as one origin and news as another. Evidence quality is 50 for one origin and 80 for two, plus 5 when three sources are cited.
- Confidence can never exceed evidence quality. Below 50, the verdict becomes **Needs review**.
- Fit score (how well the company matches) is separate from confidence (how strong the evidence is).

A valid citation does not prove that the source supports the claim. Check important claims by hand.

## Reliability and security

- A failed source does not stop the other sources, and a failed company does not stop the run.
- Jobs have states, expiring leases and up to 5 attempts.
- Each Sheet row gets a `row_id` (column J), so reruns update the same row.
- A company with a saved verdict reuses it instead of being researched again.
- `POST /run` needs a token. Private and local addresses are blocked, and redirects are checked.

## Tool choices

| Tool | Why |
| --- | --- |
| Python, FastAPI | One small service for the page, API and pipeline |
| Playwright | Real browser automation for JavaScript-heavy sites |
| Gemini Flash-Lite | Free tier and schema-based JSON output |
| Neon Postgres | Data outlives the app container |
| Google service account | Authenticated Sheet access without a user login |
| Render, Docker | Free container hosting with a public URL |
| GitHub Actions | Tests on push and a schedule that also wakes the app |

## Setup

1. Create a Google Cloud service account, enable the Sheets API and share your Sheet with the account's email as Editor.
2. Create a Neon database and a Gemini API key.
3. Deploy this repo on Render as a Docker web service with these variables: `DATABASE_URL`, `GEMINI_API_KEY`, `GOOGLE_CREDENTIALS_JSON`, `SHEET_ID`, `RUN_TOKEN`. `GEMINI_MODEL` is optional.
4. Add GitHub Actions secrets `APP_URL` (no trailing slash) and `RUN_TOKEN`.

Never commit keys or the service account file.

## API

| Method and path | Purpose |
| --- | --- |
| `GET /` | Verdicts, evidence and failed jobs |
| `POST /run-now` | Public run button |
| `POST /run` | Start a run (header `x-token`) |
| `GET /jobs/{row_id}` | Job state |
| `GET /companies/{domain}` | Saved verdicts and collected sources |

## Known limits and next steps
- News is matched by company name and may include a different company.
- One worker and one browser at a time, to fit free-tier memory.
- The public Run now button and editable demo Sheet are for evaluation only.
