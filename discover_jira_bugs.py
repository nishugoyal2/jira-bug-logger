"""
discover_jira_bugs.py
─────────────────────
Run this ONCE on the client machine (VPN on) to find:
  1. BUG_ISSUE_TYPE_ID — the "Bug" issue type ID for your project
  2. Confirm your PROJECT_KEY is correct

Usage:
    python3 discover_jira_bugs.py

Requirements:
    .env must have JIRA_BASE_URL, JIRA_EMAIL, JIRA_API_TOKEN, JIRA_PROJECT_KEY
"""

import os
import sys
import base64
import requests
from dotenv import load_dotenv

load_dotenv()

BASE_URL    = os.getenv("JIRA_BASE_URL")
EMAIL       = os.getenv("JIRA_EMAIL")
TOKEN       = os.getenv("JIRA_API_TOKEN")
PROJECT_KEY = os.getenv("JIRA_PROJECT_KEY", "QART")


def _headers():
    creds = base64.b64encode(f"{EMAIL}:{TOKEN}".encode()).decode()
    return {
        "Authorization": f"Basic {creds}",
        "Accept": "application/json",
        "Content-Type": "application/json"
    }


def check_config():
    missing = [k for k, v in {
        "JIRA_BASE_URL":   BASE_URL,
        "JIRA_EMAIL":      EMAIL,
        "JIRA_API_TOKEN":  TOKEN,
        "JIRA_PROJECT_KEY": PROJECT_KEY
    }.items() if not v or "yourcompany" in (v or "")]

    if missing:
        print("❌ Missing or unfilled values in .env:")
        for k in missing:
            print(f"   {k}")
        sys.exit(1)


def test_connection():
    print("\n[1/2] Testing connection to Jira...")
    resp = requests.get(f"{BASE_URL}/rest/api/3/myself", headers=_headers(), timeout=10)
    if resp.status_code != 200:
        print(f"❌ Cannot connect (HTTP {resp.status_code})")
        print(f"   {resp.text[:200]}")
        sys.exit(1)
    user = resp.json()
    print(f"   ✅ Connected as: {user.get('displayName')} ({user.get('emailAddress')})")


def get_bug_issue_type():
    print(f"\n[2/2] Fetching issue types for project {PROJECT_KEY}...")
    resp = requests.get(
        f"{BASE_URL}/rest/api/3/project/{PROJECT_KEY}",
        headers=_headers(), timeout=10
    )
    if resp.status_code != 200:
        print(f"❌ Cannot fetch project (HTTP {resp.status_code})")
        print(f"   Is PROJECT_KEY='{PROJECT_KEY}' correct?")
        sys.exit(1)

    issue_types = resp.json().get("issueTypes", [])
    print(f"   Found {len(issue_types)} issue types:\n")

    bug_id = None
    for it in issue_types:
        marker = "  ← USE THIS" if it["name"].lower() == "bug" else ""
        print(f"   {it['name']:<30} ID: {it['id']}{marker}")
        if it["name"].lower() == "bug":
            bug_id = it["id"]

    if bug_id:
        print(f"\n   ✅ Bug issue type ID: {bug_id}")
    else:
        print("\n   ⚠️  No 'Bug' issue type found.")
        print("   Note the ID of the type you want to use above.")

    return bug_id


def print_summary(bug_id):
    print("\n" + "═" * 60)
    print("  ADD THIS TO YOUR .env FILE")
    print("═" * 60)
    print(f"  JIRA_BUG_ISSUE_TYPE_ID = \"{bug_id or '???'}\"")
    print("═" * 60)
    print("\n  Then run:  python3 main.py\n")


if __name__ == "__main__":
    print("═" * 60)
    print("  JIRA BUG LOGGER — DISCOVERY TOOL")
    print("  Finds Bug Issue Type ID for your project")
    print("═" * 60)

    check_config()
    test_connection()
    bug_id = get_bug_issue_type()
    print_summary(bug_id)
