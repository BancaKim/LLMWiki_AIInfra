# LLMWiki_AIInfra — AI 인프라 논문 지식 위키

> 대규모 모델을 **학습하고 서빙하는 시스템**(분산 학습 · 추론 서빙 · 커널/컴파일러 · 클러스터 · 하드웨어)
> 논문을 한국어로 정리하는 [**Open Knowledge Format (OKF)**](https://github.com/GoogleCloudPlatform/knowledge-catalog) 위키이자 **Obsidian 보관소**입니다.

**시작점은 [`index.md`](index.md)** 입니다.

## 📥 논문을 올리면 위키가 자라는 구조

```
 (맥/아이패드/아이폰/GitHub 웹)          GitHub Actions                       iCloud Obsidian 보관소
 inbox/ 에 PDF 또는 arXiv 링크  ──push──▶  ingest-papers.yml        ──commit──▶  git pull (Obsidian Git, 맥)
                                          └ scripts/ingest_papers.py            └ iCloud 가 아이패드·아이폰에 동기화
                                             1. PDF·arXiv 메타데이터 확보
                                             2. 중복 검사 (arXiv ID·sha256·제목)
                                             3. Claude 가 PDF 를 읽고 노트 작성
                                             4. 관련 개념 노트에 백링크, 필요하면 개념 노트 신설
                                             5. 인덱스·⭐목록·log.md 갱신
```

- **올리는 방법** — 넷 중 편한 것: ① 보관소의 `inbox/` 폴더에 PDF 끌어다 놓기(맥의 Obsidian Git 이 자동 push)
  ② `inbox/links.md` 에 arXiv 링크 한 줄 ③ 맥에서 [`scripts/add-paper.command`](scripts/add-paper.command) 더블클릭
  ④ GitHub 웹/앱에서 `inbox/` 에 Upload files. 자세히: [inbox/README.md](inbox/README.md)
- **최초 1회 설정**: 저장소 Secret `ANTHROPIC_API_KEY` 등록 → [automation/paper-ingest.md](automation/paper-ingest.md)
- **Obsidian·iCloud 설정**: [obsidian-setup.md](obsidian-setup.md) (맥에서 `scripts/setup-mac.command` 한 번)

## 번들 구조

```
.
├── index.md            # 번들 루트 (자동 생성)
├── log.md              # 변경 이력 (봇이 매 반영마다 기록)
├── dashboard.md        # Dataview 대시보드 (Obsidian)
├── concepts/           # 공통 개념 — 논문이 들어오면 '관련 논문' 백링크가 쌓임
├── training/  inference/  kernels/  systems/  hardware/  surveys/   # 논문 노트
├── tools/              # 오픈소스 프레임워크·라이브러리
├── sources/pdf/        # 원문 PDF (노트에서 링크)
├── inbox/              # ← 논문 투입구 (처리되면 비워짐, 실패는 inbox/failed/)
├── notes/              # 개인 메모 (봇·Claude 가 절대 건드리지 않음)
├── automation/         # 자동화 설명
├── scripts/            # ingest_papers.py · build_wiki.py · 맥 스크립트
└── tests/              # 오프라인 테스트
```

## 노트 형식 (OKF)

```yaml
---
type: Research Paper          # (필수) Research Paper | Survey | Concept | Tool
title: Efficient Memory Management for Large Language Model Serving with PagedAttention
description: 한 줄 요약
tags: [ai-infra, kv-cache, llm-serving]
authors: [...]
year: 2023
venue: SOSP 2023
venue_tier: top-tier          # ⭐ 판정 (CLAUDE.md 기준, 코드가 결정)
must_read: true
arxiv: "2309.06180"
resource: https://arxiv.org/abs/2309.06180
source_pdf: sources/pdf/vllm.pdf
timestamp: 2026-12-11
---
# ⭐ 제목 — 문제 → 방법 → 핵심 기여 → 결과 → 한계와 시사점 → 관련 항목 → 참고문헌
```

## 로컬에서

```bash
python -m unittest discover -s tests          # 오프라인 테스트
python scripts/build_wiki.py                  # 인덱스 재생성 + 링크/frontmatter 검사
DRY_RUN=1 python scripts/ingest_papers.py     # inbox 에 무엇이 처리될지 미리 보기
```

큐레이션·⭐ 기준과 브랜치 규칙은 [CLAUDE.md](CLAUDE.md).

---
👉 **[index.md 에서 위키 탐색 시작하기](index.md)**
