---
type: Runbook
title: inbox 논문 반영 절차 — Claude Code 용
description: 예약 작업이 깨운 Claude Code 대화(와 그 하위 에이전트)가 inbox/ 의 논문 PDF 를 직접 읽고 위키 노트로 만들어 main 에 반영하는 절차.
tags: [automation, runbook, inbox, claude-code]
timestamp: 2026-12-11
---

# inbox 논문 반영 절차 (Claude Code 세션용)

[← 번들 루트](../index.md) · 설정·동작 설명: [paper-ingest.md](paper-ingest.md)

이 문서는 **예약 작업이 깨운 Claude Code 대화**와, 그 대화가 노트 작성을 맡기는 **하위 에이전트**가 따르는 절차다
(하위 에이전트는 1번의 노트 JSON 작성만 하고 저장소를 바꾸지 않는다. `add`·빌드·커밋은 대화 본체가 한 편씩 순서대로 한다). API 키는 쓰지 않는다 — 논문은 세션(=Claude)이
직접 읽고, 반복 작업은 [`scripts/wiki_ingest.py`](../scripts/wiki_ingest.py) 가 결정적으로 처리한다.
루트 [`CLAUDE.md`](../CLAUDE.md) 의 규칙(⭐ 기준·OKF·`notes/`·`.obsidian/` 불가침)을 함께 따른다.

## 0. 처리할 것이 있는지 먼저 확인 (없으면 즉시 종료)

```bash
python3 scripts/wiki_ingest.py scan     # ModuleNotFoundError 면: pip install -q pyyaml pypdf
```
- 결과가 `[]` 이면 **아무것도 바꾸지 말고 "inbox 비어 있음" 한 줄로 끝낸다** (커밋·푸시 없음).
- `"ok": false` 항목은 건드리지 말고 마지막 보고에 적는다 (iCloud 자리표시자는 다음 실행에서 정상이 될 수 있음).
- `duplicate_of` 가 있으면 → `python3 scripts/wiki_ingest.py skip --pdf <pdf> --reason "이미 있음: <duplicate_of>"`.
- 편수 제한 없음. 논문 2~3편씩 묶어 하위 에이전트에 나눠 맡기고, 모인 JSON 을 순서대로 `add` 한다.
  여러 노트가 같은 개념을 다른 slug 로 새로 만들려 하면(예: `multi-head-latent-attention` vs `multi-latent-attention`) 하나로 합친다.

## 1. 논문 1편마다

1. **카탈로그 확인**: `python3 scripts/wiki_ingest.py catalog` (관련 노트로 링크할 수 있는 slug 목록).
2. **PDF 를 끝까지 읽는다**: Read 도구로 `pages` 를 나눠(한 번에 최대 20쪽) 본문·표·그림 캡션까지 읽는다.
   부록은 핵심 결과 확인에 필요한 만큼만.
3. **게재처 확인**: 첫 쪽·각주·헤더/푸터의 학회 표기(예: "In 18th USENIX Symposium on OSDI")를 찾는다.
   근거 문구가 있을 때만 `venue` 를 `학회약칭 연도` 로 적고 그 문구를 `venue_evidence` 에 그대로 옮긴다.
   근거가 없으면 `venue` = `arXiv preprint`(arXiv 표기가 있을 때) 또는 `(미확인)`. 워크숍이면 `Workshop` 을 포함.
   추측 금지 — ⭐ 판정은 코드가 이 값으로 한다 (`python3 scripts/wiki_ingest.py tier "<venue>"` 로 확인 가능).
4. **노트 JSON 을 쓴다** — 세션 임시 폴더(스크래치패드)에 `<이름>.json`:

   | 필드 | 규칙 |
   |------|------|
   | `title` | 원제목(영문 그대로) |
   | `short_name` | 시스템·기법 이름(예: `vLLM`, `ZeRO`), 없으면 제목 핵심 2~4단어 — 파일명이 됨 |
   | `authors` | 저자 전원, 원문 표기 |
   | `year` | 게재/공개 연도, 모르면 `0` |
   | `venue`, `venue_evidence` | 3번 규칙 |
   | `arxiv_id` | 논문에 표기된 arXiv ID(`2309.06180`), 없으면 `""` (scan 결과의 `arxiv_id` 참고) |
   | `section` | `training` · `inference` · `kernels` · `systems` · `hardware` · `surveys` 중 하나 |
   | `description` | 한국어 한 문장 — 무엇을 해결했고 핵심 수단이 무엇인지 |
   | `tags` | 소문자-하이픈 영문 4~7개 (예: `kv-cache`, `pipeline-parallelism`) |
   | `body` | 아래 형식의 한국어 마크다운 |
   | `related` | 카탈로그 slug 3~8개 (개념·도구·다른 논문) — 카탈로그에 없는 slug 금지 |
   | `new_concepts` | 카탈로그에 **없는** 핵심 일반 개념 최대 2개 `{slug, title:"한국어 (English)", description, body}` — body 는 `## 정의`·`## 왜 중요한가` 150~300단어, 특정 논문 수치 없이. 없으면 `[]` |

   `body` 형식: H1 없이 `## 문제` → `## 방법` → `## 핵심 기여` → `## 결과` → `## 한계와 시사점`, 600~1200단어.
   - 수치(속도 향상·처리량·규모)는 **논문에 적힌 값만**, 실험 조건(모델·GPU·워크로드·비교 대상)과 함께.
   - 본문에서 다른 노트를 링크할 때: 같은 섹션은 `[이름](slug.md)`, 다른 섹션 D 는 `[이름](../D/slug.md)`.
   - `## 관련 항목`·`## 참고문헌`·원문 링크·⭐ 표시는 쓰지 않는다 (스크립트가 붙임).
5. **반영**: `python3 scripts/wiki_ingest.py add --pdf <inbox/...pdf> --note <json>`
   - 노트 생성·PDF 를 `sources/pdf/` 로 이동·백링크·신규 개념·log 기록까지 한다. 오류 메시지가 나오면 JSON 을 고쳐 다시 실행.
   - 읽을 수 없는 PDF(암호·스캔 이미지 등)는 `python3 scripts/wiki_ingest.py fail --pdf <pdf> --reason "<사유>"`.

## 2. 마무리

```bash
python3 scripts/build_wiki.py          # 인덱스·⭐목록 재생성 + 링크/frontmatter 검사 → exit 0 이어야 함
```
- 실패하면 원인을 고친다(대개 본문 링크). 고칠 수 없으면 해당 노트를 그대로 두고 보고에 적는다.
- 생성된 노트를 한 번 훑어 형식이 깨지지 않았는지 확인한다.

## 3. 커밋 & 푸시 — `main` 에 직접

사용자의 Obsidian 보관소가 `main` 을 추적하므로 **`main` 에 직접 커밋·푸시**한다(사용자가 허락한 방식).
```bash
git add -A
git commit -m "wiki: ingest N paper(s) from inbox" -m "- <섹션>/<slug>.md — <제목>  (한 줄씩)"
git pull --rebase origin main && git push origin HEAD:main     # 실패하면 잠시 후 최대 4회 재시도
```
- `notes/`·`.obsidian/` 은 절대 만들거나 수정·삭제하지 않는다. `inbox/` 는 처리한 PDF 만 사라진다.
- PR 을 만들지 않는다.

## 4. 보고 (세션 마지막 메시지)

추가한 노트(⭐ 여부·게재처), 건너뛴 것, 실패·보류한 것, 다음 실행으로 미룬 것을 짧게.
