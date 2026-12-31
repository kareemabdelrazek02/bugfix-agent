import pytest

from bugfix_agent.workspace import PathOutsideWorkspaceError, Workspace


@pytest.fixture
def project(tmp_path):
    """A small project, with a secret file next to it that must stay out of reach."""
    root = tmp_path / "shop"
    (root / "src").mkdir(parents=True)
    (root / "src" / "cart.py").write_text("total = 1\n")
    (root / "README.md").write_text("Shop\n")
    (root / ".git").mkdir()
    (root / ".git" / "config").write_text("private\n")
    (tmp_path / "secret.txt").write_text("secret\n")
    return root


@pytest.fixture
def workspace(project):
    with Workspace(project) as workspace:
        yield workspace


def test_reads_a_file(workspace):
    assert workspace.read_file("src/cart.py") == "total = 1\n"


def test_writing_changes_the_copy_but_not_the_original(workspace, project):
    workspace.write_file("src/cart.py", "total = 2\n")

    assert workspace.read_file("src/cart.py") == "total = 2\n"
    assert (project / "src" / "cart.py").read_text() == "total = 1\n"


def test_writing_creates_missing_folders(workspace):
    workspace.write_file("new/folder/file.py", "x = 1\n")

    assert workspace.read_file("new/folder/file.py") == "x = 1\n"


def test_lists_files_without_ignored_folders(workspace):
    assert workspace.list_files() == ["README.md", "src/cart.py"]


def test_env_files_are_not_copied(project):
    for path in (".env", ".env.local", "src/.env", ".env.example"):
        (project / path).write_text("API_KEY=secret\n")

    with Workspace(project) as workspace:
        assert workspace.list_files() == [".env.example", "README.md", "src/cart.py"]
        with pytest.raises(FileNotFoundError):
            workspace.read_file(".env")

    assert (project / ".env").exists()


def test_allows_dots_that_stay_inside(workspace):
    assert workspace.read_file("src/../README.md") == "Shop\n"


@pytest.mark.parametrize(
    "path",
    [
        "../secret.txt",
        "src/../../secret.txt",
        "/etc/hosts",
        # Starts with the same text as the root folder, but is a different folder.
        "../project-other/file.py",
    ],
)
def test_refuses_paths_outside(workspace, path):
    with pytest.raises(PathOutsideWorkspaceError):
        workspace.read_file(path)
    with pytest.raises(PathOutsideWorkspaceError):
        workspace.write_file(path, "changed")


def test_refuses_symlinks_that_lead_outside(project):
    secret = project.parent / "secret.txt"
    (project / "notes.txt").symlink_to(secret)
    (project / "parent").symlink_to(project.parent)

    with Workspace(project) as workspace:
        for path in ("notes.txt", "parent/secret.txt"):
            with pytest.raises(PathOutsideWorkspaceError):
                workspace.read_file(path)
            with pytest.raises(PathOutsideWorkspaceError):
                workspace.write_file(path, "changed")

    assert secret.read_text() == "secret\n"


def test_close_deletes_the_copy_only(project):
    with Workspace(project) as workspace:
        root = workspace.root
        assert root.exists()

    assert not root.exists()
    assert project.exists()


def test_an_existing_copy_is_used_directly_and_kept(workspace):
    with Workspace(workspace.root, copy=False) as same_copy:
        same_copy.write_file("src/cart.py", "total = 2\n")
        with pytest.raises(PathOutsideWorkspaceError):
            same_copy.read_file("../secret.txt")

    assert workspace.read_file("src/cart.py") == "total = 2\n"


def test_refuses_a_missing_project(tmp_path):
    with pytest.raises(NotADirectoryError):
        Workspace(tmp_path / "missing")
