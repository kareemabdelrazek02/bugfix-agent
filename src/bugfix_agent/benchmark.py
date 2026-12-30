"""Measures how many known bugs the agent fixes.

Usage: python -m bugfix_agent.benchmark [CASE ...]

Each case is a folder with:
  report.md      the bug report
  project/       the buggy program, with its normal tests in tests/
  hidden_tests/  tests for the bug, which the agent never sees
  solution/      the corrected files, only used to check the case itself
"""

import argparse
import asyncio
import json
import shutil
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv
from langchain_core.exceptions import ModelError
from langchain_core.language_models import BaseChatModel

from bugfix_agent.agent import MAX_STEPS, fix_bug
from bugfix_agent.llm import DEFAULT_MODEL, create_llm
from bugfix_agent.tools import run_tests
from bugfix_agent.trace import Trace
from bugfix_agent.workspace import Workspace

CASES = Path("benchmark/cases")

SOLVED = "solved"
NOT_SOLVED = "not solved"
# The LLM could not be reached, which says nothing about the agent.
LLM_ERROR = "LLM error"


@dataclass
class CaseResult:
    case: str
    outcome: str
    steps: int
    # Time spent on LLM requests and tools, without waiting for retries.
    seconds: float
    input_tokens: int
    output_tokens: int


def run_hidden_tests(case: Path, project: Path) -> str:
    """Test a project with the hidden tests and the original normal tests.

    The project's own tests are replaced, because the agent may have changed them.
    """
    with Workspace(project) as copy:
        shutil.rmtree(copy.root / "tests", ignore_errors=True)
        shutil.copytree(case / "project" / "tests", copy.root / "tests")
        shutil.copytree(case / "hidden_tests", copy.root / "hidden_tests")
        return run_tests(copy)


async def run_case(
    case: Path, llm: BaseChatModel, trace: Trace, max_steps: int = MAX_STEPS
) -> CaseResult:
    """Let the agent work on one case and score the outcome."""
    report = (case / "report.md").read_text(encoding="utf-8")
    with Workspace(case / "project") as workspace:
        try:
            await fix_bug(workspace, report, llm, max_steps, trace)
        except ModelError as error:
            print(f"The LLM request failed: {error}")
            outcome = LLM_ERROR
        else:
            output = run_hidden_tests(case, workspace.root)
            outcome = SOLVED if output.startswith("Tests passed.") else NOT_SOLVED
            trace.record("score", outcome=outcome, test_output=output)

    seconds = trace.total("llm", "seconds") + trace.total("tool", "seconds")
    return CaseResult(
        case=case.name,
        outcome=outcome,
        steps=sum(record["type"] == "llm" for record in trace.records),
        seconds=round(seconds, 1),
        input_tokens=int(trace.total("llm", "input_tokens")),
        output_tokens=int(trace.total("llm", "output_tokens")),
    )


def summarize(results: list[CaseResult]) -> str:
    """Return a table of all cases, and averages over those without an LLM error."""
    lines = [f"{'case':<20}{'outcome':<12}{'steps':>6}{'seconds':>9}{'tokens':>9}"]
    for result in results:
        tokens = result.input_tokens + result.output_tokens
        lines.append(
            f"{result.case:<20}{result.outcome:<12}{result.steps:>6}"
            f"{result.seconds:>9.1f}{tokens:>9,}"
        )

    scored = [result for result in results if result.outcome != LLM_ERROR]
    solved = sum(result.outcome == SOLVED for result in scored)
    lines += ["", f"Solved: {solved} of {len(scored)}"]
    if len(scored) < len(results):
        lines.append(f"Not counted because of LLM errors: {len(results) - len(scored)}")
    if scored:
        steps = sum(result.steps for result in scored) / len(scored)
        seconds = sum(result.seconds for result in scored) / len(scored)
        tokens = sum(r.input_tokens + r.output_tokens for r in scored) / len(scored)
        lines.append(
            f"Average: {steps:.1f} steps, {seconds:.1f} seconds, {tokens:,.0f} tokens"
        )
    return "\n".join(lines)


async def run_benchmark(cases: list[Path], model: str, max_steps: int) -> None:
    started = datetime.now()
    folder = Path("results") / f"{started:%Y-%m-%d_%H-%M-%S}"
    llm = create_llm(model)
    results = []
    for case in cases:
        print(f"\n=== {case.name} ===")
        trace = Trace(folder / f"{case.name}.jsonl")
        results.append(await run_case(case, llm, trace, max_steps))

        # Saved after every case, so that stopping early keeps the finished ones.
        summary = {
            "model": model,
            "max_steps": max_steps,
            "started": started.isoformat(timespec="seconds"),
            "results": [asdict(result) for result in results],
        }
        path = folder / "results.json"
        path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

        # The next cases would most likely fail for the same reason.
        if results[-1].outcome == LLM_ERROR:
            break

    print(f"\nModel: {model}\n\n{summarize(results)}\n\nDetails: {folder}")
    if results[-1].outcome == LLM_ERROR:
        remaining = " ".join(case.name for case in cases[len(results) - 1 :])
        print(f"Stopped early. Cases still to run: {remaining}")


def main() -> None:
    names = sorted(path.parent.name for path in CASES.glob("*/report.md"))
    parser = argparse.ArgumentParser(description="Measure how many bugs are fixed.")
    parser.add_argument("cases", nargs="*", help=f"default: all ({', '.join(names)})")
    parser.add_argument("--model", default=DEFAULT_MODEL, help="provider:model")
    parser.add_argument("--max-steps", type=int, default=MAX_STEPS)
    args = parser.parse_args()

    unknown = set(args.cases) - set(names)
    if unknown or not names:
        parser.error(f"case not found in {CASES}: {', '.join(sorted(unknown)) or '*'}")

    load_dotenv()
    cases = [CASES / name for name in args.cases or names]
    asyncio.run(run_benchmark(cases, args.model, args.max_steps))


if __name__ == "__main__":
    main()
