#!/bin/bash
#
# LLMWiki_AIInfra — macOS 자동 세팅 스크립트
# 더블클릭(또는 터미널 실행)하면:
#   1) iCloud Drive 의 Obsidian 폴더에 저장소를 클론(있으면 최신화)
#   2) Finder 에서 폴더를 열고, Obsidian 으로 보관소(vault) 열기를 시도
#   3) 남은 단계(플러그인 설치·Obsidian Git 설정)를 안내
#
# 사용자 Mac 에서 실행하세요. (Claude 는 클라우드에서 동작하므로 직접 실행 불가)
# 저장소가 비공개라면 먼저 `gh auth login` (GitHub CLI) 을 하거나, git 이 물을 때
# GitHub 아이디 + Personal Access Token 을 입력하세요(macOS 키체인에 저장됨).

set -euo pipefail

REPO="BancaKim/LLMWiki_AIInfra"
REPO_URL="https://github.com/$REPO.git"
BRANCH="main"   # 보관소는 항상 main 을 추적 (봇도 main 에 커밋)
ICLOUD_OBSIDIAN="$HOME/Library/Mobile Documents/iCloud~md~obsidian/Documents"
DEST="${DEST:-$ICLOUD_OBSIDIAN/LLMWiki_AIInfra}"   # DEST 환경변수로 위치 변경 가능

echo "==> LLMWiki_AIInfra macOS 세팅 시작"
echo "    대상 위치: $DEST"

if ! command -v git >/dev/null 2>&1; then
  echo "!! git 이 필요합니다. 터미널에서 'xcode-select --install' 후 다시 실행하세요."
  exit 1
fi

mkdir -p "$ICLOUD_OBSIDIAN"

if [ -d "$DEST/.git" ]; then
  echo "==> 이미 존재 → 최신화"
  git -C "$DEST" fetch origin
  CUR="$(git -C "$DEST" symbolic-ref --quiet --short HEAD || true)"
  if [ "$CUR" = "$BRANCH" ] && git -C "$DEST" pull --ff-only origin "$BRANCH"; then
    :
  else
    echo "!! 로컬 변경이 있거나 다른 브랜치(${CUR:-detached})를 추적 중이라 자동 최신화를 건너뜁니다."
    echo "   아래 한 줄로 안전하게 복구하세요(백업 후 main 으로 전환):"
    echo "   cd \"$DEST\" && bash <(git show origin/main:scripts/fix-sync-conflict.command)"
  fi
else
  echo "==> 클론 중..."
  if command -v gh >/dev/null 2>&1 && gh auth status >/dev/null 2>&1; then
    gh repo clone "$REPO" "$DEST" -- -b "$BRANCH"
  else
    git clone -b "$BRANCH" "$REPO_URL" "$DEST"
  fi
fi

# 맥에서 git 으로 커밋할 때 inbox 이외 위키 파일은 봇이 관리 — pull 은 merge 로
git -C "$DEST" config pull.rebase false

open "$DEST" || true
ENC_PATH=$(python3 - "$DEST" <<'PY'
import sys, urllib.parse
print(urllib.parse.quote(sys.argv[1], safe=''))
PY
)
open "obsidian://open?path=$ENC_PATH" 2>/dev/null || open -a Obsidian 2>/dev/null || true

cat <<EOF

==========================================================
✅ 클론/동기화 완료: $DEST

남은 단계 (Obsidian 에서 클릭 몇 번):
  1) Obsidian 이 열리면 → "Open folder as vault" → 위 폴더 선택 (이미 열렸다면 생략)
  2) Settings → Community plugins → 'Restricted mode' 끄기 →
     'Dataview' 와 'Git'(Obsidian Git) 설치 후 Enable
  3) Obsidian Git 설정 (맥에서만!):
       - Auto commit-and-sync interval : 5 (분)
       - Pull on startup               : 켜기
       - Sync method                   : Merge
     → inbox/ 에 넣은 PDF 가 5분 안에 GitHub 로 올라가고, 봇이 쓴 노트가 자동으로 내려옵니다.
  4) 첫 화면은 index.md, 논문 넣는 곳은 inbox/

📱 아이패드/아이폰: App Store 에서 Obsidian 설치 →
   "Open folder as vault" → iCloud 의 같은 'LLMWiki_AIInfra' 폴더 선택 (자동 동기화)
   ⚠️ 모바일에서는 Obsidian Git 을 켜지 마세요. GitHub 동기화는 맥에서만!
==========================================================
EOF
