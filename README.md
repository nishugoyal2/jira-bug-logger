# Jira Bug Logger Agent

Claude-powered agent that logs bugs/defects in Jira with all required sections automatically formatted.

---

## Project Structure

```
jira_bug_logger/
├── main.py                   ← Run this — fill in your bug details here
├── jira_bug_agent.py         ← Agent loop (swap import here for mock vs real)
├── jira_bug_tools_mock.py    ← Fake Jira data — no VPN needed (development)
├── jira_bug_tools.py         ← Real Jira API calls (needs VPN + credentials)
├── discover_jira_bugs.py     ← Run once on client machine to find Bug issue type ID
├── requirements.txt
├── .env.example              ← Credentials template
└── README.md
```

---

## Bug Fields

Every bug logged by this agent contains:

| Field | Description |
|---|---|
| **Summary** | Short one-line title |
| **Bug Description** | What is broken and where it occurs |
| **Steps to Reproduce** | Numbered steps to trigger the bug |
| **Actual Result** | What currently happens |
| **Expected Result** | What should happen instead |
| **Severity** | Critical / High / Medium / Low |
| **Priority** | Highest / High / Medium / Low / Lowest |
| **Environment** | QA / Staging / Production |

---

## Setup — Your Machine (Mock / No VPN)

```bash
# 1. Install dependencies
pip3 install -r requirements.txt

# 2. Set your Anthropic API key in .env
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY

# 3. Edit the BUG dict in main.py with your bug details

# 4. Run
python3 main.py
```

No Jira credentials needed for mock mode.

---

## Setup — Client Machine (Real Jira / VPN Required)

```bash
# 1. Connect to VPN
# 2. Install dependencies
pip3 install -r requirements.txt

# 3. Fill in .env
cp .env.example .env
# Add: ANTHROPIC_API_KEY, JIRA_BASE_URL, JIRA_EMAIL, JIRA_API_TOKEN, JIRA_PROJECT_KEY

# 4. Find your Bug issue type ID
python3 discover_jira_bugs.py
# Copy the JIRA_BUG_ISSUE_TYPE_ID value into .env

# 5. Switch to real Jira in jira_bug_agent.py (ONE LINE CHANGE)
# Find near the top of jira_bug_agent.py:
#
#   from jira_bug_tools_mock import (    # <- comment this out
#   # from jira_bug_tools import (       # <- uncomment this

# 6. Fill in your bug details in main.py

# 7. Run
python3 main.py
```

---

## How to Log a Bug

Edit the `BUG` dict in `main.py`:

```python
BUG = {
    "summary":            "Short title for the bug",
    "bug_description":    "Full description of what is broken and where.",
    "steps_to_reproduce": "1. Do this\n2. Then this\n3. Observe the result",
    "actual_result":      "What currently happens (the wrong behavior).",
    "expected_result":    "What should happen instead (correct behavior).",
    "severity":           "High",       # Critical / High / Medium / Low
    "priority":           "High",       # Highest / High / Medium / Low / Lowest
    "environment":        "QA"          # QA / Staging / Production
}
```

Then run `python3 main.py`.

---

## What the Agent Does

1. Confirms the project exists in Jira
2. Searches for existing open bugs with similar keywords (duplicate check)
3. Creates the bug with all four sections properly formatted in Jira's rich-text format (ADF)
4. Prints the new bug key and URL

---

## Customizing

- **Add more fields** — add parameters to `create_bug()` in `jira_bug_tools.py` and update the tool schema in `jira_bug_agent.py`
- **Custom severity field** — uncomment and update `customfield_XXXXX` in `jira_bug_tools.py` (your Jira admin can tell you the field ID)
- **Change duplicate detection** — edit the JQL in `search_existing_bugs()` in `jira_bug_tools.py`
