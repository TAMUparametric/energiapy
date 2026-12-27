#!/usr/bin/env bash
# Only copy a successful release run's validated files. Never execute its code.
set -euo pipefail

fail() { echo "$*" >&2; exit 1; }
run_id=${1:?Expected a Publish to PyPI run ID}
[[ $run_id =~ ^[0-9]+$ ]] || fail "Invalid run ID"
api="repos/${GH_REPO:?}"
run=$(gh api "$api/actions/runs/$run_id")
tag=$(jq -er --arg repo "$GH_REPO" '
    select(.repository.full_name == $repo and .path == ".github/workflows/release.yml"
        and .event == "release" and .conclusion == "success") | .head_branch
' <<< "$run") || fail "Expected a successful Publish to PyPI release run"
[[ $tag =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]] || fail "Invalid release tag"
commit=$(gh api "$api/commits/$tag" --jq .sha)
[[ $commit == "$(jq -r .head_sha <<< "$run")" ]] || fail "Release tag moved"
release=$(gh api "$api/releases/tags/$tag")
jq -e --arg tag "$tag" '.tag_name == $tag and .draft == false' <<< "$release" >/dev/null ||
    fail "Expected a published release for $tag"

work=$(mktemp -d "${RUNNER_TEMP:?}/release-assets.XXXXXXXX")
cd "$work"
gh run download "$run_id" --name energiapy-distributions --dir dist
curl -fsSL --retry 5 --retry-all-errors "https://pypi.org/pypi/energiapy/$tag/json" > pypi.json

verify_download() {
    gh release download "$tag" --pattern "$1" --output - | cmp "dist/$1" - ||
        fail "GitHub asset does not match the validated file $1"
}

# Check both files and all existing assets before making any changes.
missing=()
for name in "energiapy-$tag-py3-none-any.whl" "energiapy-$tag.tar.gz"; do
    [[ -f dist/$name && ! -L dist/$name ]] || fail "Missing distribution $name"
    digest=$(jq -er --arg tag "$tag" --arg name "$name" '
        select(.info.version == $tag) | .urls[]
        | select(.filename == $name and .yanked == false) | .digests.sha256
    ' pypi.json) || fail "Missing PyPI file $name"
    [[ $digest =~ ^[0-9a-f]{64}$ ]] || fail "Invalid SHA-256 for $name"
    echo "$digest  dist/$name" | sha256sum --check -
    if jq -e --arg name "$name" 'any(.assets[]; .name == $name)' <<< "$release" >/dev/null; then
        verify_download "$name"
    else
        missing+=("dist/$name")
    fi
done

if (( ${#missing[@]} )); then
    gh release upload "$tag" "${missing[@]}"
    for file in "${missing[@]}"; do
        verify_download "${file#dist/}"
    done
fi
