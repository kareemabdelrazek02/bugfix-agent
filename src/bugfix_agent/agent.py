"""The agent loop: the LLM chooses tools until it is done or out of steps."""

import sys
import time
from dataclasses import asdict, dataclass

from langchain_core.exceptions import ModelError
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.graph.state import CompiledStateGraph
from mcp import Client, StdioServerParameters

from bugfix_agent.llm import ask_llm
from bugfix_agent.trace import Trace
from bugfix_agent.workspace import Workspace

MAX_STEPS = 20

SYSTEM_PROMPT = """\
You fix bugs in a small Python project. Use the tools to work on it.

1. Find the cause of the bug by reading the code and running the tests.
2. Fix the cause with the smallest change that works.
3. Run the tests to check your fix.

Fix the code, not the tests: never change an existing test to make it pass.
When you are done, reply without using a tool and explain the bug and your fix briefly.
"""


class State(MessagesState):
    """The conversation so far, and how many requests the LLM has received."""

    steps: int


@dataclass
class Result:
    tests_passed: bool
    test_output: str
    steps: int
    # False if the agent was stopped by the step limit.
    finished: bool
    # The LLM's last message.
    answer: str


def build_graph(
    llm: BaseChatModel, client: Client, trace: Trace, max_steps: int
) -> CompiledStateGraph:
    """Connect the two parts of the loop: asking the LLM and running its tools."""

    async def ask(state: State) -> dict:
        step = state["steps"] + 1
        answer = await ask_llm(llm, state["messages"], trace, step)
        return {"messages": [answer], "steps": step}

    async def run_tools(state: State) -> dict:
        results = []
        for call in state["messages"][-1].tool_calls:
            print(f"Step {state['steps']}: {call['name']} {call['args']}")
            start = time.perf_counter()
            text, is_error = await call_tool(client, call["name"], call["args"])
            trace.record(
                "tool",
                step=state["steps"],
                seconds=round(time.perf_counter() - start, 3),
                name=call["name"],
                arguments=call["args"],
                result=text,
                is_error=is_error,
            )
            results.append(
                ToolMessage(
                    content=text,
                    tool_call_id=call["id"],
                    status="error" if is_error else "success",
                )
            )
        return {"messages": results}

    def after_ask(state: State) -> str:
        return "run_tools" if state["messages"][-1].tool_calls else END

    def after_tools(state: State) -> str:
        return "ask" if state["steps"] < max_steps else END

    graph = StateGraph(State)
    graph.add_node("ask", ask)
    graph.add_node("run_tools", run_tools)
    graph.add_edge(START, "ask")
    graph.add_conditional_edges("ask", after_ask, ["run_tools", END])
    graph.add_conditional_edges("run_tools", after_tools, ["ask", END])
    return graph.compile()


async def call_tool(client: Client, name: str, arguments: dict) -> tuple[str, bool]:
    """Call a tool through MCP and return its text and whether it is an error."""
    result = await client.call_tool(name, arguments)
    return result.content[0].text, bool(result.is_error)


async def fix_bug(
    workspace: Workspace,
    bug_report: str,
    llm: BaseChatModel,
    max_steps: int = MAX_STEPS,
    trace: Trace | None = None,
) -> Result:
    """Let the LLM work on the bug, then run the tests to see if it succeeded."""
    trace = trace or Trace()
    server = StdioServerParameters(
        command=sys.executable,
        args=["-m", "bugfix_agent.server", str(workspace.root)],
    )
    files = "\n".join(workspace.list_files())
    messages = [
        SystemMessage(SYSTEM_PROMPT),
        HumanMessage(f"Bug report:\n{bug_report}\n\nFiles in the project:\n{files}"),
    ]

    llm_error = None
    async with Client(server) as client:
        # MCP and LangChain describe tools in different formats.
        tools = [
            {
                "type": "function",
                "function": {
                    "name": tool.name,
                    "description": tool.description,
                    "parameters": tool.input_schema,
                },
            }
            for tool in (await client.list_tools()).tools
        ]
        graph = build_graph(llm.bind_tools(tools), client, trace, max_steps)
        try:
            state = await graph.ainvoke(
                {"messages": messages, "steps": 0},
                # LangGraph has its own limit, which must not stop the loop first.
                {"recursion_limit": 2 * max_steps + 1},
            )
            # The LLM may claim success, so the result comes from a separate test run.
            test_output, _ = await call_tool(client, "run_tests", {})
        except ModelError as error:
            llm_error = error

    # Raised here because the MCP client would wrap it in an ExceptionGroup.
    if llm_error is not None:
        trace.record("error", error=type(llm_error).__name__, message=str(llm_error))
        raise llm_error

    last_message = state["messages"][-1]
    finished = not isinstance(last_message, ToolMessage)
    result = Result(
        tests_passed=test_output.startswith("Tests passed."),
        test_output=test_output,
        steps=state["steps"],
        finished=finished,
        answer=last_message.text if finished else "",
    )
    trace.record("result", **asdict(result))
    return result
