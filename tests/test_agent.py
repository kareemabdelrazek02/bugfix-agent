import asyncio

import pytest
from langchain_core.exceptions import ModelAuthenticationError
from langchain_core.messages import AIMessage

from bugfix_agent.__main__ import get_changes
from bugfix_agent.agent import fix_bug
from bugfix_agent.trace import Trace
from bugfix_agent.workspace import Workspace

FIX = {"path": "calc.py", "old_text": "a - b", "new_text": "a + b"}


class FakeLLM:
    """Gives the prepared replies in order and remembers what it was sent."""

    def __init__(self, *replies):
        self.replies = list(replies)
        self.requests = []

    def bind_tools(self, tools):
        self.tools = tools
        return self

    async def ainvoke(self, messages):
        self.requests.append(list(messages))
        reply = self.replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return reply


def use_tool(name, **arguments):
    call = {"name": name, "args": arguments, "id": "call-1", "type": "tool_call"}
    return AIMessage("", tool_calls=[call])


@pytest.fixture
def project(tmp_path):
    (tmp_path / "calc.py").write_text("def add(a, b):\n    return a - b\n")
    (tmp_path / "test_calc.py").write_text(
        "from calc import add\n\n\ndef test_add():\n    assert add(2, 3) == 5\n"
    )
    return tmp_path


@pytest.fixture
def workspace(project):
    with Workspace(project) as workspace:
        yield workspace


def test_fixes_a_bug(workspace, project):
    llm = FakeLLM(use_tool("edit_file", **FIX), AIMessage("Fixed the minus."))

    result = asyncio.run(fix_bug(workspace, "add(2, 3) returns -1", llm))

    assert result.tests_passed
    assert result.finished
    assert result.steps == 2
    assert result.answer == "Fixed the minus."
    assert "-    return a - b\n+    return a + b" in get_changes(project, workspace)


def test_records_every_step_and_the_result(workspace):
    llm = FakeLLM(use_tool("edit_file", **FIX), AIMessage("Fixed the minus."))
    trace = Trace()

    asyncio.run(fix_bug(workspace, "report", llm, trace=trace))

    steps = [(record["type"], record.get("step")) for record in trace.records]
    assert steps == [("llm", 1), ("tool", 1), ("llm", 2), ("result", None)]
    tool, result = trace.records[1], trace.records[-1]
    assert (tool["name"], tool["arguments"]) == ("edit_file", FIX)
    assert (tool["result"], tool["is_error"]) == ("Edited calc.py.", False)
    assert result["tests_passed"]


def test_llm_receives_the_report_the_files_and_the_tools(workspace):
    llm = FakeLLM(AIMessage("Done"))

    asyncio.run(fix_bug(workspace, "add(2, 3) returns -1", llm))

    text = llm.requests[0][-1].text
    assert "add(2, 3) returns -1" in text
    assert "calc.py" in text
    assert len(llm.tools) == 4


def test_llm_receives_tool_errors_and_can_continue(workspace):
    llm = FakeLLM(
        use_tool("read_file", path="../secret.txt"),
        use_tool("no_such_tool"),
        AIMessage("Done"),
    )

    asyncio.run(fix_bug(workspace, "report", llm))

    refused, unknown = llm.requests[1][-1], llm.requests[2][-1]
    assert refused.status == "error"
    assert "outside the workspace" in refused.text
    assert unknown.status == "error"


def test_does_not_trust_a_false_claim_of_success(workspace, project):
    llm = FakeLLM(AIMessage("I fixed it!"))

    result = asyncio.run(fix_bug(workspace, "report", llm))

    assert result.finished
    assert not result.tests_passed
    assert get_changes(project, workspace) == ""


def test_stops_at_the_step_limit(workspace):
    llm = FakeLLM(*[use_tool("read_file", path="calc.py") for _ in range(10)])

    result = asyncio.run(fix_bug(workspace, "report", llm, max_steps=3))

    assert result.steps == 3
    assert len(llm.requests) == 3
    assert not result.finished


def test_llm_errors_are_raised_unchanged(workspace):
    llm = FakeLLM(ModelAuthenticationError("wrong key"))
    trace = Trace()

    with pytest.raises(ModelAuthenticationError, match="wrong key"):
        asyncio.run(fix_bug(workspace, "report", llm, trace=trace))

    assert trace.records[-1]["type"] == "error"
