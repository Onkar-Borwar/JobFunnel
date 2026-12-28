"""WSGI entrypoint for deploying JobFunnel's landing page on Vercel.

JobFunnel itself is a command-line scraper (``funnel``) that relies on long-running
requests and optionally Selenium, which do not fit a serverless function. This app
serves project information and a health check so the deployment has a web entrypoint.
"""

import html
import json

from jobfunnel import __version__

REPO_URL = "https://github.com/Onkar-Borwar/JobFunnel"

PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>JobFunnel</title>
<meta name="description" content="Automated tool for scraping job postings into a single spreadsheet.">
<style>
  :root {{ --bg:#f5f7fa; --fg:#1b2430; --muted:#5b6675; --brand:#1f6feb; --card:#ffffff; }}
  * {{ box-sizing:border-box; }}
  html {{ background:var(--bg); }}
  body {{ margin:0; font-family:system-ui,-apple-system,"Segoe UI",sans-serif; color:var(--fg);
         line-height:1.5; display:flex; justify-content:center; padding:48px 20px; }}
  main {{ max-width:720px; width:100%; display:flex; flex-direction:column; gap:24px; }}
  h1 {{ margin:0; font-size:2.25rem; }}
  .version {{ color:var(--muted); font-size:0.95rem; }}
  section {{ background:var(--card); border:1px solid #dde3ea; border-radius:10px; padding:20px 24px; }}
  h2 {{ margin:0 0 8px; font-size:1.1rem; }}
  pre {{ background:var(--fg); color:var(--bg); padding:14px 16px; border-radius:8px; overflow-x:auto; margin:0; }}
  a {{ color:var(--brand); }}
  p {{ margin:0; }}
</style>
</head>
<body>
<main>
  <header>
    <h1>JobFunnel</h1>
    <p class="version">Version {version}</p>
  </header>
  <section>
    <h2>What it does</h2>
    <p>JobFunnel scrapes job postings from Indeed, Glassdoor and Monster, removes
    duplicates, and collects them into a single CSV you can track over time.</p>
  </section>
  <section>
    <h2>Run it locally</h2>
    <pre><code>pip install git+{repo}.git
funnel load -s settings.yaml</code></pre>
  </section>
  <section>
    <h2>Source</h2>
    <p><a href="{repo}">{repo}</a></p>
  </section>
</main>
</body>
</html>
"""


def app(environ, start_response):
    path = environ.get("PATH_INFO", "/")

    if path in ("/health", "/api/health"):
        body = json.dumps({"status": "ok", "version": __version__}).encode()
        start_response(
            "200 OK",
            [("Content-Type", "application/json"), ("Content-Length", str(len(body)))],
        )
        return [body]

    if path == "/":
        body = PAGE.format(
            version=html.escape(__version__), repo=html.escape(REPO_URL)
        ).encode()
        start_response(
            "200 OK",
            [
                ("Content-Type", "text/html; charset=utf-8"),
                ("Content-Length", str(len(body))),
                ("X-Content-Type-Options", "nosniff"),
                ("Referrer-Policy", "strict-origin-when-cross-origin"),
            ],
        )
        return [body]

    body = b"Not Found"
    start_response(
        "404 Not Found",
        [("Content-Type", "text/plain"), ("Content-Length", str(len(body)))],
    )
    return [body]
