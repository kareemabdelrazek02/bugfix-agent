import asyncio
import sys

import pytest
from mcp import Client, StdioServerParameters

from bugfix_agent.server import create_server
from bugfix_agent.workspace import Workspace


@pytest.fixture
def workspace(tmp_path):
    (tmp_path / "calc.py").write_text("def add(a, b):\n    return a - b\n")
    (tmp_path / "test_calc.py").write_text(
        "from calc import add\n\n\ndef test_add():\n    assert add(2, 3) == 5\n"
    )
    with Workspace(tmp_path) as workspace:
        yield workspace


def call(server, tool, **arguments):
    """Call one tool through MCP and return its text and whether it is an error."""

    async def run():
        async with Client(server) as client:
            result = await client.call_tool(tool, arguments)
            return result.content[0].text, result.is_error

    return asyncio.run(run())


def test_offers_exactly_four_tools_with_descriptions(workspace):
    async def list_tools():
        async with Client(create_server(workspace)) as client:
            return (await client.list_tools()).tools

    tools = asyncio.run(list_tools())

    assert {tool.name for tool in tools} == {
        "read_file",
        "search_code",
        "edit_file",
        "run_tests",
    }
    assert all(tool.description for tool in tools)


def test_tools_work_through_mcp(workspace):
    server = create_server(workspace)

    assert "a - b" in call(server, "read_file", path="calc.py")[0]
    assert "calc.py:2" in call(server, "search_code", text="a - b")[0]
    call(server, "edit_file", path="calc.py", old_text="a - b", new_text="a + b")
    assert call(server, "run_tests")[0].startswith("Tests passed.")


@pytest.mark.parametrize(
    ("tool", "arguments", "message"),
    [
        ("read_file", {"path": "../secret.txt"}, "outside the workspace"),
        ("read_file", {"path": "missing.py"}, "No such file"),
        (
            "edit_file",
            {"path": "calc.py", "old_text": "a * b", "new_text": "x"},
            "0 times",
        ),
    ],
)
def test_the_llm_sees_why_a_call_failed(workspace, tool, arguments, message):
    text, is_error = call(create_server(workspace), tool, **arguments)

    assert is_error
    assert message in text


def test_works_as_a_separate_program(workspace):
    server = StdioServerParameters(
        command=sys.executable,
        args=["-m", "bugfix_agent.server", str(workspace.root)],
    )

    call(server, "edit_file", path="calc.py", old_text="a - b", new_text="a + b")

    assert call(server, "run_tests")[0].startswith("Tests passed.")
    assert "a + b" in workspace.read_file("calc.py")
