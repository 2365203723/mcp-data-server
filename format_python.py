from __future__ import annotations

import argparse
import ast
import importlib.util
import subprocess
import sys
import tokenize
from pathlib import Path


SKIP_DIRS = {
    ".git",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    ".venv",
    "__pycache__",
    "build",
    "dist",
    "node_modules",
    "venv",
}


def iter_python_files(paths: list[str]) -> list[Path]:
    files: list[Path] = []

    for raw_path in paths:
        path = Path(raw_path).resolve()
        if path.is_file() and path.suffix == ".py":
            files.append(path)
            continue

        if not path.is_dir():
            print(f"skip missing path: {path}", file=sys.stderr)
            continue

        for file_path in path.rglob("*.py"):
            if any(part in SKIP_DIRS for part in file_path.parts):
                continue
            files.append(file_path.resolve())

    return sorted(set(files))


def read_python_source(path: Path) -> str:
    with tokenize.open(path) as handle:
        return handle.read()


def find_syntax_errors(files: list[Path]) -> list[str]:
    errors: list[str] = []

    for file_path in files:
        try:
            ast.parse(read_python_source(file_path), filename=str(file_path))
        except SyntaxError as exc:
            line = exc.lineno or 0
            column = exc.offset or 0
            errors.append(f"{file_path}:{line}:{column}: {exc.msg}")
        except UnicodeDecodeError as exc:
            errors.append(f"{file_path}: encoding error: {exc}")

    return errors


def run_black(files: list[Path], check_only: bool, line_length: int) -> int:
    if importlib.util.find_spec("black") is None:
        print(
            "black is not installed. Run: python -m pip install black", file=sys.stderr
        )
        return 1

    command = [
        sys.executable,
        "-m",
        "black",
        "--line-length",
        str(line_length),
    ]
    if check_only:
        command.append("--check")
    command.extend(str(file_path) for file_path in files)

    return subprocess.run(command, check=False).returncode


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Check and format Python files.")
    parser.add_argument(
        "paths",
        nargs="*",
        default=["."],
        help="Files or directories to process. Defaults to the current directory.",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Check formatting without changing files.",
    )
    parser.add_argument(
        "--line-length",
        type=int,
        default=88,
        help="Maximum line length for black. Defaults to 88.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    files = iter_python_files(args.paths)

    if not files:
        print("No Python files found.")
        return 0

    syntax_errors = find_syntax_errors(files)
    if syntax_errors:
        print("Syntax errors found. Fix these locations first:", file=sys.stderr)
        for error in syntax_errors:
            print(f"  {error}", file=sys.stderr)
        return 1

    return run_black(files, args.check, args.line_length)


if __name__ == "__main__":
    raise SystemExit(main())
