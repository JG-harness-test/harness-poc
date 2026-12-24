# harness-poc

A small to-do list in Python, used as the target repository for testing coding agents.
It is a throwaway: issues and pull requests here may be opened by agents.

```shell
python3 todo.py add "buy milk"
python3 todo.py add "pay rent" --due 2027-01-31
python3 todo.py list
python3 todo.py done 1
python3 -m unittest discover tests
```

Tasks are kept in `todo.json`, or in the file `TODO_FILE` names. Python 3.11 or later,
standard library only.
