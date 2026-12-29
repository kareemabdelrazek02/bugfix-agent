"""Offers the tools through MCP.

Usage: python -m bugfix_agent.server PATH_TO_COPY
"""

import argparse
from collections.abc import Iterator
from contextlib import contextmanager

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

from bugfix_agent import tools
from bugfix_agent.workspace import PathOutsideWorkspaceError, Workspace


@contextmanager
def errors_shown_to_llm() -> Iterator[None]:
    """Turn expected errors into ToolError, the only kind whose message is sent."""
    try:
        yield
    except (PathOutsideWorkspaceError, OSError, ValueError) as error:
        raise ToolError(str(error)) from error


def create_server(workspace: Workspace) -> MCPServer:
    """Create a server for one workspace. The LLM sees the tools' docstrings."""
    server = MCPServer("bugfix-agent")

    @server.tool()
    def read_file(path: str) -> str:
        """Read a file. The path is relative to the project folder."""
        with errors_shown_to_llm():
            return tools.read_file(workspace, path)

    @server.tool()
    def search_code(text: str) -> str:
        """Find every line in the project that contains the exact text."""
        with errors_shown_to_llm():
            return tools.search_code(workspace, text)

    @server.tool()
    def edit_file(path: str, old_text: str, new_text: str) -> str:
        """Replace old_text with new_text in a file.

        old_text must match the file exactly, including spaces, and occur only once.
        """
        with errors_shown_to_llm():
            return tools.edit_file(workspace, path, old_text, new_text)

    @server.tool()
    def run_tests() -> str:
        """Run the project's tests and return the result with the test output."""
        with errors_shown_to_llm():
            return tools.run_tests(workspace)

    return server


def main() -> None:
    parser = argparse.ArgumentParser(description="Offer the tools through MCP.")
    parser.add_argument("path", help="a copy of the project, which will be edited")
    args = parser.parse_args()

    create_server(Workspace(args.path, copy=False)).run()


if __name__ == "__main__":
    main()
