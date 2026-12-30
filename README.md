# Company-intelligence agent

**Fit** = a good prospect for AI automation services (repetitive work, manual hiring, growth; strong in-house AI lowers it).

Flow: Google Sheet -> Playwright (home, careers) + news RSS -> Gemini -> citation check and confidence cap -> Postgres -> Sheet.

## Setup
1. Sheet: put `company` and `website` in columns A and B. The app fills C to J in the first tab; do not edit `row_id` (J).
2. Google Cloud: enable the Sheets API, create a service account and JSON key, share the Sheet with its email as Editor.
3. Create a free Neon database and a Gemini API key.
4. On Render, create a Docker web service from this repo with these variables:
   `DATABASE_URL`, `GEMINI_API_KEY`, `GOOGLE_CREDENTIALS_JSON`, `SHEET_ID`, `RUN_TOKEN` (long random string).
5. In GitHub add the secrets `APP_URL` (no trailing slash) and `RUN_TOKEN`.

API: `POST /run` with header `x-token`; `GET /jobs/{row_id}`; `GET /companies/{domain}`.

## Choices
Playwright for JavaScript sites; Neon because data must outlive the container; GitHub cron because the free host sleeps.

## Limits and next steps
No dashboard, instant Sheet trigger, review step or change tracking yet. A finished company is not researched again. DNS rebinding is not fully prevented. Scheduled polling is the pickup method.
