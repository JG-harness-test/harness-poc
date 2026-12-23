import contextlib
import io
import os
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

    def test_tasks_survive_a_save(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "todo.json"
            self.assertEqual(todo.load(path), [])
            todo.save(path, [{"text": "a", "done": True}])
            self.assertEqual(todo.load(path), [{"text": "a", "done": True}])

    def test_done_refuses_numbers_outside_the_list(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "todo.json"
            todo.save(path, [{"text": "a", "done": False}, {"text": "b", "done": False}])
            before = path.read_text()
            os.environ["TODO_FILE"] = str(path)
            self.addCleanup(os.environ.pop, "TODO_FILE", None)
            for number in ["0", "-1", "3"]:
                with self.subTest(number=number):
                    stderr = io.StringIO()
                    with contextlib.redirect_stderr(stderr):
                        status = todo.main(["done", number])
                    self.assertEqual(status, 2)
                    self.assertIn(number, stderr.getvalue())
                    self.assertEqual(path.read_text(), before)


if __name__ == "__main__":
    unittest.main()
