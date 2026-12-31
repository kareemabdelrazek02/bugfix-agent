"""A disposable copy of a project that file access is limited to."""

import shutil
import tempfile
from pathlib import Path

IGNORED = (".git", ".venv", "__pycache__", ".pytest_cache", ".ruff_cache")
SECRETS = (".env", ".env.*")


class PathOutsideWorkspaceError(Exception):
    """Raised when a path leads outside the workspace."""


class Workspace:
    """Copies a project to a temporary folder and guards access to the copy.

    Only paths passed to these methods are checked. This is not a sandbox:
    code executed from the workspace can still reach other files.

    With copy=False, the source must already be a copy. It is used directly and
    is not deleted by close().
    """

    def __init__(self, source: str | Path, copy: bool = True) -> None:
        source = Path(source)
        if not source.is_dir():
            raise NotADirectoryError(f"Not a project folder: {source}")

        if not copy:
            self._temp_dir = None
            self.root = source.resolve()
            return

        # Resolved because the temporary folder can itself sit behind a symlink.
        self._temp_dir = Path(tempfile.mkdtemp(prefix="bugfix-agent-")).resolve()
        self.root = self._temp_dir / "project"

        ignore = shutil.ignore_patterns(*IGNORED, *SECRETS)
        # symlinks=True copies links as links, so resolve() can check their target.
        shutil.copytree(
            source,
            self.root,
            symlinks=True,
            # .env.example only shows which settings are needed, so it is kept.
            ignore=lambda folder, names: ignore(folder, names) - {".env.example"},
        )

    def resolve(self, path: str | Path) -> Path:
        """Return the real location of a path, or raise if it is outside."""
        full_path = (self.root / path).resolve()
        if not full_path.is_relative_to(self.root):
            raise PathOutsideWorkspaceError(f"Path is outside the workspace: {path}")
        return full_path

    def read_file(self, path: str | Path) -> str:
        return self.resolve(path).read_text(encoding="utf-8")

    def write_file(self, path: str | Path, content: str) -> None:
        """Write a file, replacing it if it exists and creating missing folders."""
        full_path = self.resolve(path)
        full_path.parent.mkdir(parents=True, exist_ok=True)
        full_path.write_text(content, encoding="utf-8")

    def list_files(self) -> list[str]:
        """Return all files as sorted paths relative to the root, without symlinks."""
        return sorted(
            path.relative_to(self.root).as_posix()
            for path in self.root.rglob("*")
            if path.is_file() and not path.is_symlink()
        )

    def close(self) -> None:
        """Delete the copy, if this workspace created it."""
        if self._temp_dir is not None:
            shutil.rmtree(self._temp_dir, ignore_errors=True)

    def __enter__(self) -> "Workspace":
        return self

    def __exit__(self, *exc_info: object) -> None:
        self.close()
