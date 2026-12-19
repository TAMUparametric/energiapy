"""Require Radon rank A/B for functions, including closures and methods."""

import ast
import hashlib
import json
import sys
from pathlib import Path

from radon.complexity import cc_visit_ast

# Each exception identifies the measured implementation. Changing its syntax
# invalidates the exception, even when the function keeps its original name.
MAX_COMPLEXITY = 10

baseline = json.loads(Path("tools/complexity_baseline.json").read_text())
# Preserve the Python 3.12 AST representation used for the baseline hashes.
dump_options = {"show_empty": True} if sys.version_info >= (3, 13) else {}
failures = []
for root in (Path("src"), Path("tools")):
    for path in sorted(root.rglob("*.py")):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            score = cc_visit_ast(node)[0].complexity
            if score <= MAX_COMPLEXITY:
                continue
            digest = hashlib.sha256(ast.dump(node, **dump_options).encode()).hexdigest()
            key = f"{path}:{node.name}"
            if digest != baseline.get(key):
                failures.append(f"{path}:{node.lineno} {node.name} scores {score}")
if failures:
    raise SystemExit("\n".join(failures))
