"""`python -m pipeline.checks` returns a non-zero code as soon as a violation exists (CONSIGNE 11: a violation blocks).

Written before the code. The test calls the function: it does not rerun the checks on the model and writes nothing.
"""
import ast
from pathlib import Path

import pipeline.checks as C

V = {"rule": "platform_horizontal", "object": "x", "value": 0.2, "limit": 0.01, "detail": ""}


def test_exit_code(capsys):
    assert C.main(lambda: []) == 0
    assert C.main(lambda: [V]) == 1
    assert C.main(lambda: [V, {**V, "rule": "slope_max"}]) == 1
    out = capsys.readouterr().out
    assert "2 violations" in out and "slope_max" in out


def test_module_exits_with_this_code():
    """`__main__.py` passes the code to sys.exit (otherwise the command returns 0 even with a violation)."""
    src = (Path(C.__file__).parent / "__main__.py").read_text()
    calls = [n for n in ast.walk(ast.parse(src)) if isinstance(n, ast.Call) and getattr(n.func, "attr", None) == "exit"]
    assert calls and any(isinstance(a.args[0], ast.Call) and getattr(a.args[0].func, "id", None) == "main"
                          for a in calls)
