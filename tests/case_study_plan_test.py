"""Regression checks for case-study scheduling."""

from pathlib import Path

import pytest

from tools.plan_case_studies import SOURCE, groups, select

LIGHT = SOURCE / "coffee.ipynb"
HEAVY = SOURCE / "time_varying_emissions.ipynb"
STUDIES = {LIGHT, HEAVY, SOURCE / "new.ipynb"}


@pytest.mark.parametrize(
    "change",
    [
        "src/energia/model.py",
        "pyproject.toml",
        "docs/conf.py",
        "docs/examples/case_studies/data/inputs.md",
        "docs/examples/case_studies/deleted.ipynb",
        ".github/workflows/case-studies.yml",
        "unknown",
    ],
)
def test_mixed_changes_run_everything(change):
    assert select(STUDIES, {LIGHT, Path(change)}) == STUDIES


def test_only_known_docs_allow_narrowing():
    prose = {Path("docs/index.rst")}
    assert select(STUDIES, set()) == STUDIES
    assert select(STUDIES, prose) == set()
    assert select(STUDIES, prose | {HEAVY}) == {HEAVY}


def test_batches_cover_each_study_once():
    batches = groups(STUDIES)
    assert sorted(name for batch in batches for name in batch["files"]) == sorted(
        path.name for path in STUDIES
    )
    assert any(batch["files"] == [HEAVY.name] for batch in batches)
