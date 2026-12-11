---
type: Guide
title: Obsidian·iCloud 설정 — 맥 · 아이패드 · 아이폰
description: 이 위키를 iCloud Drive 의 Obsidian 보관소로 두고, 맥에서만 GitHub 와 동기화해 모든 Apple 기기에서 보는 방법.
tags: [guide, obsidian, icloud, sync, apple]
timestamp: 2026-12-11
---

# 📱💻 Obsidian·iCloud 설정

[← 번들 루트](index.md)

> 핵심: **GitHub = 원본 + 자동 반영 봇**, **iCloud = 기기 간 실시간 동기화**, **Obsidian = 보기·메모**.
> GitHub ↔ iCloud 다리는 **맥 한 대**(Obsidian Git)가 맡습니다.

```
아이폰·아이패드 ──iCloud──▶ 맥 보관소 ──Obsidian Git push──▶ GitHub (inbox → Actions → 노트 커밋)
아이폰·아이패드 ◀─iCloud── 맥 보관소 ◀─Obsidian Git pull──── GitHub
```

## 1) 맥 (최초 1회)

1. [Obsidian](https://obsidian.md) 설치 후 한 번 실행 (iCloud 에 `Obsidian` 폴더가 생김).
2. 저장소가 비공개이므로 GitHub 인증을 준비: `brew install gh && gh auth login` (권장)
   또는 git 이 물을 때 아이디 + Personal Access Token 입력.
3. 저장소를 받은 뒤 세팅 스크립트 실행:
   ```bash
   git clone https://github.com/BancaKim/LLMWiki_AIInfra.git /tmp/LLMWiki_AIInfra \
     && bash /tmp/LLMWiki_AIInfra/scripts/setup-mac.command
   ```
   → `~/Library/Mobile Documents/iCloud~md~obsidian/Documents/LLMWiki_AIInfra` 에 클론하고 Obsidian 으로 엽니다.
4. Finder 에서 보관소 폴더 **우클릭 → '다운로드 유지'** (iCloud 저장 공간 최적화가 파일을 빼면 git 이 삭제로 오인).
5. Obsidian → Settings → Community plugins → **Dataview**, **Git** 설치·활성화.
6. **Git 플러그인 설정** (맥에서만):

   | 설정 | 값 | 이유 |
   |------|----|------|
   | Auto commit-and-sync interval | `5` 분 | inbox 에 넣은 PDF 가 자동으로 GitHub 에 올라감 |
   | Auto pull interval | `10` 분 | 봇이 쓴 노트를 주기적으로 받아옴 |
   | Pull on startup | 켜기 | 오래된 상태에서 시작하지 않도록 |
   | Sync method | **Merge** | 봇 커밋과 안전하게 합침 |

## 2) 아이패드 / 아이폰

1. App Store 에서 **Obsidian** 설치.
2. **Open folder as vault** → iCloud 의 `LLMWiki_AIInfra` 선택. 끝.
3. ⚠️ 모바일에서는 **Git 플러그인을 켜지 마세요** — GitHub 동기화는 맥에서만.
4. 논문 추가: [`inbox/links.md`](inbox/README.md) 에 arXiv 링크를 적거나 Files 앱으로 PDF 를 `inbox/` 에 저장
   → 맥이 켜져 있을 때 push 됩니다. 맥이 꺼져 있으면 GitHub 앱에서 `inbox/` 로 바로 업로드해도 됩니다.

## 🔧 동기화 충돌이 났을 때 (맥에서 한 줄)

```bash
cd ~/Library/Mobile\ Documents/iCloud~md~obsidian/Documents/LLMWiki_AIInfra \
  && git fetch origin && bash <(git show origin/main:scripts/fix-sync-conflict.command)
```

- 진단만: 끝에 ` --check`. 스크립트는 **먼저 전체 백업**(`~/LLMWiki_AIInfra_backup_<시각>/` + `backup/<시각>` 브랜치)한 뒤
  위키 파일은 `main` 정본으로, `notes/`·`.obsidian/`·로컬에서 새로 만든 파일은 내 버전으로 복원합니다.

## 🛡️ 충돌 예방 원칙

| 원칙 | 이유 |
|------|------|
| 내가 쓰는 곳은 **`inbox/`(투입)** 와 **[`notes/`](notes/index.md)(개인 메모)** 뿐 | 봇은 그 밖의 위키 페이지만 고침 → 같은 파일을 두 쪽이 쓰지 않음 |
| `index.md`·`log.md`·논문/개념 노트는 직접 편집 X | 다음 반영 때 봇이 다시 씀. 고칠 점은 `notes/` 에 적거나 Claude 에게 요청 |
| git 동기화는 **맥에서만** | 아이패드·아이폰은 iCloud 로만 |
| Sync method = **Merge**, Pull on startup 켜기 | 봇 커밋과 충돌 최소화 |

## 🧩 Obsidian 에서 잘 보이는 것

- **Graph view** — 논문 ↔ 개념 ↔ 도구 연결 (섹션별 색상은 `.obsidian/graph.json`)
- **Backlinks** — 개념 노트에서 어떤 논문이 그 개념을 쓰는지
- **PDF** — 논문 노트의 `📄 원문: PDF` 링크를 누르면 `sources/pdf/` 의 원문이 Obsidian 안에서 열림
- **[대시보드](dashboard.md)** — Dataview 로 ⭐ 필독·연도·게재처·태그별 목록

---
[← 번들 루트](index.md) · [대시보드 →](dashboard.md)
