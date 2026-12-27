"""Release notes come from the dated changelog entry for the package."""

import json
import sys

import pytest

from tools.release_notes import check_release, main, release_notes

CURRENT = "## [2.5.0] - 2026-12-27\n\n### Fixed\n- Restore balances."
HISTORY = "\n\n## [2.4.1] - 2026-12-23\n\n- Previous release.\n"
LOG = "# Changelog\n\n" + CURRENT + HISTORY


def test_only_the_current_dated_entry_is_published():
    assert release_notes(LOG, "2.5.0") == CURRENT
    check_release("Energia 2.5.0", CURRENT.replace("\n", "\r\n") + "\r\nLinks", CURRENT)


@pytest.mark.parametrize(
    "section",
    ["## [Unreleased]\n\n", "## Unreleased\n\n- More changes.\n\n", "### UNRELEASED\n"],
)
def test_no_placeholder_anywhere_at_release(section):
    for changelog in (section + LOG, LOG + section):
        with pytest.raises(ValueError, match="Unreleased"):
            release_notes(changelog, "2.5.0")


def test_development_allows_only_a_populated_pending_section():
    pending = "## [Unreleased]\n\n### Added\n- New feature.\n\n"
    assert (
        release_notes(pending + CURRENT + HISTORY, "2.5.0", development=True) == CURRENT
    )
    with pytest.raises(ValueError, match="Unreleased"):
        release_notes(
            "## [Unreleased]\n\n" + CURRENT + HISTORY, "2.5.0", development=True
        )


@pytest.mark.parametrize(
    "first",
    [
        "",
        "## [2.5.0]\n\n- No date.",
        "## [2.5.0] - 2026-02-30\n\n- Invalid date.",
        "## [2.5.0] - 2026-12-27\n\n### Added",
        "## [2.5.1] - 2026-12-27\n\n- Wrong version.",
        CURRENT + "\n\n" + CURRENT,
    ],
)
def test_missing_empty_duplicate_or_stale_entry_fails(first):
    with pytest.raises(ValueError):
        release_notes(first + HISTORY, "2.5.0")


@pytest.mark.parametrize(
    ("name", "body"),
    [
        ("Energia [Unreleased]", CURRENT),
        ("Energia 2.5.0", CURRENT + "\n\n## UNRELEASED"),
        ("Energia 2.5.0", HISTORY),
        ("Energia 2.5.0", None),
    ],
)
def test_bad_github_release_cannot_reach_pypi(name, body):
    with pytest.raises(ValueError):
        check_release(name, body, CURRENT)


def test_version_bump_switches_ci_to_release_rules(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    project = '[project]\nversion = "2.5.0"\n'
    (tmp_path / "pyproject.toml").write_text(project)
    (tmp_path / "base.toml").write_text(project)
    (tmp_path / "CHANGELOG.md").write_text(
        "## [Unreleased]\n\n- Pending fix.\n\n" + CURRENT + HISTORY
    )
    monkeypatch.setattr(
        sys, "argv", ["release_notes.py", "--base-project", "base.toml"]
    )
    main()
    assert capsys.readouterr().out == CURRENT + "\n"
    (tmp_path / "base.toml").write_text('[project]\nversion = "2.4.1"\n')
    with pytest.raises(ValueError, match="Unreleased"):
        main()


def test_release_event_checks_the_actual_github_body(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "pyproject.toml").write_text('[project]\nversion = "2.5.0"\n')
    (tmp_path / "CHANGELOG.md").write_text(LOG)
    event = {
        "release": {"name": "Energia 2.5.0", "body": "## [Unreleased]\n" + CURRENT}
    }
    (tmp_path / "event.json").write_text(json.dumps(event))
    monkeypatch.setattr(
        sys, "argv", ["release_notes.py", "--release-event", "event.json"]
    )
    with pytest.raises(ValueError, match="Unreleased"):
        main()
