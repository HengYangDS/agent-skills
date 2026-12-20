#!/bin/bash
# read TSV: name<TAB>repo<TAB>subpath ; write one JSON per skill
set -u
W="$1"; C="$HOME/.skills-manager/bin/skills-manager-cli"
run_one() {
  name="$1"; repo="$2"; sub="$3"
  out="$W/dry/$name.json"
  [ -s "$out" ] && return 0
  "$C" skills set-source "$name" --git-url "https://github.com/$repo.git" --subpath "$sub" --dry-run --json >"$out" 2>"$W/dry/$name.err" || true
}
export -f run_one 2>/dev/null || true
while IFS=$'\t' read -r name repo sub; do
  [ -z "$name" ] && continue
  case "$repo" in github.com/*) continue;; esac
  echo "$name	$repo	$sub"
done < "$W/dryrun.tsv" | head -200 > "$W/dryrun-clean.tsv" # placeholder
