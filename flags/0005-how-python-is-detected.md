# 0005 "Uses Python" means a Mojo file imports Mojo's python module
status: approved
code: .github/scripts/check_no_python.py

Assumed: the check reads `.mojo` files and fails on an import of, or reference to, the `python` module.
Alternative: also inspect built programs for a loaded Python interpreter.
Why: the import is how Mojo code normally reaches Python, and there is no built framework to inspect yet. It would miss Python reached through a direct C call.
