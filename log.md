---
type: Log
title: 변경 이력
description: AI Infra 위키의 시간순 변경 기록.
---

# 변경 이력 (Changelog)

## 2026-12-11 — 최초 번들 (OKF v0.1)

노트 **25개**로 위키를 생성했습니다 (논문 0편 — 논문은 `inbox/` 로 들어오는 대로 자동 반영).

- **개념 18개** — AI 인프라 지도, GPU 메모리 계층, 루프라인 모델, 데이터·텐서·파이프라인·전문가 병렬, ZeRO/FSDP 샤딩,
  혼합 정밀도, 활성화 재계산, 집합 통신, KV 캐시, 연속 배칭, 프리필/디코드, 추측 디코딩, 양자화, 커널 융합, 서빙 지표
- **도구 7개** — vLLM, SGLang, DeepSpeed, Megatron-LM, TensorRT-LLM, NCCL, Triton
- **자동화** — `inbox/` PDF → Claude Code 예약 작업(`automation/inbox-runbook.md`) → `scripts/wiki_ingest.py` → `main` 커밋 (API 키 불필요)
- **Obsidian·iCloud** — `scripts/setup-mac.command`, `scripts/add-paper.command`, `scripts/fix-sync-conflict.command`
