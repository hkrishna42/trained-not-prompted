#!/usr/bin/env bash
# Install the third-party skills this project uses, at the exact commits that were reviewed.
# Run it once, by hand, from the repository root BEFORE ./h init (Hari, not an agent).
# It copies only the listed skill folders into .claude/skills/ and writes .claude/skills/VENDOR.lock.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
DEST=.claude/skills
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
LOCK="$DEST/VENDOR.lock"
: > "$LOCK.new"

# repo | pinned commit | space-separated "path-in-repo:skill-name" pairs
SOURCES=(
"Orchestra-Research/AI-Research-SKILLs|773a52944ba4747a18bd4ae9ade53fff041adcbc|20-ml-paper-writing/ml-paper-writing:ml-paper-writing 06-post-training/grpo-rl-training:grpo-rl-training 12-inference-serving/vllm:vllm"
"K-Dense-AI/scientific-agent-skills|157fc7be3a4b6784821be0b58fa19d69b26990e0|skills/peer-review:peer-review skills/scientific-critical-thinking:scientific-critical-thinking skills/statistical-analysis:statistical-analysis skills/hypothesis-generation:hypothesis-generation skills/citation-management:citation-management skills/stable-baselines3:stable-baselines3 skills/statsmodels:statsmodels"
"Alexyskoutnev/research-skills|3c71e68c0fb52c271c4b922c6b8b2def4ed4fcc0|results-writing:results-writing sentence-audit:sentence-audit intro-related-writing:intro-related-writing abstract-writing:abstract-writing"
"skousik/claude-skills|9dbdf629e9aa86397836d65f7c8d3373b220355f|skills/proofreading:proofreading skills/figure-making:figure-making"
"vast-ai/vast-cli|cb79df860b9decfbba3edaaa594fa2ee20095e09|vastai/SKILL.md:vastai"
)

tree_sha() { (cd "$1" && find . -type f | LC_ALL=C sort | while read -r f; do sha256sum "$f"; done | sha256sum | cut -c1-16); }

for entry in "${SOURCES[@]}"; do
  IFS='|' read -r repo sha pairs <<<"$entry"
  work="$TMP/$(echo "$repo" | tr '/' '_')"
  git clone --quiet --filter=blob:none --no-checkout "https://github.com/$repo.git" "$work"
  paths=()
  for pair in $pairs; do paths+=("${pair%%:*}"); done
  git -C "$work" sparse-checkout set --no-cone "${paths[@]}" LICENSE LICENSE.md >/dev/null
  git -C "$work" checkout --quiet "$sha"
  [ "$(git -C "$work" rev-parse HEAD)" = "$sha" ] || { echo "commit mismatch for $repo" >&2; exit 1; }
  for pair in $pairs; do
    src="$work/${pair%%:*}"; name="${pair##*:}"
    [ -e "$src" ] || { echo "$repo: ${pair%%:*} not found at $sha" >&2; exit 1; }
    rm -rf "${DEST:?}/$name"; mkdir -p "$DEST/$name"
    if [ -d "$src" ]; then cp -R "$src/." "$DEST/$name/"; else cp "$src" "$DEST/$name/SKILL.md"; fi
    for lic in LICENSE LICENSE.md; do [ -f "$work/$lic" ] && cp "$work/$lic" "$DEST/$name/LICENSE.upstream"; done
    printf '%s\t%s\t%s\t%s\n' "$name" "$repo" "$sha" "$(tree_sha "$DEST/$name")" >> "$LOCK.new"
    echo "installed $name  ($repo @ ${sha:0:10})"
  done
done
mv "$LOCK.new" "$LOCK"
echo "Wrote $LOCK. Compare it with the table in docs/SKILLS.md, then commit."
