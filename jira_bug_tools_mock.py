"""
jira_bug_tools_mock.py
──────────────────────
Fake Jira responses for local development.
No VPN or credentials needed.

Swap to jira_bug_tools.py on the client machine.
"""

import random
import string
from datetime import datetime


def _random_key(prefix="QART"):
    num = random.randint(100, 999)
    return f"{prefix}-{num}"


def get_project_info(project_key: str) -> dict:
    """Return fake project metadata."""
    return {
        "key": project_key,
        "name": "QA Regression Testing",
        "description": "Main project for QA activities including bug tracking and test execution.",
        "issue_types": [
            {"id": "10001", "name": "Bug"},
            {"id": "10002", "name": "Story"},
            {"id": "10003", "name": "Task"},
            {"id": "10004", "name": "Test Execution"},
        ],
        "lead": "qa.lead@company.com",
        "status": "active"
    }


def search_existing_bugs(project_key: str, summary_keywords: str) -> dict:
    """Return fake search results — simulates checking for duplicate bugs."""
    # Simulate occasionally finding a duplicate
    if "login" in summary_keywords.lower():
        return {
            "total": 1,
            "issues": [
                {
                    "key": "QART-201",
                    "summary": "Login page crashes on invalid password entry",
                    "status": "Open",
                    "created": "2024-01-10",
                    "reporter": "tester@company.com"
                }
            ],
            "message": "Found 1 potentially similar bug. Review before creating a new one."
        }
    return {
        "total": 0,
        "issues": [],
        "message": "No similar bugs found. Safe to create a new one."
    }


def create_bug(
    project_key: str,
    summary: str,
    bug_description: str,
    steps_to_reproduce: str,
    actual_result: str,
    expected_result: str,
    severity: str = "Medium",
    priority: str = "Medium",
    environment: str = "QA"
) -> dict:
    """Simulate creating a bug in Jira. Returns a fake issue key and URL."""
    issue_key = _random_key(project_key)
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    return {
        "success": True,
        "issue_key": issue_key,
        "url": f"https://yourcompany.atlassian.net/browse/{issue_key}",
        "summary": summary,
        "severity": severity,
        "priority": priority,
        "environment": environment,
        "status": "Open",
        "created_at": created_at,
        "message": f"Bug '{issue_key}' created successfully in project {project_key}."
    }


def get_open_bugs(project_key: str, max_results: int = 10) -> dict:
    """Return a fake list of open bugs in the project."""
    return {
        "project": project_key,
        "total_open": 3,
        "issues": [
            {
                "key": "QART-201",
                "summary": "Login page crashes on invalid password entry",
                "severity": "High",
                "priority": "High",
                "status": "Open",
                "created": "2024-01-10",
                "reporter": "tester@company.com"
            },
            {
                "key": "QART-198",
                "summary": "Dashboard graph does not load on Safari",
                "severity": "Medium",
                "priority": "Medium",
                "status": "In Progress",
                "created": "2024-01-08",
                "reporter": "tester2@company.com"
            },
            {
                "key": "QART-195",
                "summary": "Export to PDF button missing on Reports page",
                "severity": "Low",
                "priority": "Low",
                "status": "Open",
                "created": "2024-01-05",
                "reporter": "tester@company.com"
            }
        ]
    }
