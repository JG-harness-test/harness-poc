"""A to-do list on the command line: add <text>, list, done <number>."""

import json
import os
import sys
from pathlib import Path


def load(path: Path) -> list[dict]:
    return json.loads(path.read_text()) if path.exists() else []


def save(path: Path, tasks: list[dict]) -> None:
    path.write_text(json.dumps(tasks, indent=2) + "\n")


def add(tasks: list[dict], text: str) -> None:
    tasks.append({"text": text, "done": False})


def complete(tasks: list[dict], number: int) -> None:
    """Mark a task done. Numbers start at 1, as `list` shows them."""
    if not 1 <= number <= len(tasks):
        raise ValueError(f"no task number {number}: choose from 1 to {len(tasks)}")
    tasks[number - 1]["done"] = True


def render(tasks: list[dict]) -> str:
    return "\n".join(f"{i}. [{'x' if t['done'] else ' '}] {t['text']}" for i, t in enumerate(tasks, 1))


def main(argv: list[str]) -> int:
    path = Path(os.environ.get("TODO_FILE", "todo.json"))
    tasks = load(path)
    match argv:
        case ["add", text]:
            add(tasks, text)
        case ["done", number]:
            try:
                complete(tasks, int(number))
            except ValueError as error:
                print(error, file=sys.stderr)
                return 2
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
