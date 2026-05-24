"""
jira_bug_agent.py
─────────────────
Claude-powered agent that logs bugs/defects in Jira.

HOW IT WORKS:
  1. You describe the bug in plain English (or provide structured fields)
  2. Claude checks for duplicate bugs first
  3. Claude creates the Jira bug with all required sections formatted correctly
  4. Claude confirms what was created with a summary

TO SWITCH FROM MOCK → REAL JIRA:
  Change the import below from jira_bug_tools_mock to jira_bug_tools
  (one line — everything else stays the same)
"""

import json
import anthropic
from dotenv import load_dotenv

load_dotenv()

# ── SWAP THIS ONE LINE WHEN MOVING TO THE CLIENT MACHINE ──────────────────────
from jira_bug_tools_mock import (       # <- development (no VPN needed)
# from jira_bug_tools import (          # <- production  (needs VPN + .env creds)
    get_project_info,
    search_existing_bugs,
    create_bug,
    get_open_bugs
)
# ──────────────────────────────────────────────────────────────────────────────

client = anthropic.Anthropic()

TOOLS = [
    {
        "name": "get_project_info",
        "description": (
            "Fetch details about the Jira project: name, issue types, and status. "
            "Call this first to confirm the project exists and get the Bug issue type ID."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "project_key": {
                    "type": "string",
                    "description": "The Jira project key e.g. 'QART'"
                }
            },
            "required": ["project_key"]
        }
    },
    {
        "name": "search_existing_bugs",
        "description": (
            "Search for existing open bugs with similar keywords to avoid creating duplicates. "
            "Always call this before creating a new bug."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "project_key": {
                    "type": "string",
                    "description": "The Jira project key e.g. 'QART'"
                },
                "summary_keywords": {
                    "type": "string",
                    "description": "Key words from the bug summary to search for e.g. 'login crash password'"
                }
            },
            "required": ["project_key", "summary_keywords"]
        }
    },
    {
        "name": "create_bug",
        "description": (
            "Create a Bug issue in Jira with all required sections: "
            "Bug Description, Steps to Reproduce, Actual Result, Expected Result. "
            "Only call this after checking for duplicates."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "project_key": {
                    "type": "string",
                    "description": "The Jira project key e.g. 'QART'"
                },
                "summary": {
                    "type": "string",
                    "description": "Short one-line title for the bug e.g. 'Login page crashes on invalid password'"
                },
                "bug_description": {
                    "type": "string",
                    "description": "Full description of the bug — what is broken and where it occurs"
                },
                "steps_to_reproduce": {
                    "type": "string",
                    "description": (
                        "Step-by-step instructions to reproduce the bug. "
                        "Use numbered steps separated by newlines e.g. "
                        "'1. Open the login page\\n2. Enter invalid password\\n3. Click Login'"
                    )
                },
                "actual_result": {
                    "type": "string",
                    "description": "What actually happens when the bug is triggered"
                },
                "expected_result": {
                    "type": "string",
                    "description": "What should happen instead (correct behavior)"
                },
                "severity": {
                    "type": "string",
                    "enum": ["Critical", "High", "Medium", "Low"],
                    "description": "How severe the bug is. Default: Medium"
                },
                "priority": {
                    "type": "string",
                    "enum": ["Highest", "High", "Medium", "Low", "Lowest"],
                    "description": "Priority for fixing this bug. Default: Medium"
                },
                "environment": {
                    "type": "string",
                    "description": "Environment where the bug was found e.g. 'QA', 'Staging', 'Production'"
                }
            },
            "required": [
                "project_key", "summary", "bug_description",
                "steps_to_reproduce", "actual_result", "expected_result"
            ]
        }
    },
    {
        "name": "get_open_bugs",
        "description": (
            "List all currently open bugs in the project. "
            "Useful for getting a summary of the current bug backlog."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "project_key": {
                    "type": "string",
                    "description": "The Jira project key e.g. 'QART'"
                },
                "max_results": {
                    "type": "integer",
                    "description": "Maximum number of bugs to return. Default: 10"
                }
            },
            "required": ["project_key"]
        }
    }
]

SYSTEM_PROMPT = """You are a QA engineer assistant that logs bugs and defects in Jira.

Follow this process every time you are asked to log a bug:

1. Call get_project_info to confirm the project exists
2. Call search_existing_bugs with key terms from the summary to check for duplicates
3. If a duplicate exists, report it and ask the user if they still want to create a new one
4. If no duplicate, call create_bug with all four required sections properly filled:
   - bug_description: what is broken and where
   - steps_to_reproduce: clear numbered steps
   - actual_result: what currently happens
   - expected_result: what should happen instead
5. Confirm the created bug with its key, URL, and a brief summary

Rules:
- Never skip the duplicate check
- Always populate all four description sections — never leave them empty
- If the user gives you unstructured text, extract the four sections from it intelligently
- Default severity and priority to "Medium" unless the user specifies otherwise
- Default environment to "QA" unless the user specifies otherwise
- Keep the bug summary (title) concise: under 100 characters"""


def _run_tool(name: str, inputs: dict) -> str:
    dispatch = {
        "get_project_info":     get_project_info,
        "search_existing_bugs": search_existing_bugs,
        "create_bug":           create_bug,
        "get_open_bugs":        get_open_bugs,
    }
    if name not in dispatch:
        return json.dumps({"error": f"Unknown tool: {name}"})
    result = dispatch[name](**inputs)
    return json.dumps(result, indent=2)


def run_agent(user_request: str) -> str:
    """
    Run the bug logger agent loop until the task is complete.

    Args:
        user_request: Plain-English bug report or instruction

    Returns:
        Claude's final confirmation of what was logged.
    """
    messages = [{"role": "user", "content": user_request}]
    turn = 0

    print("\n" + "═" * 60)
    print("  JIRA BUG LOGGER AGENT")
    print("═" * 60)
    print(f"  Request: {user_request[:100]}...")
    print("═" * 60)

    while True:
        turn += 1
        print(f"\n[Turn {turn}] Asking Claude...")

        response = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=4096,
            system=SYSTEM_PROMPT,
            tools=TOOLS,
            messages=messages
        )

        messages.append({"role": "assistant", "content": response.content})

        if response.stop_reason == "end_turn":
            final = next(
                (b.text for b in response.content if b.type == "text"),
                "Task completed."
            )
            print("\n" + "─" * 60)
            print("  AGENT COMPLETE")
            print("─" * 60)
            print(final)
            return final

        if response.stop_reason == "tool_use":
            tool_results = []
            for block in response.content:
                if block.type == "tool_use":
                    print(f"  → {block.name}({json.dumps(block.input)})")
                    result_str = _run_tool(block.name, block.input)
                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": result_str
                    })
            messages.append({"role": "user", "content": tool_results})
        else:
            print(f"  Unexpected stop_reason: {response.stop_reason}")
            break

    return "Agent stopped unexpectedly."
