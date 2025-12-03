from __future__ import annotations
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import List, Optional
import json
import argparse
import sys
print("test code.py loaded")

#!/usr/bin/env python3
"""
Sample Python script: a minimal in-memory task manager with JSON persistence and CLI.
Save as code.py and run: python code.py --help
"""



DATA_FILE = Path.home() / ".sample_tasks.json"


@dataclass
class Task:
    id: int
    title: str
    done: bool = False

    @staticmethod
    def from_dict(d: dict) -> "Task":
        return Task(id=int(d["id"]), title=str(d["title"]), done=bool(d.get("done", False)))


class TaskManager:
    def __init__(self, storage: Path = DATA_FILE):
        self.storage = storage
        self.tasks: List[Task] = []
        self._load()

    def _load(self) -> None:
        if not self.storage.exists():
            self.tasks = []
            return
        try:
            data = json.loads(self.storage.read_text(encoding="utf-8"))
            self.tasks = [Task.from_dict(item) for item in data]
        except Exception:
            self.tasks = []

    def _save(self) -> None:
        self.storage.write_text(json.dumps([asdict(t) for t in self.tasks], indent=2), encoding="utf-8")

    def list(self, show_all: bool = True) -> List[Task]:
        return self.tasks if show_all else [t for t in self.tasks if not t.done]

    def add(self, title: str) -> Task:
        next_id = max([t.id for t in self.tasks], default=0) + 1
        t = Task(id=next_id, title=title)
        self.tasks.append(t)
        self._save()
        return t

    def remove(self, task_id: int) -> bool:
        for i, t in enumerate(self.tasks):
            if t.id == task_id:
                del self.tasks[i]
                self._save()
                return True
        return False

    def mark_done(self, task_id: int) -> bool:
        for t in self.tasks:
            if t.id == task_id:
                t.done = True
                self._save()
                return True
        return False


def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Simple task manager (sample code)")
    sub = p.add_subparsers(dest="cmd", required=False)

    sub.add_parser("list", help="List tasks")

    a = sub.add_parser("add", help="Add a new task")
    a.add_argument("title", nargs="+", help="Task title")

    r = sub.add_parser("remove", help="Remove a task by id")
    r.add_argument("id", type=int, help="Task id")

    d = sub.add_parser("done", help="Mark task done by id")
    d.add_argument("id", type=int, help="Task id")

    p.add_argument("--no-all", action="store_true", help="List only incomplete tasks")
    return p.parse_args(argv)


def main(argv: Optional[List[str]] = None) -> int:
    args = parse_args(argv)
    manager = TaskManager()
    if args.cmd == "add":
        title = " ".join(args.title)
        t = manager.add(title)
        print(f"Added: [{t.id}] {t.title}")
        return 0
    if args.cmd == "remove":
        ok = manager.remove(args.id)
        print("Removed" if ok else "Not found")
        return 0 if ok else 2
    if args.cmd == "done":
        ok = manager.mark_done(args.id)
        print("Marked done" if ok else "Not found")
        return 0 if ok else 2

    # default: list
    show_all = not getattr(args, "no_all", False)
    tasks = manager.list(show_all=show_all)
    if not tasks:
        print("No tasks.")
        return 0
    for t in tasks:
        status = "✓" if t.done else " "
        print(f"[{t.id}] [{status}] {t.title}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))