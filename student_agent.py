"""
Student Management Agent
------------------------
A CLI conversational agent powered by Claude that lets you:
  - Show all students
  - Show a student by ID
  - Search students by name
  - Update a student's email

Run:
  python student_agent.py
  (API key is read from .env file or prompted at startup)
"""

import getpass
import json
import os
import sys

import anthropic
import requests


def _load_api_key() -> str:
    """Return the Anthropic API key.

    Priority:
      1. ANTHROPIC_API_KEY env var (already exported in the shell)
      2. .env file in the project directory  (ANTHROPIC_API_KEY=sk-ant-...)
      3. Interactive prompt
    """
    # 1. environment variable
    key = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    if key:
        return key

    # 2. .env file next to this script
    env_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
    if os.path.exists(env_file):
        with open(env_file) as f:
            for line in f:
                line = line.strip()
                if line.startswith("ANTHROPIC_API_KEY"):
                    parts = line.split("=", 1)
                    if len(parts) == 2:
                        key = parts[1].strip().strip('"').strip("'")
                        if key:
                            return key

    # 3. interactive prompt (hidden input so key isn't shown on screen)
    print("ANTHROPIC_API_KEY not found in environment or .env file.")
    print("Tip: create a .env file with:  ANTHROPIC_API_KEY=sk-ant-...\n")
    key = getpass.getpass("Enter your Anthropic API key: ").strip()
    if not key:
        print("No API key provided. Exiting.")
        sys.exit(1)
    return key

API_URL = "http://127.0.0.1:8000"
MODEL = "claude-sonnet-4-6"


# ---------------------------------------------------------------------------
# Tool definitions
# ---------------------------------------------------------------------------

TOOLS = [
    {
        "name": "get_all_students",
        "description": "Get a list of all students in the system. Returns every student with their id, name, age, email, contact, course, city and gender.",
        "input_schema": {
            "type": "object",
            "properties": {},
            "required": [],
        },
    },
    {
        "name": "get_student",
        "description": "Get a single student by their numeric ID.",
        "input_schema": {
            "type": "object",
            "properties": {
                "student_id": {
                    "type": "integer",
                    "description": "The unique numeric ID of the student.",
                }
            },
            "required": ["student_id"],
        },
    },
    {
        "name": "search_students",
        "description": "Search for students whose name contains the given text (case-insensitive partial match).",
        "input_schema": {
            "type": "object",
            "properties": {
                "name": {
                    "type": "string",
                    "description": "The name or partial name to search for.",
                }
            },
            "required": ["name"],
        },
    },
    {
        "name": "update_student_email",
        "description": "Update the email address of a student identified by their ID. All other fields remain unchanged.",
        "input_schema": {
            "type": "object",
            "properties": {
                "student_id": {
                    "type": "integer",
                    "description": "The unique numeric ID of the student to update.",
                },
                "new_email": {
                    "type": "string",
                    "description": "The new email address to set for the student.",
                },
            },
            "required": ["student_id", "new_email"],
        },
    },
]

SYSTEM_PROMPT = """You are a helpful Student Management assistant. You help users view and manage student records stored in a database.

You have access to these tools:
- get_all_students: List all students
- get_student: Look up a student by ID
- search_students: Search students by name
- update_student_email: Change a student's email address

Guidelines:
- Always confirm before updating data, unless the user has already confirmed.
- When showing student lists, format them clearly (e.g., as a numbered list with key details).
- If a student is not found, say so clearly.
- For email updates, show the old email and confirm the new one was set successfully.
- Keep responses concise and friendly."""


# ---------------------------------------------------------------------------
# Tool execution
# ---------------------------------------------------------------------------

def execute_tool(name: str, tool_input: dict) -> str:
    """Call the FastAPI backend and return a JSON string result."""
    try:
        if name == "get_all_students":
            resp = requests.get(f"{API_URL}/students", timeout=5)
            resp.raise_for_status()
            students = resp.json()
            return json.dumps({"students": students, "count": len(students)})

        elif name == "get_student":
            sid = tool_input["student_id"]
            resp = requests.get(f"{API_URL}/students/{sid}", timeout=5)
            if resp.status_code == 404:
                return json.dumps({"error": f"Student with ID {sid} not found."})
            resp.raise_for_status()
            return json.dumps(resp.json())

        elif name == "search_students":
            resp = requests.get(
                f"{API_URL}/students/search",
                params={"name": tool_input["name"]},
                timeout=5,
            )
            resp.raise_for_status()
            students = resp.json()
            return json.dumps({"students": students, "count": len(students)})

        elif name == "update_student_email":
            sid = tool_input["student_id"]
            new_email = tool_input["new_email"]

            # Step 1: fetch current student data
            get_resp = requests.get(f"{API_URL}/students/{sid}", timeout=5)
            if get_resp.status_code == 404:
                return json.dumps({"error": f"Student with ID {sid} not found."})
            get_resp.raise_for_status()
            student = get_resp.json()

            old_email = student["email"]
            student["email"] = new_email

            # Step 2: PUT with updated email
            put_resp = requests.put(
                f"{API_URL}/students/{sid}", json=student, timeout=5
            )
            if put_resp.status_code == 400:
                detail = put_resp.json().get("detail", "Update failed.")
                return json.dumps({"error": detail})
            put_resp.raise_for_status()

            return json.dumps({
                "success": True,
                "student_id": sid,
                "old_email": old_email,
                "new_email": new_email,
            })

        else:
            return json.dumps({"error": f"Unknown tool: {name}"})

    except requests.exceptions.ConnectionError:
        return json.dumps({
            "error": f"Cannot reach the API at {API_URL}. Is the backend running?"
        })
    except Exception as exc:
        return json.dumps({"error": str(exc)})


# ---------------------------------------------------------------------------
# Agent loop
# ---------------------------------------------------------------------------

def run_agent(client: anthropic.Anthropic, user_message: str, messages: list) -> str:
    """Send a user message, run the tool loop, and return Claude's final text."""
    messages.append({"role": "user", "content": user_message})

    while True:
        response = client.messages.create(
            model=MODEL,
            max_tokens=4096,
            # Prompt caching on the system prompt — stable content cached for 5 min
            system=[
                {
                    "type": "text",
                    "text": SYSTEM_PROMPT,
                    "cache_control": {"type": "ephemeral"},
                }
            ],
            tools=TOOLS,
            messages=messages,
        )

        # Append full assistant response (preserves tool_use blocks)
        messages.append({"role": "assistant", "content": response.content})

        if response.stop_reason == "end_turn":
            # Extract the final text reply
            return next(
                (block.text for block in response.content if block.type == "text"),
                "(no response)",
            )

        if response.stop_reason == "tool_use":
            # Execute every tool Claude requested
            tool_results = []
            for block in response.content:
                if block.type == "tool_use":
                    print(f"  [tool] {block.name}({json.dumps(block.input)})")
                    result = execute_tool(block.name, block.input)
                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": result,
                    })

            messages.append({"role": "user", "content": tool_results})
            # Loop back to let Claude process the results
            continue

        # Unexpected stop reason — return whatever text we have
        return next(
            (block.text for block in response.content if block.type == "text"),
            f"(stopped: {response.stop_reason})",
        )


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def _check_backend() -> bool:
    """Return True if the FastAPI backend is reachable."""
    try:
        requests.get(f"{API_URL}/", timeout=3)
        return True
    except requests.exceptions.ConnectionError:
        return False


def main():
    api_key = _load_api_key()
    client = anthropic.Anthropic(api_key=api_key)
    messages: list = []

    print("=" * 55)
    print("  Student Management Agent (powered by Claude)")
    print("=" * 55)

    # Check backend before starting
    if not _check_backend():
        print(f"\n⚠  Backend not reachable at {API_URL}")
        print("   Start it first:\n")
        print("   cd student_fapi")
        print("   /Users/rishithbhowmick/Desktop/an9m/.venv/bin/uvicorn main:app --reload\n")
        sys.exit(1)

    print("✓  Connected to backend at", API_URL)
    print("\nType your request or 'quit' to exit.\n")
    print("Examples:")
    print("  Show all students")
    print("  Find students named Asha")
    print("  What is student 3's email?")
    print("  Update student 2's email to newemail@test.com")
    print("-" * 55)

    while True:
        try:
            user_input = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if not user_input:
            continue
        if user_input.lower() in ("quit", "exit", "bye"):
            print("Goodbye!")
            break

        reply = run_agent(client, user_input, messages)
        print(f"\nAgent: {reply}")


if __name__ == "__main__":
    main()
