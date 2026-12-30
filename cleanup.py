import os
import psycopg

DOMAINS = ["zoho.com", "bluedart.com", "this-site-does-not-exist-12345.com"]

with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
    for d in DOMAINS:
        v = conn.execute("delete from verdicts where domain=%s", (d,)).rowcount
        j = conn.execute("delete from jobs where position(%s in website) > 0", (d,)).rowcount
        print(f"{d}: {v} verdicts, {j} jobs deleted")
