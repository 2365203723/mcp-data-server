from pathlib import Path
import re
import sqlite3

from mcp.server.fastmcp import FastMCP


mcp = FastMCP("data-query-server")


@mcp.tool()
def list_files(directory: str) -> list[str]:
    """List files in a directory, without recursion."""
    path = Path(directory)
    if not path.exists() or not path.is_dir():
        return [f"error: {directory} does not exist or is not a directory"]
    return [item.name for item in path.iterdir() if item.is_file()]


@mcp.tool()
def read_file(path: str, max_lines: int = 200) -> str:
    """Read a text file and return at most max_lines lines."""
    file_path = Path(path)
    if not file_path.exists():
        return f"error: file {path} does not exist"

    try:
        lines = []
        with file_path.open("r", encoding="utf-8", errors="replace") as handle:
            for index, line in enumerate(handle):
                if index >= max_lines:
                    lines.append(f"... [truncated, first {max_lines} lines only]")
                    break
                lines.append(line.rstrip("\n"))
        return "\n".join(lines)
    except Exception as exc:
        return f"read failed: {exc}"


@mcp.tool()
def search_in_files(directory: str, pattern: str, max_hits: int = 50) -> list[str]:
    """Search text files in a directory and return file:line:content matches."""
    path = Path(directory)
    if not path.exists() or not path.is_dir():
        return [f"error: {directory} does not exist or is not a directory"]

    try:
        regex = re.compile(pattern)
    except re.error as exc:
        return [f"regex error: {exc}"]

    hits = []
    for file_path in path.iterdir():
        if not file_path.is_file():
            continue

        try:
            with file_path.open("r", encoding="utf-8", errors="replace") as handle:
                for line_number, line in enumerate(handle, 1):
                    if regex.search(line):
                        hits.append(f"{file_path.name}:{line_number}:{line.rstrip()}")
                        if len(hits) >= max_hits:
                            return hits
        except Exception:
            continue

    return hits or ["no matches"]


@mcp.tool()
def query_sqlite(db_path: str, sql: str) -> str:
    """Run a read-only SELECT query against a SQLite database."""
    if not sql.strip().lower().startswith("select"):
        return "error: only SELECT queries are allowed"

    path = Path(db_path)
    if not path.exists():
        return f"error: database {db_path} does not exist"

    try:
        conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
        cur = conn.cursor()
        cur.execute(sql)
        rows = cur.fetchmany(100)
        cols = [description[0] for description in cur.description]
        conn.close()

        output = [" | ".join(cols)]
        output += [" | ".join(str(cell) for cell in row) for row in rows]
        if len(rows) == 100:
            output.append("... [first 100 rows only]")
        return "\n".join(output)
    except Exception as exc:
        return f"query failed: {exc}"


@mcp.tool()
def describe_table(db_path: str, table: str) -> str:
    """Return SQLite table column names and types."""
    if not re.match(r"^[A-Za-z_][A-Za-z0-9_]*$", table):
        return "error: invalid table name"

    try:
        conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
        cur = conn.cursor()
        cur.execute(f"PRAGMA table_info({table})")
        rows = cur.fetchall()
        conn.close()

        if not rows:
            return f"table {table} does not exist or is empty"
        return "\n".join(f"{row[1]} {row[2]}" for row in rows)
    except Exception as exc:
        return f"failed: {exc}"


if __name__ == "__main__":
    mcp.run(transport="stdio")
