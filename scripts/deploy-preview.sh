#!/bin/bash
# Publish this tree to the unlisted GitHub Pages preview host.
# NEVER pushes to Ishmail1/bmt-website main.
# NEVER changes GitHub Pages settings on Ishmail1/bmt-website.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
HOST_REPO="$(tr -d '[:space:]' < "$ROOT/scripts/preview-host.txt")"
if [[ ! "$HOST_REPO" =~ ^w-[0-9a-f]{32}$ ]]; then
  echo "unexpected preview host repo name: $HOST_REPO" >&2
  exit 1
fi
BASE="/$HOST_REPO"
ORIGIN="https://ishmail1.github.io/$HOST_REPO"
DEST="$(mktemp -d)"
cleanup() { rm -rf "$DEST"; }
trap cleanup EXIT

python3 "$ROOT/scripts/apply-preview-guards.py" \
  --source "$ROOT" \
  --dest "$DEST" \
  --base "$BASE" \
  --origin "$ORIGIN"

WORKDIR="$(mktemp -d)"
trap 'rm -rf "$DEST" "$WORKDIR"' EXIT
git clone --depth 1 "https://github.com/Ishmail1/${HOST_REPO}.git" "$WORKDIR/host"
# Replace published files with the fresh preview build (keep .git).
find "$WORKDIR/host" -mindepth 1 -maxdepth 1 ! -name '.git' -exec rm -rf {} +
cp -a "$DEST"/. "$WORKDIR/host/"
cd "$WORKDIR/host"
git add -A
if git diff --cached --quiet; then
  echo "preview host already up to date"
  exit 0
fi
git -c user.name="BMT preview deploy" -c user.email="preview-deploy@users.noreply.github.com" \
  commit -m "Update private noindex preview"
git push origin HEAD:main
echo "published $ORIGIN/"
