"""
main.py
───────
Entry point for the Jira Bug Logger Agent.

USAGE (Mock / Local — no VPN):
    python3 main.py

USAGE (Real Jira — VPN required):
    1. Fill in .env with your Jira credentials
    2. In jira_bug_agent.py, swap:
         from jira_bug_tools_mock import (
       to:
         from jira_bug_tools import (
    3. python3 main.py

HOW TO PROVIDE A BUG:
    Edit the BUG dict below with your actual bug details,
    then run this script. The agent will format and log it in Jira.
"""

from jira_bug_agent import run_agent

# ── FILL IN YOUR BUG DETAILS HERE ────────────────────────────────────────────
PROJECT_KEY = "QART"

BUG = {
    "summary":            "Login page crashes when entering an invalid password",

    "bug_description":    (
        "When a user enters an incorrect password on the login page and clicks "
        "the 'Login' button, the application crashes with a 500 Internal Server Error "
        "instead of displaying a validation message. This occurs on all browsers."
    ),

    "steps_to_reproduce": (
        "1. Open the application at https://app.company.com/login\n"
        "2. Enter a valid registered email address\n"
        "3. Enter an incorrect password (e.g. 'wrongpass123')\n"
        "4. Click the 'Login' button\n"
        "5. Observe the result"
    ),

    "actual_result":      (
        "The page crashes with a 500 Internal Server Error. "
        "The browser console shows 'Uncaught TypeError: Cannot read properties of null'."
    ),

    "expected_result":    (
        "The application should display an inline validation message: "
        "'Incorrect email or password. Please try again.' "
        "The user should remain on the login page."
    ),

    "severity":           "High",
    "priority":           "High",
    "environment":        "QA"
}
# ─────────────────────────────────────────────────────────────────────────────


def build_request(bug: dict, project_key: str) -> str:
    return (
        f"Please log the following bug in Jira project {project_key}:\n\n"
        f"Summary: {bug['summary']}\n\n"
        f"Bug Description:\n{bug['bug_description']}\n\n"
        f"Steps to Reproduce:\n{bug['steps_to_reproduce']}\n\n"
        f"Actual Result:\n{bug['actual_result']}\n\n"
        f"Expected Result:\n{bug['expected_result']}\n\n"
        f"Severity: {bug.get('severity', 'Medium')}\n"
        f"Priority: {bug.get('priority', 'Medium')}\n"
        f"Environment: {bug.get('environment', 'QA')}"
    )


if __name__ == "__main__":
    request = build_request(BUG, PROJECT_KEY)
    run_agent(request)
