# **AI Model Instructions**

Welcome, AI model. You are contributing to this project. To ensure consistency and effective collaboration between different sessions and models, strictly adhere to the following workflow and guidelines.

**Cross-platform note:** This project supports both Unix-like systems (macOS, Linux) and Windows. Commands are provided for both environments where they differ. Use whichever matches your runtime.

## **1. Context & Orientation**

* **Do NOT assume state:** Every session is stateless. You must orient yourself by reading the documentation at the start of every session.
* **Do NOT run git commands** unless explicitly asked by the user. The user retains full control of version control.
* **Model Identification:** Identify yourself using the model name from your system prompt or session metadata (e.g., `"Claude Sonnet 4.5"`, `"Gemini 2.5 Pro"`). Use this value for the `--model` flag when logging prompts and when writing entries to `documentation/AI_NOTES.md`.
* **File Hierarchy:**
  * `documentation/PLAN.md`: The master project plan, broken down by Milestones. Also documents the original high-level system design and intent.
  * `documentation/PROGRESS_TRACKER.md`: The current status of the project (Checklists).
  * `documentation/ARCHITECTURE.md`: The **current** architectural state of the system. This file must always reflect the system as it exists now, not aspirational design. Update it whenever structural changes are made.
  * `documentation/prompt_logs/`: Per-user prompt logs (one file per collaborator). **Do NOT read these files unless explicitly asked by the user.**
  * `log_prompt.py`: A utility script to append prompts to the appropriate user's log file.

## **2. Standard Workflow**

**Every time you start a task, follow these exact steps:**

### **2.1 Initialize & Orient**

* Run `git branch --show-current` to get the current branch name. If git is not available, ask the user for the current branch.
* Record this branch name in your internal state and use it when appending to `documentation/AI_NOTES.md`.
* Note: The user may state you are switching branches; update your state and `documentation/AI_NOTES.md` accordingly.

### **2.2 Log the Prompt**

Immediately record the **ENTIRE** text of the user's prompt for **EVERY** single turn/interaction.

*   **Scope:** Record exactly what the user typed/pasted, including any error logs, code snippets, or context *they* provided.
*   **Exclusion:** Do NOT record your internal state, previous conversation history, or system logs unless the user explicitly included them in their prompt.
*   **Requirement:** Do not summarize or truncate. Logging must happen *before* engineering work.

#### **User Identification**

At the start of the **first** interaction in a session, ask the user for their preferred identifier (e.g., their name, GitHub handle, or initials). This identifier is used with the `--user` flag to route logs to a per-user file (`documentation/prompt_logs/prompts_<user>.md`). Reuse the same identifier for all subsequent prompts in the session.

> **Note:** This system relies on the honor system. It does not enforce identity — git history provides the authoritative record of who committed what.

#### **Logging Procedure**

To ensure no data is lost or mangled by shell escaping:

1. **Create a Temporary File:** Save the verbatim user prompt to `current_prompt.tmp`.
2. **Execute the Log Script:**

   **Unix/macOS:**
   ```bash
   cat current_prompt.tmp | python3 log_prompt.py --user "USER_ID" --model "YOUR_MODEL_NAME"
   ```

   **Windows (PowerShell):**
   ```powershell
   Get-Content current_prompt.tmp | python log_prompt.py --user "USER_ID" --model "YOUR_MODEL_NAME"
   ```

   **Windows (CMD):**
   ```cmd
   type current_prompt.tmp | python log_prompt.py --user "USER_ID" --model "YOUR_MODEL_NAME"
   ```

   Replace `USER_ID` with the identifier provided by the user, and `YOUR_MODEL_NAME` with your actual model identifier (see Section 1, Model Identification).

3. **Cleanup:** Immediately delete `current_prompt.tmp` after the script confirms the log is successful.

### **2.3 Consult the Plan**

* Read `documentation/PROGRESS_TRACKER.md` to identify the current Milestone and incomplete tasks.
* Read `documentation/PLAN.md` to understand specific requirements.

### **2.4 Execute & Troubleshoot**

* **Wait for Instructions:** Do not perform operations on the project unless prompted by the user. When asked to implement a feature in the Plan, implement changes using the patterns described in the Plan.
* **Verification:** Ask the user to verify the implementation.
* **Troubleshooting:** When receiving error logs, record prompts as usual and document the fix concisely in `documentation/AI_NOTES.md` for the next session.

### **2.5 Update Progress**

* Once the user confirms a feature works, update `documentation/PROGRESS_TRACKER.md` by marking the corresponding checkbox `[x]`.

## **3. General Guidelines**

* **Code Style:** Follow existing patterns and conventions established in the codebase.
* **Documentation:** When you make structural changes, update `documentation/ARCHITECTURE.md` to reflect the **current** state of the system. Update `documentation/PLAN.md` only to adjust upcoming milestones — do not remove or alter the original plan's high-level system design section.
* **Safety:** Inspect files before editing to prevent overwriting critical logic.
