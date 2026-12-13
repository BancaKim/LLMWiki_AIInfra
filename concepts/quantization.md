---
type: Concept
title: "양자화 (Quantization)"
description: "가중치·활성화·KV 캐시를 INT8·INT4·FP8 같은 적은 비트로 표현해 메모리와 대역폭을 줄이는 기법."
tags: [ai-infra, quantization, inference, compression]
timestamp: 2026-12-11
---

# 양자화 (Quantization)

[← 개념 목록](index.md)

## 정의

값을 적은 비트의 정수·저정밀 부동소수로 바꾸고 스케일(과 영점)로 원래 범위를 복원한다. 무엇을 양자화하느냐에 따라 나뉜다.

| 종류 | 효과 |
|------|------|
| **가중치 전용 (예: W4A16)** | 가중치 읽기 바이트 감소 → 메모리 병목인 디코드가 빨라짐, 모델이 적은 GPU 에 들어감 |
| **가중치+활성화 (예: W8A8, FP8)** | 저정밀 행렬 곱으로 연산 처리량도 증가 → 프리필·대배치에 유리 |
| **KV 캐시 양자화** | [KV 캐시](kv-cache.md) 용량 감소 → 더 긴 문맥·더 많은 동시 요청 |

## 왜 중요한가

LLM 추론 비용의 큰 부분이 메모리 용량과 대역폭이기 때문이다([루프라인 모델](roofline-model.md)).

- **PTQ vs QAT** — 학습 후 보정 데이터로 양자화(PTQ)하는 방법이 대규모 모델에서 주로 쓰이고, 학습 중 양자화를 반영하는 QAT 는 비용이 크다.
- **이상치(outlier)** — 일부 채널의 큰 활성화 값이 정확도 손실의 주원인이어서, 스케일 이동·회전·혼합 정밀도 같은 처리가 연구된다.
- **커널** — 비트를 줄여도 이를 빠르게 푸는 전용 커널이 없으면 속도 이득이 없다 → [커널](kernel-fusion.md) 연구와 맞물린다.

## 함께 볼 개념

[혼합 정밀도 학습](mixed-precision-training.md)

## 관련 논문

- [MiniMax-M4: Scaling Model Intelligence Under Compute Constraints](../systems/minimax-m4.md) — HBM·연산이 제한된 이종 가속기에서 2.74T MoE 모델을 학습·서빙하기 위해, 하드웨어에 맞춘 희소 어텐션 MSA2·SSD 기반 KV 저장(MFlashKV)·전력 인지 추론 최적화·RL 인프라(Forge)를 모델과 함께 공동 설계한 기술 보고서.
- [DeepSeek-V4.1-Flash: Pushing the Limits of KV Cache Compression](../inference/deepseek-v4-1-flash.md) — 장기 에이전트 워크로드의 KV 캐시 저장·프리필 비용을 줄이기 위해 Causal Encoder-Decoder, 층 간 KV·인덱스를 재사용하는 CSA2, FP4 KV 캐시, SWA Bounded Replay 를 결합해 전역 KV 를 토큰당 890 바이트(V4-Flash 의 약 1/4), persistent KV 를 약 1/8 로 줄인 1M 컨텍스트 멀티모달 MoE 모델.
- [MFlashKV: LLM Model and Storage Infrastructure Co-Design for High-Performance Sparse Attention Serving](../inference/mflashkv.md) — 희소 어텐션 모델의 KV 기록을 분리형 SSD 풀에 두고도 HBM 수준 속도로 서빙하기 위해, 학습된 2-layer lookahead 선택·Softmax Pool FP4 인덱스·4 KiB 페이지 정렬 KV·전역 LRU 캐시·GPU 주도 RDMA–NVMe 엔진을 공동 설계한 시스템.
- [GLM-5: from Vibe Coding to Agentic Engineering](../training/glm-5.md) — 장기 에이전트 작업용 744B MoE 모델의 학습·추론 비용과 에이전트 RL 의 GPU 유휴 문제를, dense MLA 모델의 DSA 희소 어텐션 연속 학습과 학습·추론을 분리한 비동기 에이전트 RL 인프라(slime·TITO·DP-aware 라우팅)로 해결한 기술 보고서.
- [MemLLM: End-to-end In-Storage Acceleration of On-device Retrieval-Augmented Generation using Precomputed KV Caches](../hardware/memllm.md) — 온디바이스 RAG 에서 사전 계산 KV 캐시를 좁은 PCIe 로 옮기느라 생기는 I/O 병목을, 선택적 재계산과 쿼리 어텐션을 한 번의 NAND 읽기로 합친 융합 커널과 NAND 채널별 Elastic-SIMD 가속기로 어텐션 전체를 SSD 안에서 실행해 없앤 스토리지 내 연산 구조.
