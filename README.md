# TransLide

TransLide is a small, local-first web app for building **one presentation slide
and seeing it side-by-side in two languages**, with **near-real-time LLM
translation** powered by [OpenRouter](https://openrouter.ai/).

The top of the screen is a **split-screen slide view** — *Original* on the left,
*Translated* on the right. Below it sits a Markdown editor with a toolbar
(headings, lists, bold/italic, font size) and source/target language fields.
Translation is debounced (~0.7 s after you stop typing), so the other side
updates almost live as you type; a **Translate** button forces an immediate
refresh.

Editing is **bidirectional**: a toggle switches which language you are editing.
Type in the original to translate into the target, or switch sides and type in
the target to translate back into the original.

## Stack

- **Backend:** `server.py` — a dependency-free Python HTTP server (standard
  library only, **no pip install required**). It serves the static frontend
  and exposes `POST /api/translate`, which reads `config.json` **server-side**
  and proxies the request to OpenRouter's Chat Completions API. The API key
  never reaches the browser.
- **Frontend:** `index.html` + `static/style.css` + `static/app.js` — vanilla
  HTML/CSS/JS with a small built-in Markdown renderer (headers, lists,
  bold/italic). No external libraries, no CDN, works fully offline.

## Requirements

- Python 3.7+ (standard library only — no third-party packages)
- An [OpenRouter](https://openrouter.ai/) API key

## Setup

1. Copy the example config and add your key:

   ```bash
   cp config.example.json config.json
   ```

2. Edit `config.json` and set your OpenRouter API key:

   ```json
   {
     "openrouter": {
       "api_key": "YOUR_OPENROUTER_API_KEY",
       "base_url": "https://openrouter.ai/api/v1",
       "model": "anthropic/claude-sonnet-4.6"
     }
   }
   ```

   `config.json` is listed in `.gitignore`, so your live key is never
   committed to the repository.

## Running

```bash
python3 server.py
```

Then open the printed URL — by default <http://127.0.0.1:8099/> — in a browser
(this serves `index.html` along with the `static/` assets).

Press `Ctrl+C` to stop the server.

## Configuration

All settings live in `config.json` (see `config.example.json` for a
placeholder-filled template):

| Key | Description | Default |
| --- | --- | --- |
| `openrouter.api_key` | Your OpenRouter API key (required for translation) | — |
| `openrouter.base_url` | OpenRouter API base URL | `https://openrouter.ai/api/v1` |
| `openrouter.model` | Model used for translation (any OpenRouter chat model) | `anthropic/claude-sonnet-4.6` |
| `server.host` | Bind address for the local server | `127.0.0.1` |
| `server.port` | Port for the local server | `8099` |
| `defaults.source_language` | Initial "From" language shown in the UI | `English` |
| `defaults.target_language` | Initial "To" language shown in the UI | `Spanish` |

`config.json` is re-read on every request, so you can change the model or
languages without restarting the server.

## How it works

- `server.py` serves `index.html` and the files under `static/`, plus two API
  endpoints:
  - `GET /api/config` — returns only non-secret config (model name and default
    languages) so the UI can render itself.
  - `POST /api/translate` — accepts `{ "text", "source_language",
    "target_language" }` and returns `{ "translated" }`, proxying to OpenRouter
    with a system prompt that instructs the model to preserve the Markdown
    structure exactly and translate only the human-readable text.
- The frontend keeps separate Markdown sources for each side. Editing the
  active side schedules a debounced translation into the other side, so the
  split-screen view stays in sync in both directions.

## Notes

- Intended for **local / offline use**: the server binds to `127.0.0.1` by
  default and the frontend loads no external resources.
- Keep your `config.json` (with the live API key) local — it is git-ignored and
  must never be committed or shared.

## License

[MIT](LICENSE) — Copyright (c) 2026 Joshua Vargas.

---

TransLide was first developed by Joshua Vargas during the World Cities Summit 2026 Young Leaders Summit.
