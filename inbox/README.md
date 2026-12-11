# 📥 inbox — 논문 투입구

여기에 올린 논문 PDF 는 Claude Code 예약 작업(2시간마다, 08~22시)이 읽고 위키 노트로 만든 뒤 `sources/pdf/` 로 옮깁니다.
→ 동작 원리: [automation/paper-ingest.md](../automation/paper-ingest.md)

## 올리는 방법 (편한 것 하나)

| 어디서 | 어떻게 |
|--------|--------|
| **맥 Obsidian / Finder** | 이 `inbox/` 폴더에 PDF 를 끌어다 놓기 → Obsidian Git 이 몇 분 안에 push |
| **맥 터미널·더블클릭** | `scripts/add-paper.command` (파일 선택 창, 또는 `add-paper.command a.pdf b.pdf`) → 즉시 push |
| **아이패드·아이폰** | Files 앱으로 PDF 를 이 폴더에 저장 → iCloud 로 맥에 동기화된 뒤 맥이 push (맥이 꺼져 있으면 아래 GitHub 앱 사용) |
| **GitHub 웹·모바일 앱** | `inbox/` 폴더 → **Add file → Upload files** 로 PDF 업로드 (맥 없이 바로 반영) |

- 받는 형식: **`*.pdf` 만**. 파일 이름은 아무거나 괜찮습니다.
- 급하면 Claude Code 에 "AI Infra inbox 지금 처리해" 라고 하면 바로 한 번 실행합니다.
- 같은 논문을 두 번 올려도 괜찮습니다 — 중복은 건너뛰고 `log.md` 에 남깁니다.
- 실패하면 `inbox/failed/` 로 옮겨지고 `*.error.txt` 에 사유가 남습니다. 고친 뒤 `inbox/` 로 되돌리면 재시도.
