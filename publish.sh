#!/usr/bin/env bash
# 完成動画を videos ブランチに置き、外から読めるURLを表示する。
# videos ブランチは毎回つくり直し、直近 KEEP 本だけを残す(リポジトリが太らないように)。
# 使い方: ./publish.sh out/<slug>/<slug>.mp4 ...
set -euo pipefail
cd "$(dirname "$0")"; ROOT=$PWD; KEEP=${KEEP:-12}
url=$(git remote get-url origin)
name=$(echo "$url" | sed -E 's#\.git$##; s#.*[:/]([^/]+/[^/]+)$#\1#')
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
mkdir "$tmp/v"
if git fetch -q --depth 1 origin videos 2>/dev/null; then git archive FETCH_HEAD | tar x -C "$tmp/v"; fi
day=$(TZ=Asia/Tokyo date +%Y%m%d)
for f in "$@"; do cp "$f" "$tmp/v/$day-$(basename "$f")"; done
(cd "$tmp/v" && ls -1 *.mp4 | sort -r | tail -n +$((KEEP + 1)) | xargs -r rm --)
export GIT_INDEX_FILE="$tmp/index"
git --work-tree="$tmp/v" add -A -f .
c=$(git commit-tree "$(git write-tree)" -m "videos $day")
unset GIT_INDEX_FILE
git push -q -f origin "$c:refs/heads/videos"
for f in "$@"; do echo "https://raw.githubusercontent.com/$name/videos/$day-$(basename "$f")"; done
