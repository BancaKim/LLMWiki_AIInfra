---
type: Guide
title: 논문 자동 반영 — inbox → 위키 (GitHub Actions + Claude)
description: inbox/ 에 PDF·arXiv 링크를 올리면 GitHub Actions 가 Claude 로 OKF 노트를 작성해 main 에 커밋하는 자동화의 설정·동작·튜닝 방법.
tags: [guide, automation, github-actions, ingest]
timestamp: 2026-12-11
---

# 🤖 논문 자동 반영 — inbox → 위키

[← 번들 루트](../index.md) · 투입 방법: [inbox/README.md](../inbox/README.md)

`inbox/` 에 논문이 들어오면 **그때마다** 위키 노트가 생깁니다. GitHub Actions(저장소 자체 인프라)에서 돌기 때문에
Claude 세션이나 맥이 켜져 있지 않아도 됩니다.

## 동작

[`.github/workflows/ingest-papers.yml`](../.github/workflows/ingest-papers.yml) → [`scripts/ingest_papers.py`](../scripts/ingest_papers.py)

| 언제 | 무엇을 |
|------|--------|
| `main` 에 `inbox/**` 변경이 push 될 때 | 즉시 실행 |
| 매일 05:37 KST | 남은 inbox 를 쓸어 담음 (비어 있으면 API 호출 없이 종료) |
| Actions 탭 → **Run workflow** | arXiv ID 를 직접 넣어 실행하거나 `dry_run` 으로 미리 보기 |

논문 1편당:

1. **PDF 확보** — 올린 PDF, 또는 arXiv 링크면 arXiv 에서 PDF 다운로드. PDF 첫 쪽/파일명에서 arXiv ID 를 찾으면
   **arXiv 메타데이터(제목·저자·연도·journal_ref·comment)** 도 가져옵니다.
2. **중복 검사** — arXiv ID · PDF sha256 · 정규화 제목. 이미 있으면 건너뛰고 inbox 에서 지움 (log 에 기록).
3. **Claude 1회 호출** — PDF 를 그대로 문서 블록으로 넘기고(그림·표 포함), 구조화 출력(JSON 스키마)으로
   섹션·한 줄 요약·태그·본문(문제→방법→기여→결과→한계)·관련 노트·신규 개념을 받습니다.
   PDF 가 API 한도(요청 32MB·600쪽)를 넘으면 텍스트 추출본으로 쓰고 노트에 ⚠️ 표시.
4. **코드가 조립** — 환각 방지 장치:
   - 서지정보는 arXiv 메타데이터가 있으면 **그 값으로 덮어씀**
   - ⭐ 등급은 모델이 아니라 **코드가 `venue` 문자열로 판정** ([CLAUDE.md](../CLAUDE.md) 기준), 근거 문구를 노트에 남김
   - 본문 속 링크 중 존재하지 않는 노트는 평문으로 바꿈, `related` 도 실제 있는 노트만
5. **위키를 엮기** — 관련 노트의 `## 관련 논문` 에 백링크 추가, 카탈로그에 없던 핵심 개념은 개념 노트로 신설(최대 2개).
6. **정리** — PDF 는 `sources/pdf/<slug>.pdf` 로, inbox 에서 제거. 인덱스·⭐목록·`log.md` 갱신 후 `main` 에 커밋.

한 편이 실패해도 나머지는 계속 처리합니다. 실패한 항목은 `inbox/failed/` 로 옮기고 사유를 `*.error.txt` 에 남기며,
Actions 실행은 빨간색으로 표시됩니다(다시 시도하려면 파일을 `inbox/` 로 되돌리면 됨).

## 최초 1회 설정 (필수)

1. **API 키 등록** — GitHub 저장소 → **Settings → Secrets and variables → Actions → New repository secret**
   - Name: `ANTHROPIC_API_KEY` / Value: [Claude Console](https://console.anthropic.com) → API Keys 에서 만든 키
2. **(선택) 변수** — 같은 화면의 **Variables** 탭
   - `ANTHROPIC_MODEL` — 기본 `claude-opus-5-5`. 비용을 줄이려면 `claude-sonnet-5-5`
   - `ANTHROPIC_EFFORT` — 기본 `high` (`low`·`medium`·`high`·`xhigh`·`max`)
3. **Actions 쓰기 권한** — Settings → Actions → General → Workflow permissions → **Read and write permissions**
   (워크플로에 `permissions: contents: write` 가 있어 보통은 그대로 됩니다)
4. 시험: Actions → **Ingest papers → wiki** → Run workflow → `arxiv_ids` 에 `2309.06180` 입력 → 몇 분 뒤 `inference/` 에 노트.

> 비용 감각: 20쪽 논문 1편에 입력 수만 토큰 + 출력 수천 토큰. 실제 사용량은 Actions 로그의
> `tokens in=… out=…` 줄과 Console 의 Usage 에서 확인하세요.

## 튜닝

| 무엇 | 어디 |
|------|------|
| 섹션 | `scripts/build_wiki.py` `SECTIONS` + `scripts/ingest_papers.py` `PAPER_SECTIONS`/`ALL_DIRS` |
| ⭐ 학회 목록 | `scripts/ingest_papers.py` `TOP_TIER`/`SEMI_TIER` + [CLAUDE.md](../CLAUDE.md) |
| 노트 문체·분량·본문 구성 | `scripts/ingest_papers.py` `build_prompt()` |
| frontmatter·조립 | `assemble_paper()` / `assemble_concept()` |
| 한 번에 처리할 최대 편수 | env `MAX_PAPERS` (기본 10, 나머지는 다음 실행) |
| 실행 시각 | 워크플로의 `cron` (UTC) |

## API 키 없이 쓰고 싶다면 (반자동)

Claude Code 세션에서 이 저장소를 열고 이렇게 요청하면 세션이 같은 절차를 대신 수행합니다(구독 사용, 키 불필요):

> "`inbox/` 에 있는 논문들을 `automation/paper-ingest.md` 절차와 `CLAUDE.md` 규칙대로 위키 노트로 만들고,
> 인덱스(`python scripts/build_wiki.py`)·`log.md` 를 갱신해서 PR 로 올려줘."

---
[← 번들 루트](../index.md)
