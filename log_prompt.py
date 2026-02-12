import argparse
import datetime
import os
import re
import sys

# Resolve paths relative to this script's location, not the working directory.
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_DIR = os.path.join(SCRIPT_DIR, "documentation", "prompt_logs")

def sanitize_identifier(user_id):
    """Sanitize user identifier into a safe filename component.

    Allows alphanumeric characters, hyphens, and underscores.
    Converts spaces to underscores and strips everything else.
    """
    sanitized = user_id.strip().replace(" ", "_")
    sanitized = re.sub(r'[^a-zA-Z0-9_\-]', '', sanitized)
    if not sanitized:
        sanitized = "unknown"
    return sanitized.lower()

def get_log_file(user_id):
    """Return the log file path for a given user identifier."""
    safe_name = sanitize_identifier(user_id)
    return os.path.join(LOG_DIR, f"prompts_{safe_name}.md")

def log_prompt(user_id, model_name, prompt_text):
    """Appends the user prompt and metadata to the user's log file."""

    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_file = get_log_file(user_id)

    # Ensure the prompt_logs directory exists
    os.makedirs(LOG_DIR, exist_ok=True)

    # Initialize file with header if it doesn't exist
    if not os.path.exists(log_file):
        with open(log_file, "w", encoding="utf-8") as f:
            f.write(f"# Prompt Log — {user_id}\n\n"
                    f"This file contains a history of prompts from **{user_id}**.\n\n")

    # Prefix every line with '> ' so multiline prompts render as a full blockquote
    blockquoted = "\n".join(f"> {line}" for line in prompt_text.splitlines())

    entry = f"""
## Entry: {timestamp}
**Model:** {model_name}

**User Prompt:**
{blockquoted}

---
"""

    with open(log_file, "a", encoding="utf-8") as f:
        f.write(entry)

    print(f"Successfully logged prompt to {log_file}")

def main():
    parser = argparse.ArgumentParser(description="Log user prompts to a per-user markdown file.")
    parser.add_argument("--user", type=str, required=True,
                        help="User identifier (e.g., name, handle, or initials). "
                             "Used to route logs to documentation/prompt_logs/prompts_<user>.md.")
    parser.add_argument("--model", type=str, default="Unknown AI Model",
                        help="The name of the AI model used.")
    parser.add_argument("prompt", nargs="?",
                        help="The prompt text. If not provided, reads from stdin.")

    args = parser.parse_args()

    prompt_text = args.prompt

    # If no argument provided, try reading from stdin (useful for long/multiline prompts)
    if not prompt_text:
        if not sys.stdin.isatty():
            prompt_text = sys.stdin.read().strip()
        else:
            print("Error: No prompt provided. Please provide prompt as an argument or via stdin.")
            sys.exit(1)

    log_prompt(args.user, args.model, prompt_text)

if __name__ == "__main__":
    main()
