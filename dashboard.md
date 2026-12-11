---
type: Dashboard
title: AI Infra 위키 대시보드
description: Obsidian Dataview 로 frontmatter(must_read·year·venue·tags)를 질의해 만드는 동적 논문 목록.
tags: [dashboard, dataview, obsidian]
timestamp: 2026-12-11
---

# 📊 대시보드

[← 번들 루트](index.md) · Obsidian 에서 **Dataview** 플러그인을 켜면 아래 블록이 표로 렌더링됩니다 (GitHub 에서는 코드로 보임).

## ⭐ 필독 논문

```dataview
TABLE year AS "연도", venue AS "게재처", file.folder AS "섹션"
FROM "training" OR "inference" OR "kernels" OR "systems" OR "hardware" OR "surveys"
WHERE must_read = true
SORT year DESC
```

## 최근 추가 (14일)

```dataview
TABLE venue AS "게재처", file.folder AS "섹션", timestamp AS "추가일"
FROM "training" OR "inference" OR "kernels" OR "systems" OR "hardware" OR "surveys"
WHERE date(timestamp) >= date(today) - dur(14 days)
SORT timestamp DESC
```

## 섹션별 편수

```dataview
TABLE length(rows) AS "편수", length(filter(rows, (r) => r.must_read)) AS "⭐"
FROM "training" OR "inference" OR "kernels" OR "systems" OR "hardware" OR "surveys"
WHERE type = "Research Paper" OR type = "Survey"
GROUP BY file.folder
```

## 게재처별

```dataview
TABLE length(rows) AS "편수", rows.file.link AS "논문"
FROM "training" OR "inference" OR "kernels" OR "systems" OR "hardware" OR "surveys"
WHERE venue
GROUP BY venue
SORT length(rows) DESC
```

## 태그별 (상위)

```dataview
TABLE length(rows) AS "편수"
FROM "training" OR "inference" OR "kernels" OR "systems" OR "hardware" OR "surveys"
FLATTEN tags AS tag
WHERE tag != "ai-infra"
GROUP BY tag
SORT length(rows) DESC
LIMIT 20
```

## 내 메모 (notes/)

```dataview
LIST FROM "notes" WHERE file.name != "index" SORT file.mtime DESC
```

---
[← 번들 루트](index.md)
