---
type: Guide
title: 논문 자동 반영 — inbox → 위키 (Claude Code 예약 작업)
description: inbox/ 에 논문 PDF 를 올리면 Claude Code 예약 작업이 주기적으로 고정된 Claude Code 대화를 깨워, Claude 가 직접 읽고 OKF 노트를 써서 main 에 반영하는 구조. API 키 불필요.
tags: [guide, automation, claude-code, scheduled-task, ingest]
timestamp: 2026-12-11
---

# 🤖 논문 자동 반영 — inbox → 위키

[← 번들 루트](../index.md) · 올리는 방법: [inbox/README.md](../inbox/README.md) · 세션 절차서: [inbox-runbook.md](inbox-runbook.md)

**API 키가 필요 없습니다.** Claude Code 의 **예약 작업(scheduled task)** 이 정해진 시각마다 **이 위키를 만든 Claude Code 대화**
(제목 "Obsidian vault iCloud 구성 및 LLM-wiki 자동화")에 메시지를 보내 깨우고, 그 대화의 Claude 가 `inbox/` 의 PDF 를
**직접 읽고** 노트를 써서 `main` 에 커밋합니다. 사용량은 Claude 구독에서 차감됩니다.

> **왜 새 세션이 아니라 고정된 대화인가** — 처음에는 실행마다 새 클라우드 세션을 띄웠지만, 예약 실행으로 뜬 세션에는
> 이 저장소에 쓰는 권한(push)이 붙지 않아 노트를 만들고도 올리지 못했다(2026-12-11, HTTP 403).
> 저장소 push 권한이 이미 있는 이 대화로 실행 대상을 옮겼다.

```
PDF → inbox/ (GitHub)  ──예약 시각──▶  고정된 Claude Code 대화
                                         1. scan: 새 PDF·중복 확인 (없으면 "inbox 비어 있음" 한 줄로 종료)
                                         2. 논문 2~3편씩 하위 에이전트가 PDF 를 끝까지 읽고 노트 JSON 작성
                                         3. wiki_ingest.py add: 노트 조립·⭐판정·백링크·PDF 이동·log
                                         4. build_wiki.py: 인덱스 재생성·링크 검사
                                         5. main 에 커밋·푸시  ──▶  Obsidian Git(맥) pull ──▶ iCloud ──▶ 아이패드·아이폰
```

## 실행 주기

- **매일 08:17 ~ 22:17 (KST), 2시간마다** (하루 8회). 예약 작업 이름: "AI Infra 위키 — inbox 논문 반영 (이 대화)".
  inbox 가 비어 있으면 아무것도 바꾸지 않고 한 줄만 남기고 끝납니다.
- **급할 때**: 그 대화에 "inbox 지금 처리해" 라고 쓰면 바로 처리합니다.
- 주기 변경·일시 정지: 그 대화에서 "예약 작업 주기를 …로 바꿔줘 / 멈춰줘" 라고 요청하거나
  [claude.ai/code](https://claude.ai/code) 의 예약 작업 목록에서 수정.
- **주의**: 그 대화를 보관(아카이브)하면 예약 실행이 멈춥니다. 대화가 길어지면 앞부분은 자동 요약되지만,
  절차는 예약 작업 메시지와 [inbox-runbook.md](inbox-runbook.md) 에 있으므로 그대로 이어집니다.
- 예전 방식의 예약 작업("AI Infra 위키 — inbox 논문 반영", 매번 새 세션)은 꺼 둔 상태로 남아 있습니다.

## 역할 분담 — 무엇을 Claude 가, 무엇을 코드가

| 단계 | 담당 | 이유 |
|------|------|------|
| 논문 읽기, 요약·본문·태그·관련 노트·섹션 고르기, 게재처 근거 찾기 | **Claude (대화 + 하위 에이전트)** | 이해가 필요한 일 |
| 중복 검사(PDF sha256·arXiv ID·제목), ⭐ 등급 판정, frontmatter·참고문헌·원문 링크, 존재하지 않는 링크 정리, 백링크, PDF 이동, log | **[`scripts/wiki_ingest.py`](../scripts/wiki_ingest.py)** | 매번 똑같아야 하는 일 → 형식이 흔들리지 않고 ⭐ 가 추측으로 붙지 않음 |
| 인덱스·⭐ 목록 재생성, 링크·frontmatter 검사 | **[`scripts/build_wiki.py`](../scripts/build_wiki.py)** | 〃 |

노트 규칙(필드·본문 형식·게재처 근거)은 [inbox-runbook.md](inbox-runbook.md) 하나에 있습니다 — 이 파일을 고쳐 `main` 에 올리면
다음 실행부터 그대로 반영됩니다(하위 에이전트가 매번 이 파일을 읽고 노트를 씁니다).

## 처리 결과 확인

- `log.md` 맨 위 `## <날짜> — 논문 반영 (inbox)` 항목 — 추가(⭐ 여부)·건너뜀·실패
- 루트 [`index.md`](../index.md) 의 **최근 추가된 논문**
- 실패한 PDF 는 `inbox/failed/` 로 옮겨지고 `*.error.txt` 에 사유 — 고친 뒤 `inbox/` 로 되돌리면 재시도
- 실행 기록·보고: 그 Claude Code 대화 자체 (매 실행마다 결과 표를 남김)

## 제약

- **PDF 만** 받습니다. 이 클라우드 환경의 네트워크는 arxiv.org 접속을 허용하지 않아 링크만으로는 내려받지 못합니다
  (원하면 환경 네트워크 설정에 `arxiv.org`·`export.arxiv.org` 를 추가해 링크 지원을 켤 수 있음).
- 한 번 실행에 편수 제한 없음 — inbox 의 PDF 를 모두 처리합니다 (2~3편씩 하위 에이전트에 나눠 병렬로 읽음).
- 맥에서 iCloud 로만 넣은 PDF 는 **맥의 Obsidian Git 이 push 한 뒤에** 처리 대상이 됩니다.

## 튜닝

| 무엇 | 어디 |
|------|------|
| 노트 문체·분량·본문 구성 | [inbox-runbook.md](inbox-runbook.md) |
| 실행 주기·실행 시 지시 | 예약 작업 "AI Infra 위키 — inbox 논문 반영 (이 대화)" (그 대화에서 바꿔 달라고 요청) |
| 섹션 | `scripts/build_wiki.py` `SECTIONS` + `scripts/wiki_ingest.py` `PAPER_SECTIONS`/`ALL_DIRS` |
| ⭐ 학회 목록 | `scripts/wiki_ingest.py` `TOP_TIER`/`SEMI_TIER` + [CLAUDE.md](../CLAUDE.md) |
| frontmatter·조립 형식 | `scripts/wiki_ingest.py` `assemble_paper()` / `assemble_concept()` |

---
[← 번들 루트](../index.md)
