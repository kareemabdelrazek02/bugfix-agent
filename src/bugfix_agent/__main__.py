"""Runs the agent from the terminal.

Usage: python -m bugfix_agent PROJECT "BUG REPORT"
"""

import argparse
import asyncio
import difflib
import sys
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv
from langchain_core.exceptions import ModelError

from bugfix_agent.agent import MAX_STEPS, fix_bug
from bugfix_agent.llm import DEFAULT_MODEL, create_llm
from bugfix_agent.trace import Trace
from bugfix_agent.workspace import Workspace


def get_changes(project: Path, workspace: Workspace) -> str:
    """Return the edits to the project's existing files as a diff."""
    changes = []
    for path in workspace.list_files():
        original = project / path
        if not original.is_file():
            continue
        if original.read_bytes() == workspace.resolve(path).read_bytes():
            continue
        changes += difflib.unified_diff(
            original.read_text(encoding="utf-8").splitlines(),
            workspace.read_file(path).splitlines(),
            fromfile=f"a/{path}",
            tofile=f"b/{path}",
            lineterm="",
        )
    return "\n".join(changes)


def main() -> None:
    parser = argparse.ArgumentParser(description="Fix a bug in a Python project.")
    parser.add_argument("project", type=Path, help="project folder; it is not changed")
    parser.add_argument("bug_report", help="description of the bug")
    parser.add_argument("--model", default=DEFAULT_MODEL, help="provider:model")
    parser.add_argument("--max-steps", type=int, default=MAX_STEPS)
    args = parser.parse_args()

    load_dotenv()
    trace = Trace(Path("traces") / f"{datetime.now():%Y-%m-%d_%H-%M-%S}.jsonl")
    trace.record(
        "start",
        model=args.model,
        project=str(args.project),
        bug_report=args.bug_report,
        max_steps=args.max_steps,
    )
    with Workspace(args.project) as workspace:
        try:
            llm = create_llm(args.model)
            result = asyncio.run(
                fix_bug(workspace, args.bug_report, llm, args.max_steps, trace)
            )
        except ModelError as error:
            sys.exit(f"The LLM request failed: {error}\nTrace: {trace.path}")
        changes = get_changes(args.project, workspace)

    print(f"\n{result.answer or 'Stopped: the step limit was reached.'}")
    print(f"\nChanges:\n{changes or 'none'}")
    print(f"\nTests passed: {'yes' if result.tests_passed else 'no'}")
    print(f"Steps used: {result.steps} of {args.max_steps}")
    print(
        f"Time: {trace.total('llm', 'seconds'):.1f} s LLM, "
        f"{trace.total('tool', 'seconds'):.1f} s tools, "
        f"{trace.total('retry', 'wait_seconds'):.0f} s waiting for retries"
    )
    print(
        f"Tokens: {trace.total('llm', 'input_tokens'):,} input, "
        f"{trace.total('llm', 'output_tokens'):,} output"
    )
    print(f"Trace: {trace.path}")


if __name__ == "__main__":
    main()
