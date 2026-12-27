"""Print the package's dated changelog entry for use with gh release create."""

import argparse
import json
import re
import tomllib
from datetime import date
from pathlib import Path

PENDING = re.compile(r"\bunreleased\b", re.IGNORECASE)


def has_changes(section: str) -> bool:
    """Require content beyond headings and whitespace."""
    return any(
        line.strip() and not line.lstrip().startswith("#")
        for line in section.splitlines()
    )


def dated_entries(changelog: str, *, development: bool) -> list[str]:
    """Allow pending changes only above the current entry between releases."""
    preamble, *entries = re.split(r"(?m)^##[ \t]+", changelog)
    if (
        development
        and entries
        and entries[0].partition("\n")[0].strip() == "[Unreleased]"
    ):
        pending = entries.pop(0).partition("\n")[2]
        if not has_changes(pending) or PENDING.search(pending):
            msg = "Remove the empty or repeated Unreleased section."
            raise ValueError(msg)
    if PENDING.search(preamble) or any(PENDING.search(entry) for entry in entries):
        msg = "Move Unreleased changes into the dated release entry before publishing."
        raise ValueError(msg)
    return entries


def release_notes(changelog: str, version: str, *, development: bool = False) -> str:
    """Extract the first entry and verify its version, date and content."""
    entries = dated_entries(changelog, development=development)
    prefix = f"[{version}] - "
    if not entries or not entries[0].startswith(prefix):
        msg = f"The first release must be ## [{version}] - YYYY-MM-DD."
        raise ValueError(msg)
    heading, _, body = entries[0].partition("\n")
    published = date.fromisoformat(heading.removeprefix(prefix))
    if heading != prefix + published.isoformat() or not has_changes(body):
        msg = f"Use an ISO date and include changes for {version}."
        raise ValueError(msg)
    if any(entry.startswith(f"[{version}]") for entry in entries[1:]):
        msg = f"Found multiple entries for {version}."
        raise ValueError(msg)
    return f"## {entries[0].strip()}"


def check_release(name: str | None, body: str | None, notes: str) -> None:
    """Allow additional links but require the complete entry in GitHub's release."""
    if PENDING.search(name or "") or PENDING.search(body or ""):
        msg = "Remove Unreleased from the GitHub release title and notes."
        raise ValueError(msg)
    if notes not in (body or "").replace("\r\n", "\n"):
        msg = "Include the complete output of tools/release_notes.py in the GitHub release."
        raise ValueError(msg)


def project_version(path: Path) -> str:
    """Read the package version without installing the project."""
    return tomllib.loads(path.read_text(encoding="utf-8"))["project"]["version"]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--base-project",
        type=Path,
        help="Compare versions in documentation CI",
    )
    mode.add_argument(
        "--release-event",
        type=Path,
        help="Check a GitHub release event before PyPI",
    )
    args = parser.parse_args()
    version = project_version(Path("pyproject.toml"))
    changelog = Path("CHANGELOG.md").read_text(encoding="utf-8")
    development = (
        args.base_project is not None and project_version(args.base_project) == version
    )
    notes = release_notes(changelog, version, development=development)
    if args.release_event:
        release = json.loads(args.release_event.read_text(encoding="utf-8"))["release"]
        check_release(release.get("name"), release.get("body"), notes)
    print(notes)


if __name__ == "__main__":
    try:
        main()
    except ValueError as error:
        raise SystemExit(str(error)) from error
