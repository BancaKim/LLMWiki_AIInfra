---
type: Concept
title: "루프라인 모델 (Roofline Model)"
description: "산술 집약도(FLOPs/byte)로 연산이 연산 병목인지 메모리 대역폭 병목인지 판단하는 성능 모델."
tags: [ai-infra, performance-model, arithmetic-intensity]
timestamp: 2026-12-11
---

# 루프라인 모델 (Roofline Model)

[← 개념 목록](index.md)

## 정의

연산 하나의 **산술 집약도(arithmetic intensity)** = 수행 FLOPs ÷ 메모리에서 옮긴 바이트.
달성 가능한 성능의 상한은 `min(최대 연산 처리량, 메모리 대역폭 × 산술 집약도)` 이다.
그래프로 그리면 기울어진 "메모리 지붕"과 평평한 "연산 지붕"이 만나는 **리지 포인트(ridge point)** 가 생긴다.
집약도가 리지 포인트보다 낮으면 **메모리 병목(memory-bound)**, 높으면 **연산 병목(compute-bound)** 이다.

## 왜 중요한가

최적화 방향을 정해 준다. 메모리 병목인 연산은 연산을 줄여도 빨라지지 않고, 데이터 이동을 줄이거나 재사용을 늘려야 한다.

- LLM 추론의 **프리필**은 많은 토큰을 한 번에 처리해 큰 행렬 곱이 되므로 연산 병목에 가깝고,
  **디코드**는 토큰 하나씩 처리해 가중치·[KV 캐시](kv-cache.md) 를 읽는 데 비해 연산이 적어 메모리 병목이 되기 쉽다
  → [프리필/디코드](prefill-and-decode.md), [배칭](continuous-batching.md) 이 중요한 이유.
- 배치를 키우면 같은 가중치를 여러 요청이 재사용해 디코드의 산술 집약도가 올라간다.
- [양자화](quantization.md) 는 옮길 바이트를 줄여 메모리 병목 연산을 빠르게 한다.

## 함께 볼 개념

[GPU 메모리 계층](gpu-memory-hierarchy.md) · [커널 융합](kernel-fusion.md)

## 관련 논문

- [DSpark: Confidence-Scheduled Speculative Decoding with Semi-Autoregressive Generation](../inference/dspark.md) — 병렬 초안 모델의 접미부 수용률 감쇠와 고부하 시 검증 낭비를, 병렬 백본에 경량 순차 헤드를 붙인 반자기회귀 초안과 보정된 신뢰도·엔진 처리량 프로파일로 요청별 검증 길이를 정하는 하드웨어 인지 스케줄러로 해결해 DeepSeek-V4 서빙에 배치한 추측 디코딩 프레임워크.
- [MiniMax Sparse Attention](../inference/minimax-sparse-attention.md) — GQA 그룹마다 경량 인덱서가 top-k KV 블록을 골라 그 블록에만 softmax 어텐션을 계산하고, exp-free top-k 와 KV-outer 희소 어텐션 커널을 함께 설계해 1M 문맥에서 어텐션 FLOPs 를 28.4× 줄이고 H800 에서 prefill 14.2×·decode 7.6× 속도를 낸 블록 희소 어텐션.
- [MiniMax-M4: Scaling Model Intelligence Under Compute Constraints](../systems/minimax-m4.md) — HBM·연산이 제한된 이종 가속기에서 2.74T MoE 모델을 학습·서빙하기 위해, 하드웨어에 맞춘 희소 어텐션 MSA2·SSD 기반 KV 저장(MFlashKV)·전력 인지 추론 최적화·RL 인프라(Forge)를 모델과 함께 공동 설계한 기술 보고서.
- [MemLLM: End-to-end In-Storage Acceleration of On-device Retrieval-Augmented Generation using Precomputed KV Caches](../hardware/memllm.md) — 온디바이스 RAG 에서 사전 계산 KV 캐시를 좁은 PCIe 로 옮기느라 생기는 I/O 병목을, 선택적 재계산과 쿼리 어텐션을 한 번의 NAND 읽기로 합친 융합 커널과 NAND 채널별 Elastic-SIMD 가속기로 어텐션 전체를 SSD 안에서 실행해 없앤 스토리지 내 연산 구조.
