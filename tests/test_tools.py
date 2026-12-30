import pytest

from bugfix_agent import tools
from bugfix_agent.workspace import PathOutsideWorkspaceError, Workspace

BUGGY_CODE = "def add(a, b):\n    return a - b\n"
TEST_CODE = "from calc import add\n\n\ndef test_add():\n    assert add(2, 3) == 5\n"


@pytest.fixture
def workspace(tmp_path):
    """A workspace with one bug and a test that fails because of it."""
    (tmp_path / "calc.py").write_text(BUGGY_CODE)
    (tmp_path / "test_calc.py").write_text(TEST_CODE)
    with Workspace(tmp_path) as workspace:
        yield workspace


def test_read_file(workspace):
    assert tools.read_file(workspace, "calc.py") == BUGGY_CODE


def test_search_returns_path_line_number_and_line(workspace):
    assert tools.search_code(workspace, "return a") == "calc.py:2: return a - b"


def test_search_without_matches(workspace):
    assert tools.search_code(workspace, "multiply") == "No matches."


def test_search_skips_files_that_are_not_text(workspace):
    (workspace.root / "image.png").write_bytes(b"\xff\xfe return a")

    assert tools.search_code(workspace, "return a") == "calc.py:2: return a - b"


def test_search_limits_the_number_of_matches(workspace):
    workspace.write_file("many.txt", "needle\n" * (tools.MAX_MATCHES + 5))

    lines = tools.search_code(workspace, "needle").splitlines()

    assert len(lines) == tools.MAX_MATCHES + 1
    assert lines[-1] == "... and 5 more matches."


def test_search_refuses_empty_text(workspace):
    with pytest.raises(ValueError, match="empty"):
        tools.search_code(workspace, "")


def test_edit_replaces_the_text(workspace):
    tools.edit_file(workspace, "calc.py", "a - b", "a + b")

    assert workspace.read_file("calc.py") == "def add(a, b):\n    return a + b\n"


@pytest.mark.parametrize(
    ("old_text", "message"),
    [("a * b", "0 times"), ("a", "3 times"), ("", "empty")],
)
def test_edit_refuses_unclear_text_and_changes_nothing(workspace, old_text, message):
    with pytest.raises(ValueError, match=message):
        tools.edit_file(workspace, "calc.py", old_text, "x")

    assert workspace.read_file("calc.py") == BUGGY_CODE


def test_read_and_edit_refuse_paths_outside(workspace):
    with pytest.raises(PathOutsideWorkspaceError):
        tools.read_file(workspace, "../secret.txt")
    with pytest.raises(PathOutsideWorkspaceError):
        tools.edit_file(workspace, "../secret.txt", "a", "b")


def test_run_tests_fails_before_the_fix_and_passes_after_it(workspace):
    before = tools.run_tests(workspace)
    tools.edit_file(workspace, "calc.py", "a - b", "a + b")
    after = tools.run_tests(workspace)

    assert before.startswith("Tests failed.")
    assert "test_add" in before
    assert after.startswith("Tests passed.")


def test_run_tests_reports_code_that_cannot_run(workspace):
    workspace.write_file("calc.py", "def add(a, b:\n")

    result = tools.run_tests(workspace)

    assert result.startswith("Tests could not run.")
    assert "SyntaxError" in result


def test_run_tests_hides_api_keys_from_the_tested_code(workspace, monkeypatch):
    monkeypatch.setenv("GOOGLE_API_KEY", "secret")
    workspace.write_file(
        "test_calc.py",
        "import os\n\n\ndef test():\n    assert 'GOOGLE_API_KEY' not in os.environ\n",
    )

    assert tools.run_tests(workspace).startswith("Tests passed.")


def test_run_tests_stops_an_endless_loop(workspace):
    workspace.write_file("calc.py", "while True:\n    pass\n")

    assert tools.run_tests(workspace, timeout=2).startswith("Tests stopped")
