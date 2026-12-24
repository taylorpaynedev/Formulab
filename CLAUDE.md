# Project rules

## Tests
- Every new piece of functionality gets unit tests in `tests/` before the work is done.
- Bug fixes get a test that fails without the fix.
- Run `pytest` and make sure it passes, including the 60% coverage gate in `pytest.ini`, before reporting a change as done.
- `gui.py` is excluded from coverage. Put logic that can be tested in `formulas.py`, `operations.py`, or another non-GUI module, and keep the GUI as thin wiring around it.

## Git

- Do not add a `Co-Authored-By` line naming Claude or any AI to commit messages, and do not add "Generated with Claude Code" or similar attribution to pull request descriptions.
