import contextlib
import io
import json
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


class CommandLineTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "todo.json"
        os.environ["TODO_FILE"] = str(self.path)
        self.addCleanup(os.environ.pop, "TODO_FILE")

    def run_todo(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = todo.main(list(argv))
        return code, out.getvalue()

    def test_list_shows_the_due_date_after_the_text(self):
        self.assertEqual(self.run_todo("add", "pay rent", "--due", "2027-01-31")[0], 0)
        self.assertEqual(self.run_todo("list"), (0, "1. [ ] pay rent (due 2027-01-31)\n"))

    def test_add_refuses_an_invalid_due_date(self):
        for due in ["2027-02-30", "31/01/2027", "tomorrow", "2027-1-31"]:
            with self.subTest(due=due):
                self.assertEqual(self.run_todo("add", "pay rent", "--due", due)[0], 2)
                self.assertFalse(self.path.exists())

    def test_existing_files_and_undated_tasks_work_as_before(self):
        self.path.write_text(json.dumps([{"text": "buy milk", "done": True}]))
        self.run_todo("add", "write tests")
        self.run_todo("add", "pay rent", "--due", "2027-01-31")
        self.assertEqual(
            self.run_todo("list"),
            (0, "1. [x] buy milk\n2. [ ] write tests\n3. [ ] pay rent (due 2027-01-31)\n"),
        )
        self.assertEqual(json.loads(self.path.read_text())[:2], [
            {"text": "buy milk", "done": True},
            {"text": "write tests", "done": False},
        ])


if __name__ == "__main__":
    unittest.main()
