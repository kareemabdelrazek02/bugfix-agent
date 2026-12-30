import asyncio
import json
import shutil
from pathlib import Path

import pytest
from langchain_core.exceptions import ModelAuthenticationError
from langchain_core.messages import AIMessage

from bugfix_agent.benchmark import (
    LLM_ERROR,
    NOT_SOLVED,
    SOLVED,
    CaseResult,
    run_benchmark,
    run_case,
    run_hidden_tests,
    summarize,
)
from bugfix_agent.tools import run_tests
from bugfix_agent.trace import Trace
from bugfix_agent.workspace import Workspace

CASES = Path(__file__).parents[1] / "benchmark" / "cases"
ALL_CASES = sorted(path.parent for path in CASES.glob("*/report.md"))
ROOMS = CASES / "room_booking"


class FakeLLM:
    def __init__(self, *replies):
        self.replies = list(replies)

    def bind_tools(self, tools):
        return self

    async def ainvoke(self, messages):
        reply = self.replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return reply


def edit(path, old_text, new_text):
    arguments = {"path": path, "old_text": old_text, "new_text": new_text}
    call = {"name": "edit_file", "args": arguments, "id": "1", "type": "tool_call"}
    return AIMessage("", tool_calls=[call])


@pytest.mark.parametrize("case", ALL_CASES, ids=lambda case: case.name)
def test_only_the_hidden_tests_reveal_the_bug(case):
    with Workspace(case / "project") as workspace:
        assert run_tests(workspace).startswith("Tests passed.")

    assert run_hidden_tests(case, case / "project").startswith("Tests failed.")


@pytest.mark.parametrize("case", ALL_CASES, ids=lambda case: case.name)
def test_the_solution_passes_the_hidden_tests(case, tmp_path):
    shutil.copytree(case / "project", tmp_path, dirs_exist_ok=True)
    shutil.copytree(case / "solution", tmp_path, dirs_exist_ok=True)

    assert run_hidden_tests(case, tmp_path).startswith("Tests passed.")


def test_the_agent_cannot_see_the_hidden_tests_or_the_solution():
    with Workspace(ROOMS / "project") as workspace:
        assert workspace.list_files() == ["rooms.py", "tests/test_rooms.py"]


def test_changed_tests_are_replaced_before_scoring(tmp_path):
    shutil.copytree(ROOMS / "project", tmp_path, dirs_exist_ok=True)
    shutil.copytree(ROOMS / "solution", tmp_path, dirs_exist_ok=True)
    (tmp_path / "tests" / "test_rooms.py").write_text("def test():\n    assert False\n")

    assert run_hidden_tests(ROOMS, tmp_path).startswith("Tests passed.")


def test_a_correct_fix_is_solved():
    usage = {"input_tokens": 100, "output_tokens": 10, "total_tokens": 110}
    llm = FakeLLM(
        edit(
            "rooms.py",
            "start <= booked_end and booked_start <= end",
            "start < booked_end and booked_start < end",
        ),
        AIMessage("Fixed.", usage_metadata=usage),
    )

    result = asyncio.run(run_case(ROOMS, llm, Trace()))

    assert (result.outcome, result.steps) == (SOLVED, 2)
    assert (result.input_tokens, result.output_tokens) == (100, 10)


def test_a_claim_without_a_fix_is_not_solved():
    result = asyncio.run(run_case(ROOMS, FakeLLM(AIMessage("Fixed!")), Trace()))

    assert result.outcome == NOT_SOLVED


def test_an_llm_error_is_not_a_failure_of_the_agent():
    llm = FakeLLM(ModelAuthenticationError("wrong key"))

    assert asyncio.run(run_case(ROOMS, llm, Trace())).outcome == LLM_ERROR


def test_stops_at_an_llm_error_and_names_the_remaining_cases(
    monkeypatch, tmp_path, capsys
):
    llm = FakeLLM(AIMessage("Fixed!"), ModelAuthenticationError("wrong key"))
    monkeypatch.setattr("bugfix_agent.benchmark.create_llm", lambda model: llm)
    monkeypatch.chdir(tmp_path)
    cases = [CASES / name for name in ("pagination", "room_booking", "user_settings")]

    asyncio.run(run_benchmark(cases, "fake:model", max_steps=5))

    assert "Cases still to run: room_booking user_settings" in capsys.readouterr().out
    [path] = tmp_path.glob("results/*/results.json")
    outcomes = [result["outcome"] for result in json.loads(path.read_text())["results"]]
    assert outcomes == [NOT_SOLVED, LLM_ERROR]


def test_summary_leaves_llm_errors_out_of_the_score_and_averages():
    summary = summarize(
        [
            CaseResult("a", SOLVED, 4, 10.0, 900, 100),
            CaseResult("b", NOT_SOLVED, 6, 20.0, 2900, 100),
            CaseResult("c", LLM_ERROR, 1, 99.0, 9000, 100),
        ]
    )

    assert "Solved: 1 of 2" in summary
    assert "Not counted because of LLM errors: 1" in summary
    assert "Average: 5.0 steps, 15.0 seconds, 2,000 tokens" in summary
