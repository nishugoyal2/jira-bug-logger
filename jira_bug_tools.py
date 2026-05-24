"""
jira_bug_tools.py
─────────────────
Real Jira API calls. Requires VPN + credentials in .env.

.env must contain:
    JIRA_BASE_URL      e.g. https://yourcompany.atlassian.net
    JIRA_EMAIL         e.g. you@yourcompany.com
    JIRA_API_TOKEN     from https://id.atlassian.com/manage-profile/security/api-tokens
    JIRA_PROJECT_KEY   e.g. QART
"""

import os
import base64
import requests
from dotenv import load_dotenv

load_dotenv()

BASE_URL    = os.getenv("JIRA_BASE_URL")
EMAIL       = os.getenv("JIRA_EMAIL")
TOKEN       = os.getenv("JIRA_API_TOKEN")
PROJECT_KEY = os.getenv("JIRA_PROJECT_KEY", "QART")

# Issue type ID for "Bug" — run discover_jira_bugs.py to find yours
BUG_ISSUE_TYPE_ID = os.getenv("JIRA_BUG_ISSUE_TYPE_ID", "10001")


def _headers() -> dict:
    creds = base64.b64encode(f"{EMAIL}:{TOKEN}".encode()).decode()
    return {
        "Authorization": f"Basic {creds}",
        "Accept": "application/json",
        "Content-Type": "application/json"
    }


def _adf_description(bug_description: str, steps_to_reproduce: str,
                     actual_result: str, expected_result: str) -> dict:
    """Build Atlassian Document Format (ADF) body for the Jira description field."""
    def heading(text, level=3):
        return {
            "type": "heading",
            "attrs": {"level": level},
            "content": [{"type": "text", "text": text}]
        }

    def paragraph(text):
        return {
            "type": "paragraph",
            "content": [{"type": "text", "text": text}]
        }

    def bullet_list(items):
        return {
            "type": "bulletList",
            "content": [
                {
                    "type": "listItem",
                    "content": [paragraph(item.strip())]
                }
                for item in items if item.strip()
            ]
        }

    steps = [s for s in steps_to_reproduce.split("\n") if s.strip()]
    steps_content = bullet_list(steps) if steps else paragraph(steps_to_reproduce)

    return {
        "type": "doc",
        "version": 1,
        "content": [
            heading("Bug Description"),
            paragraph(bug_description),
            heading("Steps to Reproduce"),
            steps_content,
            heading("Actual Result"),
            paragraph(actual_result),
            heading("Expected Result"),
            paragraph(expected_result),
        ]
    }


def get_project_info(project_key: str) -> dict:
    resp = requests.get(
        f"{BASE_URL}/rest/api/3/project/{project_key}",
        headers=_headers(), timeout=10
    )
    if resp.status_code != 200:
        return {"error": f"HTTP {resp.status_code}: {resp.text[:200]}"}

    data = resp.json()
    return {
        "key": data.get("key"),
        "name": data.get("name"),
        "description": data.get("description", ""),
        "issue_types": [
            {"id": it["id"], "name": it["name"]}
            for it in data.get("issueTypes", [])
        ],
        "lead": data.get("lead", {}).get("emailAddress", ""),
        "status": "active"
    }


def search_existing_bugs(project_key: str, summary_keywords: str) -> dict:
    jql = (
        f'project = "{project_key}" AND issuetype = Bug '
        f'AND summary ~ "{summary_keywords}" AND statusCategory != Done '
        f'ORDER BY created DESC'
    )
    resp = requests.get(
        f"{BASE_URL}/rest/api/3/search",
        headers=_headers(),
        params={"jql": jql, "maxResults": 5, "fields": "summary,status,created,reporter"},
        timeout=10
    )
    if resp.status_code != 200:
        return {"error": f"HTTP {resp.status_code}: {resp.text[:200]}"}

    data = resp.json()
    issues = []
    for issue in data.get("issues", []):
        fields = issue.get("fields", {})
        issues.append({
            "key": issue["key"],
            "summary": fields.get("summary", ""),
            "status": fields.get("status", {}).get("name", ""),
            "created": fields.get("created", "")[:10],
            "reporter": fields.get("reporter", {}).get("emailAddress", "")
        })

    return {
        "total": data.get("total", 0),
        "issues": issues,
        "message": (
            f"Found {len(issues)} similar open bug(s). Review before creating a new one."
            if issues else "No similar bugs found. Safe to create a new one."
        )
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
    payload = {
        "fields": {
            "project": {"key": project_key},
            "issuetype": {"id": BUG_ISSUE_TYPE_ID},
            "summary": summary,
            "description": _adf_description(
                bug_description, steps_to_reproduce, actual_result, expected_result
            ),
            "priority": {"name": priority},
            "labels": [environment, "automated-logger"],
            # Add custom severity field if your Jira has one:
            # "customfield_10200": {"value": severity},
        }
    }

    resp = requests.post(
        f"{BASE_URL}/rest/api/3/issue",
        headers=_headers(),
        json=payload,
        timeout=10
    )
    if resp.status_code not in (200, 201):
        return {"success": False, "error": f"HTTP {resp.status_code}: {resp.text[:300]}"}

    data = resp.json()
    issue_key = data.get("key")
    return {
        "success": True,
        "issue_key": issue_key,
        "url": f"{BASE_URL}/browse/{issue_key}",
        "summary": summary,
        "severity": severity,
        "priority": priority,
        "environment": environment,
        "status": "Open",
        "message": f"Bug '{issue_key}' created successfully in project {project_key}."
    }


def get_open_bugs(project_key: str, max_results: int = 10) -> dict:
    jql = (
        f'project = "{project_key}" AND issuetype = Bug '
        f'AND statusCategory != Done ORDER BY created DESC'
    )
    resp = requests.get(
        f"{BASE_URL}/rest/api/3/search",
        headers=_headers(),
        params={"jql": jql, "maxResults": max_results, "fields": "summary,status,priority,created,reporter"},
        timeout=10
    )
    if resp.status_code != 200:
        return {"error": f"HTTP {resp.status_code}: {resp.text[:200]}"}

    data = resp.json()
    issues = []
    for issue in data.get("issues", []):
        fields = issue.get("fields", {})
        issues.append({
            "key": issue["key"],
            "summary": fields.get("summary", ""),
            "priority": fields.get("priority", {}).get("name", ""),
            "status": fields.get("status", {}).get("name", ""),
            "created": fields.get("created", "")[:10],
            "reporter": fields.get("reporter", {}).get("emailAddress", "")
        })

    return {
        "project": project_key,
        "total_open": data.get("total", 0),
        "issues": issues
    }
