# 📥 inbox — 논문 투입구

여기에 올린 논문은 GitHub Actions 가 위키 노트로 만든 뒤 **자동으로 지웁니다** (원문 PDF 는 `sources/pdf/` 로 이동).
→ 동작 원리: [automation/paper-ingest.md](../automation/paper-ingest.md)

## 올리는 방법 (편한 것 하나)

| 어디서 | 어떻게 |
|--------|--------|
| **맥 Obsidian / Finder** | 이 `inbox/` 폴더에 PDF 를 끌어다 놓기 → Obsidian Git 이 몇 분 안에 push |
| **맥 터미널·더블클릭** | `scripts/add-paper.command` (파일 선택 창 / `add-paper.command 2309.06180`) → 즉시 push |
| **아이패드·아이폰 Obsidian** | [`links.md`](links.md) 에 arXiv 링크 한 줄 추가, 또는 Files 앱으로 PDF 를 이 폴더에 저장 → iCloud 로 맥에 동기화된 뒤 맥이 push |
| **GitHub 웹·모바일 앱** | `inbox/` 폴더 → **Add file → Upload files** 로 PDF 업로드 (맥 없이 바로 반영) |
| **Actions 탭** | Ingest papers → wiki → Run workflow → `arxiv_ids` 입력 |

- 받는 형식: `*.pdf`, 그리고 `*.md`/`*.txt` 안의 **arXiv ID·arXiv URL·PDF URL** (한 줄에 하나, 목록 기호 `- ` 가능).
- 같은 논문을 두 번 올려도 괜찮습니다 — 중복은 건너뛰고 `log.md` 에 남깁니다.
- 실패하면 `inbox/failed/` 로 옮겨지고 `*.error.txt` 에 사유가 남습니다. 고친 뒤 `inbox/` 로 되돌리면 재시도.
