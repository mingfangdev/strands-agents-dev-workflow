"""Simple in-memory todo list implementation.

This is the Python port of `sample_ts_app/todo.ts`.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import List


@dataclass
class Todo:
    id: int
    task: str
    completed: bool = False


class TodoList:
    def __init__(self) -> None:
        self._todos: List[Todo] = []
        self._next_id: int = 1

    def add(self, task: str) -> Todo:
        todo = Todo(id=self._next_id, task=task, completed=False)
        self._next_id += 1
        self._todos.append(todo)
        return todo

    def toggle(self, todo_id: int) -> None:
        for todo in self._todos:
            if todo.id == todo_id:
                todo.completed = not todo.completed
                break

    def get_all(self) -> List[Todo]:
        return list(self._todos)


def _demo() -> None:
    todos = TodoList()
    first = todos.add("Write Python port")
    second = todos.add("Test the todo list")
    print("Initial:", todos.get_all())
    todos.toggle(first.id)
    print("After toggle first:", todos.get_all())
    todos.toggle(second.id)
    print("After toggle second:", todos.get_all())


if __name__ == "__main__":
    _demo()


