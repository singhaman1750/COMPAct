#!/usr/bin/env bash
# Download the optimiser as it was when the paper was submitted (commit 1ef7605,
# 2025-09-17) and its stored results into a folder, and check every file.
# Usage: fetch_paper_version.sh <checksum list> <target folder>
set -euo pipefail
LIST=$(realpath "$1")
TARGET=$2
BASE=https://raw.githubusercontent.com/singhaman1750/COMPAct/1ef760590b35be0c1c677a496d20da146acf52ec
mkdir -p "$TARGET"
cd "$TARGET"
while read -r _ file; do
  mkdir -p "$(dirname "$file")"
  curl -fsSL --retry 10 --retry-all-errors --retry-delay 3 --max-time 120 -o "$file" "$BASE/$file"
done < "$LIST"
sha256sum --quiet --check "$LIST"
echo "paper version: $(wc -l < "$LIST") files, checksums OK"
