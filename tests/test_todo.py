import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import todo


class TodoTest(unittest.TestCase):
    def test_add_and_complete(self):
        tasks = []
        todo.add(tasks, "buy milk")
        todo.add(tasks, "write tests")
        todo.complete(tasks, 2)
        self.assertEqual(todo.render(tasks), "1. [ ] buy milk\n2. [x] write tests")

    def test_clear_removes_done_tasks(self):
        tasks = [{"text": "a", "done": True}, {"text": "b", "done": False}]
        todo.clear(tasks)
        self.assertEqual(todo.render(tasks), "1. [ ] b")

    def test_tasks_survive_a_save(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "todo.json"
            self.assertEqual(todo.load(path), [])
            todo.save(path, [{"text": "a", "done": True}])
            self.assertEqual(todo.load(path), [{"text": "a", "done": True}])


if __name__ == "__main__":
    unittest.main()
