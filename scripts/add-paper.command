#!/bin/bash
#
# LLMWiki_AIInfra — 논문 바로 올리기 (Mac)
#
#   더블클릭              : 파일 선택 창에서 PDF 고르기
#   터미널 인자로 PDF     : scripts/add-paper.command ~/Downloads/a.pdf ~/Downloads/b.pdf
#   터미널 인자로 arXiv   : scripts/add-paper.command 2309.06180 https://arxiv.org/abs/2205.14135
#
# inbox/ 에 넣고 → 커밋 → push 까지 한 번에. GitHub Actions 가 노트를 만들어 main 에 올리면
# Obsidian Git(또는 다음 실행 때의 git pull)이 보관소로 내려받습니다.

set -euo pipefail

ICLOUD_OBSIDIAN="$HOME/Library/Mobile Documents/iCloud~md~obsidian/Documents"
ROOT="$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null || echo "${DEST:-$ICLOUD_OBSIDIAN/LLMWiki_AIInfra}")"
[ -d "$ROOT/.git" ] || { echo "!! 보관소를 찾지 못했습니다: $ROOT (먼저 scripts/setup-mac.command 실행)"; exit 1; }
cd "$ROOT"
mkdir -p inbox

ARGS=("$@")
if [ ${#ARGS[@]} -eq 0 ]; then
  # 더블클릭: Finder 파일 선택 창 (여러 개 선택 가능)
  while IFS= read -r f; do [ -n "$f" ] && ARGS+=("$f"); done < <(osascript <<'OSA'
set picked to choose file with prompt "위키에 올릴 논문 PDF 를 고르세요" of type {"com.adobe.pdf"} with multiple selections allowed
set out to ""
repeat with f in picked
  set out to out & POSIX path of f & linefeed
end repeat
return out
OSA
)
fi
[ ${#ARGS[@]} -gt 0 ] || { echo "선택한 논문이 없습니다."; exit 0; }

ADDED=()
for a in "${ARGS[@]}"; do
  if [ -f "$a" ]; then
    case "$a" in *.pdf|*.PDF) ;; *) echo "!! PDF 가 아니라 건너뜀: $a"; continue ;; esac
    cp -p "$a" "inbox/$(basename "$a")"
    ADDED+=("inbox/$(basename "$a")")
  else
    printf -- '- %s\n' "$a" >> inbox/links.md   # arXiv ID / URL
    ADDED+=("$a")
  fi
done
[ ${#ADDED[@]} -gt 0 ] || exit 0

git add inbox
git commit -q -m "inbox: add ${#ADDED[@]} paper(s)" -m "$(printf -- '- %s\n' "${ADDED[@]}")"
git pull -q --no-rebase origin main
git push -q origin HEAD:main
echo "✅ 올렸습니다 (${#ADDED[@]}건). 몇 분 뒤 노트가 생깁니다:"
echo "   https://github.com/BancaKim/LLMWiki_AIInfra/actions"
