"""Group case studies for CI. Only known documentation changes narrow the run."""

import json
import sys
from pathlib import Path

SOURCE = Path("docs/examples/case_studies")
SLOW = {
    "materials_mobility_nexus",
    "scope_three_emissions",
    "time_varying_emissions",
}


def select(studies: set[Path], changes: set[Path]) -> set[Path]:
    """Fall back to every study for missing diffs, deletions or unknown inputs."""
    if not changes:
        return studies
    for path in changes - studies:
        if path.is_relative_to(SOURCE / "data"):
            return studies
        if not (path.is_relative_to("docs") and path.suffix in {".rst", ".md"}):
            return studies
    return studies & changes


def groups(paths: set[Path]) -> list[dict]:
    """Give each expensive solve a runner and batch the remaining notebooks."""
    batches = {}
    for path in sorted(paths):
        name = path.stem if path.stem in SLOW else "short"
        batches.setdefault(name, []).append(path.name)
    return [{"group": key, "files": files} for key, files in batches.items()]


def main() -> None:
    """Read NUL-delimited git paths from stdin and emit a JSON matrix."""
    studies = set(SOURCE.glob("*.ipynb"))
    if not studies:
        sys.exit("No case studies found")
    changes = {Path(p) for p in sys.stdin.read().split("\0") if p}
    print(json.dumps(groups(select(studies, changes))))


if __name__ == "__main__":
    main()
