"""Exercise the release job with offline GitHub and PyPI responses."""

import hashlib
import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

# The release job runs on Ubuntu and uses the runner's command-line tools.
pytestmark = pytest.mark.skipif(
    not all(shutil.which(tool) for tool in ("bash", "jq", "sha256sum", "cmp")),
    reason="Release asset checks require Bash, jq, sha256sum and cmp",
)

SCRIPT = Path(__file__).resolve().parents[1] / "tools" / "attach_release_assets.sh"
WHEEL = "energiapy-2.5.0-py3-none-any.whl"
SOURCE = "energiapy-2.5.0.tar.gz"


@pytest.fixture
def job(tmp_path):
    """Keep test uploads local and capture each attempted write."""
    repo = "TAMUparametric/energiapy"
    original = tmp_path / "original"
    original.mkdir()
    (tmp_path / "assets").mkdir()
    for name in (WHEEL, SOURCE):
        (original / name).write_text(name)
    run = {
        "path": ".github/workflows/release.yml",
        "event": "release",
        "conclusion": "success",
        "head_branch": "2.5.0",
        "head_sha": "a" * 40,
        "repository": {"full_name": repo},
    }
    (tmp_path / "gh").write_text(
        """#!/bin/bash
set -eu
case "$1 $2" in
    "api repos/$GH_REPO/actions/runs/42") cat "$FIXTURE/run.json" ;;
    "api repos/$GH_REPO/commits/2.5.0") printf '%040d\\n' 0 | tr 0 a ;;
    "api repos/$GH_REPO/releases/tags/2.5.0") cat "$FIXTURE/release.json" ;;
    "run download") cp -r "$FIXTURE/original" dist ;;
    "release upload")
        [[ $3 == 2.5.0 ]]
        shift 3
        for file in "$@"; do
            echo "$file" >> "$FIXTURE/writes"
            cp "$file" "$FIXTURE/assets/"
        done ;;
    "release download")
        [[ "$4" == --pattern && "$6" == --output && "$7" == - ]]
        cat "$FIXTURE/assets/$5" ;;
    *) exit 2 ;;
esac
"""
    )
    (tmp_path / "curl").write_text('#!/bin/bash\ncat "$FIXTURE/pypi.json"\n')
    for command in ("curl", "gh"):
        (tmp_path / command).chmod(0o700)

    def execute(*, existing=(), corrupt=None, draft=False, **changes):
        (tmp_path / "run.json").write_text(json.dumps(run | changes))
        urls = []
        assets = []
        for name in (WHEEL, SOURCE):
            digest = hashlib.sha256((original / name).read_bytes()).hexdigest()
            urls.append(
                {"filename": name, "digests": {"sha256": digest}, "yanked": False}
            )
            if name in existing:
                data = "different" if name == corrupt else name
                (tmp_path / "assets" / name).write_text(data)
                assets.append({"name": name, "state": "uploaded"})
        if corrupt and corrupt not in existing:
            (original / corrupt).write_text("different")
        pypi = {"info": {"version": "2.5.0"}, "urls": urls}
        release = {"tag_name": "2.5.0", "draft": draft, "assets": assets}
        (tmp_path / "pypi.json").write_text(json.dumps(pypi))
        (tmp_path / "release.json").write_text(json.dumps(release))
        return subprocess.run(
            ["bash", SCRIPT, "42"],
            cwd=tmp_path,
            env={
                "PATH": f"{tmp_path}:{os.environ['PATH']}",
                "GH_REPO": repo,
                "FIXTURE": str(tmp_path),
                "RUNNER_TEMP": str(tmp_path),
            },
            capture_output=True,
            text=True,
        )

    return execute


@pytest.mark.parametrize("existing", [(), (WHEEL,), (WHEEL, SOURCE)])
def test_add_only_missing_distributions(tmp_path, job, existing):
    result = job(existing=existing)
    assert result.returncode == 0, result.stderr
    writes = tmp_path / "writes"
    uploaded = writes.read_text().splitlines() if writes.exists() else []
    assert uploaded == [
        f"dist/{name}" for name in (WHEEL, SOURCE) if name not in existing
    ]


@pytest.mark.parametrize(
    "invalid",
    [
        {"event": "pull_request"},
        {"path": ".github/workflows/another.yml"},
        {"conclusion": "failure"},
        {"head_branch": "main"},
        {"repository": {"full_name": "another/project"}},
        {"draft": True},
        {"head_sha": "b" * 40},
        {"corrupt": SOURCE},
        {"existing": (SOURCE,), "corrupt": SOURCE},
    ],
)
def test_stop_before_upload_on_mismatch(tmp_path, job, invalid):
    result = job(**invalid)
    assert result.returncode != 0
    assert not (tmp_path / "writes").exists()
