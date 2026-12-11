---
type: Index
okf_version: '0.1'
title: AI Infra 지식 위키
description: AI 인프라(분산 학습·추론 서빙·커널·클러스터·하드웨어) 논문을 정리한 OKF 위키이자 Obsidian 보관소.
timestamp: '2026-12-11'
---

# AI Infra 지식 위키

**AI 인프라** — 대규모 모델을 *학습하고 서빙하는* 시스템 — 에 관한 논문을 한국어로 정리한 [Open Knowledge Format(OKF)](https://github.com/GoogleCloudPlatform/knowledge-catalog) 지식 번들이자 [Obsidian](https://obsidian.md) 보관소입니다. 현재 노트 **52개** · 논문 **15편** · ⭐ 필독 **5편**.

> 📥 **논문 추가:** 논문 PDF 를 [`inbox/`](inbox/README.md) 에 올리면 Claude Code 예약 작업이 직접 읽고 노트를 작성해 이 인덱스까지 갱신합니다 (API 키 불필요) → [자동화 설명](automation/paper-ingest.md)

## 여기서 시작하기

- [AI 인프라 지도 (Overview)](concepts/ai-infra-overview.md) — 분야 전체 구조와 각 개념의 연결
- [대시보드](dashboard.md) — Dataview 로 보는 필독·연도·게재처별 목록 (Obsidian)
- [Obsidian·iCloud 설정](obsidian-setup.md) — 맥·아이패드·아이폰 동기화

## 섹션

- **[개념 (Concepts)](concepts/index.md)** (30) — 병렬화·메모리·통신·서빙 등 AI 인프라 논문을 읽는 데 필요한 공통 개념.
- **[분산 학습 (Training)](training/index.md)** (5) — 대규모 모델 학습 시스템: 데이터·텐서·파이프라인·전문가 병렬, 샤딩, 정밀도, 장애 내성.
- **[추론·서빙 (Inference)](inference/index.md)** (8) — LLM 서빙 엔진, 배칭·스케줄링, KV 캐시 관리, 추측 디코딩, 프리필/디코드 분리, 양자화 서빙.
- **[커널·컴파일러 (Kernels)](kernels/index.md)** (1) — 어텐션 커널, 연산 융합, GPU 프로그래밍 언어, ML 컴파일러.
- **[클러스터·시스템 (Systems)](systems/index.md)** (1) — GPU 클러스터 스케줄링, 집합 통신·네트워크, 스토리지·체크포인트, 데이터센터 운영.
- **[하드웨어 (Hardware)](hardware/index.md)** (0) — GPU·TPU·전용 가속기, 메모리·인터커넥트 아키텍처.
- **[서베이 (Surveys)](surveys/index.md)** (0) — AI 인프라 분야를 정리한 서베이·튜토리얼 논문.
- **[도구 (Tools)](tools/index.md)** (7) — 오픈소스 프레임워크·라이브러리·벤치마크.

## ⭐ 필독 논문

- ⭐ [DFlash: Block Diffusion for Flash Speculative Decoding](inference/dflash.md) — ICML 2026
- ⭐ [Gated DeltaNet-2: Decoupling Erase and Write in Linear Attention](kernels/gated-deltanet-2.md) — NeurIPS 2026
- ⭐ [DeepSeek-R1: Incentivizing Reasoning Capability in LLMs via Reinforcement Learning](training/deepseek-r1.md) — Nature 2025
- ⭐ [Efficient Memory Management for Large Language Model Serving with PagedAttention](inference/pagedattention.md) — SOSP 2023
- ⭐ [Transformers are RNNs: Fast Autoregressive Transformers with Linear Attention](inference/linear-transformer.md) — ICML 2020

## 최근 추가된 논문

- ⭐ [DeepSeek-R1: Incentivizing Reasoning Capability in LLMs via Reinforcement Learning](training/deepseek-r1.md) — `training` · 2026-12-11
- [GLM-5: from Vibe Coding to Agentic Engineering](training/glm-5.md) — `training` · 2026-12-11
- [On the Design of Qwen3.8-Next Architecture: Evaluation, Efficiency, and Training Stability](training/qwen3-8-next.md) — `training` · 2026-12-11
- [Generating Long Sequences with Sparse Transformers](training/sparse-transformer.md) — `training` · 2026-12-11
- [Outrageously Large Neural Networks: The Sparsely-Gated Mixture-of-Experts Layer](training/sparsely-gated-moe.md) — `training` · 2026-12-11
- [DeepSeek-V4.1-Flash: Pushing the Limits of KV Cache Compression](inference/deepseek-v4-1-flash.md) — `inference` · 2026-12-11
- ⭐ [DFlash: Block Diffusion for Flash Speculative Decoding](inference/dflash.md) — `inference` · 2026-12-11
- [DSpark: Confidence-Scheduled Speculative Decoding with Semi-Autoregressive Generation](inference/dspark.md) — `inference` · 2026-12-11
- ⭐ [Transformers are RNNs: Fast Autoregressive Transformers with Linear Attention](inference/linear-transformer.md) — `inference` · 2026-12-11
- [MFlashKV: LLM Model and Storage Infrastructure Co-Design for High-Performance Sparse Attention Serving](inference/mflashkv.md) — `inference` · 2026-12-11

---

변경 이력: [log.md](log.md) · 큐레이션 규칙: [CLAUDE.md](CLAUDE.md) · 구조: [README.md](README.md)
