---
type: Log
title: 변경 이력
description: AI Infra 위키의 시간순 변경 기록.
---

# 변경 이력 (Changelog)

## 2026-12-13 — 논문 반영 (inbox)

- `hardware/memllm.md` — MemLLM: End-to-end In-Storage Acceleration of On-device Retrieval-Augmented Generation using Precomputed KV Caches (arXiv preprint) · 신규 개념: `concepts/in-storage-processing.md`, `concepts/retrieval-augmented-generation.md` · 백링크 7곳
- `training/generative-curation.md` — Generative Curation Yields Bigger and Better Data for Pretraining LLMs (arXiv preprint) · 신규 개념: `concepts/pretraining-data-curation.md` · 백링크 4곳

## 2026-12-11 — 논문 반영 (inbox)

- ⭐ `inference/linear-transformer.md` — Transformers are RNNs: Fast Autoregressive Transformers with Linear Attention (ICML 2020) · 신규 개념: `concepts/linear-attention.md` · 백링크 4곳
- ⭐ `inference/dflash.md` — DFlash: Block Diffusion for Flash Speculative Decoding (ICML 2026) · 신규 개념: `concepts/diffusion-language-model.md` · 백링크 6곳
- `inference/dspark.md` — DSpark: Confidence-Scheduled Speculative Decoding with Semi-Autoregressive Generation (arXiv preprint) · 백링크 6곳
- ⭐ `kernels/gated-deltanet-2.md` — Gated DeltaNet-2: Decoupling Erase and Write in Linear Attention (NeurIPS 2026) · 백링크 7곳
- `training/deepseek-r1.md` — DeepSeek-R1: Incentivizing Reasoning Capability in LLMs via Reinforcement Learning (arXiv preprint) · 신규 개념: `concepts/llm-reinforcement-learning.md` · 백링크 6곳
- `inference/minimax-sparse-attention.md` — MiniMax Sparse Attention (arXiv preprint) · 신규 개념: `concepts/sparse-attention.md` · 백링크 5곳
- `training/qwen3-8-next.md` — On the Design of Qwen3.8-Next Architecture: Evaluation, Efficiency, and Training Stability (arXiv preprint) · 신규 개념: `concepts/hybrid-attention.md` · 백링크 8곳
- `systems/minimax-m4.md` — MiniMax-M4: Scaling Model Intelligence Under Compute Constraints (arXiv preprint) · 신규 개념: `concepts/mixture-of-experts.md` · 백링크 9곳
- `inference/deepseek-v4-1-flash.md` — DeepSeek-V4.1-Flash: Pushing the Limits of KV Cache Compression (arXiv preprint) · 신규 개념: `concepts/kv-cache-compression.md` · 백링크 7곳
- `inference/mflashkv.md` — MFlashKV: LLM Model and Storage Infrastructure Co-Design for High-Performance Sparse Attention Serving (arXiv preprint) · 신규 개념: `concepts/kv-cache-offloading.md` · 백링크 8곳
- `inference/molt.md` — Mixture-of-Loops Transformer (arXiv preprint) · 신규 개념: `concepts/looped-transformer.md` · 백링크 3곳
- ⭐ `inference/pagedattention.md` — Efficient Memory Management for Large Language Model Serving with PagedAttention (SOSP 2023) · 신규 개념: `concepts/paged-kv-cache.md` · 백링크 7곳
- `training/sparse-transformer.md` — Generating Long Sequences with Sparse Transformers (arXiv preprint) · 백링크 7곳
- `training/sparsely-gated-moe.md` — Outrageously Large Neural Networks: The Sparsely-Gated Mixture-of-Experts Layer (arXiv preprint) · 백링크 7곳
- `training/glm-5.md` — GLM-5: from Vibe Coding to Agentic Engineering (arXiv preprint) · 신규 개념: `concepts/asynchronous-rl-training.md`, `concepts/multi-latent-attention.md` · 백링크 8곳
- `training/deepseek-v3-2.md` — DeepSeek-V3.2: Pushing the Frontier of Open Large Language Models (arXiv preprint) · 백링크 8곳
- `training/mhc.md` — mHC: Manifold-Constrained Hyper-Connections (arXiv preprint) · 신규 개념: `concepts/hyper-connections.md` · 백링크 7곳

## 2026-12-11 — 최초 번들 (OKF v0.1)

노트 **25개**로 위키를 생성했습니다 (논문 0편 — 논문은 `inbox/` 로 들어오는 대로 자동 반영).

- **개념 18개** — AI 인프라 지도, GPU 메모리 계층, 루프라인 모델, 데이터·텐서·파이프라인·전문가 병렬, ZeRO/FSDP 샤딩,
  혼합 정밀도, 활성화 재계산, 집합 통신, KV 캐시, 연속 배칭, 프리필/디코드, 추측 디코딩, 양자화, 커널 융합, 서빙 지표
- **도구 7개** — vLLM, SGLang, DeepSpeed, Megatron-LM, TensorRT-LLM, NCCL, Triton
- **자동화** — `inbox/` PDF → Claude Code 예약 작업(`automation/inbox-runbook.md`) → `scripts/wiki_ingest.py` → `main` 커밋 (API 키 불필요)
- **Obsidian·iCloud** — `scripts/setup-mac.command`, `scripts/add-paper.command`, `scripts/fix-sync-conflict.command`
