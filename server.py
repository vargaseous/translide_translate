#!/usr/bin/env python3
"""
TransLide — local translation slide server.

A dependency-free (Python stdlib only) HTTP server that:
  * serves the static single-slide editor frontend, and
  * proxies translation requests to OpenRouter, keeping the API key
    server-side so it is never exposed to the browser.

The API key and model identifier live in ``config.json`` (see
``config.example.json``). This app is intended for offline / local use only.

Run:
    python3 server.py
then open the printed URL in a browser.
"""

import json
import os
import sys
import urllib.request
import urllib.error
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(ROOT, "config.json")

# Static files we are willing to serve, mapped to their content types.
STATIC = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/index.html": ("index.html", "text/html; charset=utf-8"),
    "/static/app.js": ("static/app.js", "application/javascript; charset=utf-8"),
    "/static/style.css": ("static/style.css", "text/css; charset=utf-8"),
}


def load_config():
    """Load config.json fresh on every call so edits take effect without a restart."""
    with open(CONFIG_PATH, "r", encoding="utf-8") as fh:
        return json.load(fh)


def translate(text, source_language, target_language):
    """Call OpenRouter's chat completions API and return the translated text."""
    cfg = load_config()
    orc = cfg["openrouter"]
    api_key = (orc.get("api_key") or "").strip()
    if not api_key or "REPLACE_WITH_YOUR" in api_key:
        raise RuntimeError(
            "No OpenRouter API key configured. Edit config.json and set "
            "openrouter.api_key."
        )

    base_url = orc.get("base_url", "https://openrouter.ai/api/v1").rstrip("/")
    model = orc.get("model", "anthropic/claude-sonnet-4.6")

    system_prompt = (
        "You are a professional translator that translates the text of a "
        "presentation slide. Translate the user's text from {src} into {tgt}.\n"
        "Rules:\n"
        "1. Preserve the Markdown structure EXACTLY: keep all headers (#), "
        "ordered/unordered list markers, bold/italic markers, line breaks and "
        "blank lines as they are.\n"
        "2. Translate ONLY the human-readable text, not the Markdown syntax.\n"
        "3. Do NOT add explanations, notes, or surrounding quotes/code fences. "
        "Output the translated Markdown and nothing else.\n"
        "4. If the text is empty, output nothing."
    ).format(src=source_language, tgt=target_language)

    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": text},
        ],
        "temperature": 0.2,
    }

    req = urllib.request.Request(
        base_url + "/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": "Bearer " + api_key,
            "Content-Type": "application/json",
            # OpenRouter recommends these attribution headers; harmless if absent.
            "HTTP-Referer": "http://localhost/translide",
            "X-Title": "TransLide",
        },
        method="POST",
    )

    with urllib.request.urlopen(req, timeout=60) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    return data["choices"][0]["message"]["content"]


class Handler(BaseHTTPRequestHandler):
    # Quieter logging — one line per request is plenty for a local tool.
    def log_message(self, fmt, *args):
        sys.stderr.write("%s - %s\n" % (self.address_string(), fmt % args))

    def _send_json(self, obj, status=200):
        body = json.dumps(obj).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/api/config":
            # Expose only non-secret config the UI needs to render itself.
            cfg = load_config()
            self._send_json({
                "model": cfg["openrouter"].get("model", ""),
                "defaults": cfg.get("defaults", {}),
            })
            return

        entry = STATIC.get(self.path)
        if not entry:
            self.send_error(404, "Not found")
            return
        rel, ctype = entry
        try:
            with open(os.path.join(ROOT, rel), "rb") as fh:
                body = fh.read()
        except OSError:
            self.send_error(404, "Not found")
            return
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if self.path != "/api/translate":
            self.send_error(404, "Not found")
            return
        try:
            length = int(self.headers.get("Content-Length", 0))
            req = json.loads(self.rfile.read(length).decode("utf-8")) if length else {}
            text = req.get("text", "")
            if not text.strip():
                self._send_json({"translated": ""})
                return
            translated = translate(
                text,
                req.get("source_language", "English"),
                req.get("target_language", "Spanish"),
            )
            self._send_json({"translated": translated})
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", "replace")
            self._send_json({"error": "OpenRouter %s: %s" % (exc.code, detail)}, status=502)
        except Exception as exc:  # noqa: BLE001 — surface any failure to the UI
            self._send_json({"error": str(exc)}, status=500)


def main():
    cfg = load_config()
    host = cfg.get("server", {}).get("host", "127.0.0.1")
    port = int(cfg.get("server", {}).get("port", 8099))
    httpd = ThreadingHTTPServer((host, port), Handler)
    url = "http://%s:%d/" % (host, port)
    print("TransLide running at %s  (model: %s)" % (url, cfg["openrouter"].get("model", "?")))
    print("Press Ctrl+C to stop.")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()
