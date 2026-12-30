"""The four actions the agent can take in a workspace."""

import os
import subprocess
import sys

from bugfix_agent.workspace import Workspace

MAX_MATCHES = 50
MAX_OUTPUT_CHARS = 10_000

# The only environment variables that tested code receives. Others, such as API keys,
# are held back.
SAFE_VARIABLES = ("PATH", "HOME", "LANG", "TMPDIR", "SYSTEMROOT")


def read_file(workspace: Workspace, path: str) -> str:
    return workspace.read_file(path)


def search_code(workspace: Workspace, text: str) -> str:
    """Return each line containing the text as "path:line number: line"."""
    if not text:
        raise ValueError("The search text is empty.")

    matches = []
    for path in workspace.list_files():
        try:
            content = workspace.read_file(path)
        except UnicodeDecodeError:
            continue  # Not a text file.
        for number, line in enumerate(content.splitlines(), start=1):
            if text in line:
                matches.append(f"{path}:{number}: {line.strip()}")

    if not matches:
        return "No matches."
    if len(matches) > MAX_MATCHES:
        hidden = len(matches) - MAX_MATCHES
        matches = [*matches[:MAX_MATCHES], f"... and {hidden} more matches."]
    return "\n".join(matches)


def edit_file(workspace: Workspace, path: str, old_text: str, new_text: str) -> str:
    """Replace a piece of text that occurs exactly once in the file."""
    if not old_text:
        raise ValueError("The text to replace is empty.")

    content = workspace.read_file(path)
    count = content.count(old_text)
    if count != 1:
        raise ValueError(
            f"The text to replace must occur exactly once in {path}, "
            f"but it occurs {count} times."
        )
    workspace.write_file(path, content.replace(old_text, new_text))
    return f"Edited {path}."


def run_tests(workspace: Workspace, timeout: float = 60) -> str:
    """Run pytest in the workspace and return the result with its output."""
    safe_variables = {
        name: os.environ[name] for name in SAFE_VARIABLES if name in os.environ
    }
    try:
        result = subprocess.run(
            [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"],
            cwd=workspace.root,
            # Python can miss a quick edit if it reuses cached bytecode.
            env={**safe_variables, "PYTHONDONTWRITEBYTECODE": "1"},
            # The MCP server receives its messages on stdin, so tests must not read it.
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        return f"Tests stopped: they took longer than {timeout} seconds."

    # pytest exits with 0 if all tests passed and 1 if some failed. Other codes mean
    # that it could not run them, for example because of a syntax error.
    status = {0: "Tests passed.", 1: "Tests failed."}.get(
        result.returncode, "Tests could not run."
    )
    # The end of the output holds the summary, so that is the part to keep.
    return f"{status}\n\n{result.stdout[-MAX_OUTPUT_CHARS:]}"
