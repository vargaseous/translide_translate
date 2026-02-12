# pairAI: AI Pair Programming Boilerplate

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A boilerplate for AI-driven coding projects with built-in engineering standards, explainability, and traceability.

## Why This Exists

Working with AI coding assistants across multiple sessions creates a coordination problem: context is lost, decisions go undocumented, and codebases drift from their original design. This boilerplate solves that by providing a structured documentation framework that keeps both human developers and AI assistants aligned — every prompt is logged, every decision is tracked, and every session starts from a shared source of truth.

## Features

- **AI Session Management** — Stateless workflow via [`INSTRUCTIONS.md`](INSTRUCTIONS.md) so any AI model can orient itself and contribute consistently
- **Prompt Logging** — Per-user, append-only prompt logs for merge-safe multi-collaborator traceability ([`log_prompt.py`](log_prompt.py))
- **Documentation Templates** — Ready-to-fill templates for architecture, planning, and progress tracking
- **Version Control Ready** — Git-configured with LF normalization and a clean project structure

## Getting Started

### Prerequisites

- [Git](https://git-scm.com/)
- [Python 3.6+](https://www.python.org/) — required for the prompt logging script (`log_prompt.py`)

**Verify Python is installed and accessible from your terminal:**

```bash
# Unix/macOS
python3 --version

# Windows (PowerShell or CMD)
python --version
```

If `python` is not recognized on Windows, ensure it is added to your `PATH` during installation (check "Add Python to PATH" in the installer), or install via the [Microsoft Store](https://apps.microsoft.com/search?query=python).

### Quick Start

1. **Clone and detach** from the boilerplate history:

   ```bash
   git clone https://github.com/vargaseous/pairAI_boilerplate.git
   cd pairAI_boilerplate
   ```

   To start a fresh project from this template:
   ```bash
   # Unix/macOS
   rm -rf .git

   # Windows (PowerShell)
   Remove-Item -Recurse -Force .git

   # Then initialize your own repo
   git init
   ```

2. **Customize** the project:
   - Edit [`INSTRUCTIONS.md`](INSTRUCTIONS.md) with your project-specific AI guidelines
   - Fill in the templates under `documentation/` with your project details
   - Add your source code

3. **Start an AI session** — point your AI assistant to `INSTRUCTIONS.md` as the first step.

## Project Structure

```
pairAI_boilerplate/
├── documentation/
│   ├── AI_NOTES.md           # Cross-session notes and reflections from AI models
│   ├── ARCHITECTURE.md       # Current system architecture (kept up to date)
│   ├── DETAILED_SETUP.md     # Step-by-step setup guide (template)
│   ├── PLAN.md               # Original design intent + milestone-based plan
│   ├── PROGRESS_TRACKER.md   # Checkbox-based progress tracking
│   └── prompt_logs/          # Per-user prompt logs (merge-safe)
│       └── prompts_<user>.md # Auto-generated per collaborator
├── .gitattributes            # LF normalization
├── .gitignore                # Ignores temp files, caches, IDE config
├── INSTRUCTIONS.md           # AI model workflow and rules
├── LICENSE                   # MIT License
├── log_prompt.py             # Prompt logging utility (stdin/CLI)
└── README.md
```

## How It Works

### For Human Developers

1. Write your project plan in `documentation/PLAN.md`
2. Track progress in `documentation/PROGRESS_TRACKER.md`
3. Point AI assistants to `INSTRUCTIONS.md` at the start of each session
4. Review `documentation/prompt_logs/` and `documentation/AI_NOTES.md` for an audit trail

### For AI Assistants

**Read [`INSTRUCTIONS.md`](INSTRUCTIONS.md) first.** It defines the mandatory workflow: orient, log the prompt, consult the plan, execute, and update progress. All AI sessions must follow this protocol.

## Contributing

Contributions are welcome!

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/your-feature`)
3. Commit your changes (`git commit -m 'Add your feature'`)
4. Push to the branch (`git push origin feature/your-feature`)
5. Open a Pull Request

## License

MIT — see [LICENSE](LICENSE) for details.

## Acknowledgments

- Maintained by [Joshua Vargas](https://joshuavargas.io) ([vargaseous](https://github.com/vargaseous))
- Developed and tested with Gemini, Claude, and Devstral AI systems