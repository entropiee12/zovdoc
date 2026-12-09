#!/usr/bin/env python3
"""Classify zovdoc PR changes conservatively for CI job selection."""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from collections.abc import Sequence
from pathlib import Path


def changed_paths(raw: bytes) -> list[tuple[str, list[str]]]:
    """Parse `git diff --name-status -z`, rejecting incomplete records."""
    fields = raw.split(b"\0")
    if not fields or fields[-1] != b"":
        raise ValueError("incomplete NUL-delimited Git diff")
    fields.pop()
    if not fields:
        raise ValueError("empty Git diff")

    result: list[tuple[str, list[str]]] = []
    index = 0
    while index < len(fields):
        status = fields[index].decode("ascii")
        index += 1
        count = 2 if status.startswith(("R", "C")) else 1
        if index + count > len(fields):
            raise ValueError("incomplete NUL-delimited Git diff record")
        paths = [fields[index + offset].decode("utf-8", "surrogateescape") for offset in range(count)]
        if any(not path for path in paths):
            raise ValueError("empty path in Git diff")
        index += count
        result.append((status, paths))
    return result


def is_readme_only(records: Sequence[tuple[str, list[str]]]) -> bool:
    """Only in-place modifications to the root README can skip full CI."""
    return bool(records) and all(status == "M" and paths == ["README.md"] for status, paths in records)


def classify(base: str, head: str, event: str, cwd: str | None = None) -> tuple[str, bool]:
    """Return (mode, trusted); errors fail closed to full mode and untrusted."""
    if event != "pull_request":
        return "full", True
    if not base or not head or set(base) == {"0"} or set(head) == {"0"}:
        return "full", False
    try:
        result = subprocess.run(
            ["git", "diff", "--name-status", "-z", "--find-renames", f"{base}...{head}"],
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            cwd=cwd,
        )
        records = changed_paths(result.stdout)
        return ("readme" if is_readme_only(records) else "full"), True
    except (OSError, subprocess.SubprocessError, ValueError, UnicodeError):
        return "full", False


def self_test() -> None:
    assert changed_paths(b"M\0README.md\0") == [("M", ["README.md"])]
    assert changed_paths(b"R100\0README.md\0docs/readme.md\0") == [
        ("R100", ["README.md", "docs/readme.md"])
    ]
    assert is_readme_only([("M", ["README.md"])])
    assert not is_readme_only([("A", ["README.md"])])
    assert not is_readme_only([("D", ["README.md"])])
    assert not is_readme_only([("R100", ["README.md", "README.old.md"])])
    assert not is_readme_only([("M", ["README.md"]), ("M", ["src/main.zov"])])
    for malformed in (b"", b"M\0", b"R100\0README.md\0", b"M\0\0"):
        try:
            changed_paths(malformed)
        except ValueError:
            pass
        else:
            raise AssertionError(f"accepted malformed diff: {malformed!r}")

    with tempfile.TemporaryDirectory() as temp:
        repo = Path(temp)
        git = ["git", "-C", str(repo)]
        subprocess.run(["git", "init", "-q", str(repo)], check=True)
        subprocess.run(git + ["config", "user.name", "CI Test"], check=True)
        subprocess.run(git + ["config", "user.email", "ci@example.invalid"], check=True)
        (repo / "README.md").write_text("base\n", encoding="utf-8")
        (repo / "src").mkdir()
        (repo / "src/main.zov").write_text("base\n", encoding="utf-8")
        subprocess.run(git + ["add", "."], check=True)
        subprocess.run(git + ["commit", "-qm", "base"], check=True)
        base = subprocess.check_output(git + ["rev-parse", "HEAD"], text=True).strip()

        (repo / "README.md").write_text("updated\n", encoding="utf-8")
        subprocess.run(git + ["commit", "-qam", "readme"], check=True)
        readme = subprocess.check_output(git + ["rev-parse", "HEAD"], text=True).strip()
        assert classify(base, readme, "pull_request", cwd=temp) == ("readme", True)

        (repo / "src/main.zov").write_text("updated\n", encoding="utf-8")
        subprocess.run(git + ["commit", "-qam", "code"], check=True)
        code = subprocess.check_output(git + ["rev-parse", "HEAD"], text=True).strip()
        assert classify(readme, code, "pull_request", cwd=temp) == ("full", True)
        assert classify(base, code, "push", cwd=temp) == ("full", True)
        assert classify("missing", code, "pull_request", cwd=temp) == ("full", False)


def main() -> int:
    if len(sys.argv) == 2 and sys.argv[1] == "--self-test":
        self_test()
        print("CI classifier tests passed")
        return 0
    if len(sys.argv) != 4:
        print("usage: classify-changes.py BASE_SHA HEAD_SHA EVENT", file=sys.stderr)
        return 2
    mode, trusted = classify(sys.argv[1], sys.argv[2], sys.argv[3])
    output = os.environ.get("GITHUB_OUTPUT")
    line = f"mode={mode}\ntrusted={str(trusted).lower()}\n"
    if output:
        with open(output, "a", encoding="utf-8") as stream:
            stream.write(line)
    else:
        sys.stdout.write(line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
