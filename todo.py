"""A to-do list on the command line: add <text> [--due YYYY-MM-DD], list, done <number>."""

import json
import os
import sys
from datetime import date
from pathlib import Path


def load(path: Path) -> list[dict]:
    return json.loads(path.read_text()) if path.exists() else []


def save(path: Path, tasks: list[dict]) -> None:
    path.write_text(json.dumps(tasks, indent=2) + "\n")


def is_date(text: str) -> bool:
    """True for a real calendar date written as YYYY-MM-DD."""
    try:
        return date.fromisoformat(text).isoformat() == text
    except ValueError:
        return False


def add(tasks: list[dict], text: str, due: str | None = None) -> None:
    task = {"text": text, "done": False}
    if due is not None:
        task["due"] = due
    tasks.append(task)


def complete(tasks: list[dict], number: int) -> None:
    """Mark a task done. Numbers start at 1, as `list` shows them."""
    tasks[number - 1]["done"] = True


def render(tasks: list[dict]) -> str:
    return "\n".join(
        f"{i}. [{'x' if t['done'] else ' '}] {t['text']}" + (f" (due {t['due']})" if "due" in t else "")
        for i, t in enumerate(tasks, 1)
    )


def main(argv: list[str]) -> int:
    path = Path(os.environ.get("TODO_FILE", "todo.json"))
    tasks = load(path)
    match argv:
        case ["add", text]:
            add(tasks, text)
        case ["add", text, "--due", due]:
            if not is_date(due):
                print(f"invalid due date {due!r}: use YYYY-MM-DD", file=sys.stderr)
                return 2
            add(tasks, text, due)
        case ["done", number]:
            complete(tasks, int(number))
        case ["list"]:
            print(render(tasks))
            return 0
        case _:
            print(__doc__, file=sys.stderr)
            return 2
    save(path, tasks)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
