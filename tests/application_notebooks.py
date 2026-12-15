"""Run application models for numerical tests. Jupyter display is checked separately."""

import json
from pathlib import Path

from matplotlib import pyplot as plt


def run_application(name, tmp_path, monkeypatch):
    """Run a checked-in notebook's Python cells in order without opening GUI windows."""
    examples = Path(__file__).resolve().parents[1] / "docs/examples/case_studies"
    path = examples / f"{name}.ipynb"
    cells = json.loads(path.read_text(encoding="utf-8"))["cells"]
    namespace = {"__name__": "__main__"}
    existing = set(plt.get_fignums())
    with monkeypatch.context() as patch, plt.rc_context(), plt.ioff():
        patch.chdir(tmp_path)
        patch.setattr(plt, "show", lambda: None)
        try:
            for cell in cells:
                if cell["cell_type"] == "code":
                    source = "".join(cell["source"])
                    filename = f"{path.name}#{cell['id']}"
                    exec(compile(source, filename, "exec"), namespace)
        finally:
            for number in set(plt.get_fignums()) - existing:
                plt.close(number)
    return namespace
