# CLAUDE.md — 프로젝트 가이드 / 큐레이션 기준

이 저장소는 **AI Infra LLM Wiki** ([Open Knowledge Format(OKF) v0.1](https://github.com/GoogleCloudPlatform/knowledge-catalog) 번들)이자
iCloud 에 두는 **Obsidian 보관소**입니다. 진입점은 [`index.md`](index.md), 구조 설명은 [`README.md`](README.md).

논문 노트는 대부분 **자동 생성**됩니다: `inbox/` 에 PDF 가 올라오면 Claude Code 예약 작업이 깨운 대화가
[`automation/inbox-runbook.md`](automation/inbox-runbook.md) 절차대로 PDF 를 직접 읽고, [`scripts/wiki_ingest.py`](scripts/wiki_ingest.py)
로 노트를 조립해 `main` 에 커밋합니다(API 키 없음, [자동화 설명](automation/paper-ingest.md)).
손으로 노트를 추가·수정할 때도 아래 규칙을 따릅니다.

---

## 다루는 범위 (AI Infra)

대규모 모델을 **학습하고 서빙하는 시스템**. 섹션:

| 폴더 | 내용 |
|------|------|
| `concepts/` | 공통 개념 (병렬화·메모리 계층·통신·KV 캐시 …) |
| `training/` | 분산 학습: 데이터·텐서·파이프라인·전문가 병렬, ZeRO/FSDP, 혼합 정밀도, 장애 내성 |
| `inference/` | 추론·서빙: 서빙 엔진, 배칭·스케줄링, KV 캐시 관리, 추측 디코딩, 프리필/디코드 분리, 양자화 서빙 |
| `kernels/` | 커널·컴파일러: 어텐션 커널, 연산 융합, Triton/CUDA, ML 컴파일러 |
| `systems/` | 클러스터·시스템: GPU 스케줄링, 집합 통신·네트워크, 스토리지·체크포인트, 운영 |
| `hardware/` | GPU·TPU·가속기, 메모리·인터커넥트 |
| `surveys/` | 서베이·튜토리얼 |
| `tools/` | 오픈소스 프레임워크·라이브러리·벤치마크 |

섹션을 늘릴 때는 `scripts/build_wiki.py` 의 `SECTIONS` 와 `scripts/wiki_ingest.py` 의 `PAPER_SECTIONS`·`ALL_DIRS` 를 함께 고친다.

---

## ⭐ 논문 등급(필독) 판단 기준

> **사용자 선호(고정 규칙):** 탑티어 여부는 **학회·저널 랭킹**으로 판단한다. 다른 위키(FDS·GNN)에서는
> AI 분야(AI/ML/DM/NLP/CV) 학회만 ⭐ 로 쳤지만, **AI 인프라 논문의 1차 게재처는 시스템·아키텍처 학회**이므로
> 이 위키에서는 시스템·아키텍처 최상위 학회도 ⭐ 로 본다. (사용자가 원하면 이 목록을 조정)

### ⭐ = 탑티어 (필독)
- **일반 AI/ML·DM·NLP·CV**: NeurIPS, ICML, ICLR, AAAI, IJCAI, KDD, WWW, ACL, EMNLP, NAACL, CVPR, ICCV, ECCV, JMLR, TPAMI, TMLR
- **시스템**: OSDI, SOSP, NSDI, EuroSys, USENIX ATC, **MLSys**
- **아키텍처**: ASPLOS, ISCA, MICRO, HPCA
- **HPC·병렬**: SC, PPoPP
- **네트워크·스토리지·DB**: SIGCOMM, FAST, VLDB, SIGMOD
- **종합 학술지**: Nature, Science (본지만 — 자매지 제외)

### 🏅 = 준-탑티어 (⭐ 아님, 보조 표기)
SoCC, ICS, IPDPS, HPDC, CLUSTER, Middleware, DAC, ICPP, IEEE TPDS, IEEE TC, IEEE Micro

### 등급 없음
워크숍(탑티어 학회 부속 포함), arXiv 프리프린트(정식 게재 확인 전), 기업 기술 블로그·백서.

> 판정은 **코드가 결정적으로** 한다: `wiki_ingest.py` 의 `TOP_TIER`/`SEMI_TIER` 정규식이 frontmatter `venue` 를 보고 정한다.
> 위 목록을 바꾸면 그 두 목록도 함께 고칠 것. 게재처는 원문·arXiv `journal_ref`/`comment` 에 근거가 있을 때만 적고,
> 근거 문구를 노트의 `게재처 근거` 줄에 남긴다. 근거가 없으면 `arXiv preprint` 또는 `(미확인)`.

### ⭐ 표시 규칙
1. H1 앞에 `⭐` (예: `# ⭐ Efficient Memory Management ...`)
2. 본문 상단 콜아웃: `> ⭐ **필독 (MUST-READ)** · 탑티어 학회 게재: **<VENUE>**`
3. frontmatter: `must_read: true`, `venue_tier: top-tier`

정본 목록은 루트 [`index.md`](index.md) 의 **⭐ 필독 논문** (자동 생성 — 여기에 복제하지 않는다).

---

## OKF 번들 작성 규칙

- 각 파일 = 하나의 concept. frontmatter 필수 `type`, 권장 `title/description/resource/tags/timestamp`.
  논문은 추가로 `authors/year/venue/venue_tier/must_read/arxiv/source_pdf/source_sha256`.
- 디렉터리마다 `index.md` (자동 생성 — 손으로 고치지 말고 `python scripts/build_wiki.py` 실행), 변경 이력은 [`log.md`](log.md).
- 파일 간 **상대경로 markdown 링크**로 지식 그래프를 구성 (절대 `/path`·`[[wikilink]]` 금지 — GitHub 렌더링 호환).
- 논문 본문 양식: **문제 → 방법 → 핵심 기여 → 결과 → 한계와 시사점** → 관련 항목 → 참고문헌.
- 원문 PDF 는 `sources/pdf/<slug>.pdf` 에 두고 노트에서 링크한다.
- 개념 노트에는 `## 관련 논문` 섹션이 있고, 새 논문이 들어오면 자동으로 백링크가 추가된다.
- 확인 안 된 사실은 날조하지 말고 `(미확인)` 으로 표기하고 [`log.md`](log.md) 에 정리.

## 🔄 동기화·브랜치 규칙 (사용자 Obsidian 보관소 보호)

- 사용자의 맥 Obsidian 보관소(iCloud)는 **`main`** 을 추적한다. **inbox 반영(예약 작업)은 `main` 에 직접 커밋·푸시**한다
  — 사용자가 허락한 방식이다 (사용자 = `inbox/`·`notes/` 에만 쓰기, 반영 세션 = 위키 페이지에만 쓰기 → 같은 파일을 두 쪽이 고치지 않음).
- 그 밖에 구조 변경 등 손으로 하는 큰 작업은 `claude/` 작업 브랜치에서 커밋하고 **PR 로 `main` 에 반영**한다.
- **`notes/` 는 사용자 개인 영역** — 만들거나 수정·삭제하지 않는다(최초 안내 파일 `notes/index.md` 제외). OKF 검증 대상에서도 제외.
- **`inbox/` 는 사용자 투입구** — 처리한 PDF 만 옮긴다(처리 못 한 것은 `inbox/failed/` 로 옮기고 사유를 남김).
- `.obsidian/` 설정은 사용자 것 — 수정하지 않는다(플러그인·테마·캐시는 `.gitignore`).
- 보관소 충돌 시 [`scripts/fix-sync-conflict.command`](scripts/fix-sync-conflict.command) 로 복구 안내 ([obsidian-setup.md](obsidian-setup.md)).

## 작업 후 점검
- `python scripts/build_wiki.py` → 내부 링크 무결성 + frontmatter `type`·`title`·`description` + YAML 유효성 (exit 0 이어야 함).
- `python -m unittest discover -s tests` (오프라인, API 키 불필요).
- 변경 시 [`log.md`](log.md) 에 기록.
