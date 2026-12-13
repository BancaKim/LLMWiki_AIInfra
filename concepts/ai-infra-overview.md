---
type: Concept
title: "AI 인프라 지도 (Overview)"
description: "AI 인프라 논문을 학습·추론·커널·시스템·하드웨어 축으로 나눠 보는 이 위키의 출발점."
tags: [ai-infra, overview]
timestamp: 2026-12-11
---

# AI 인프라 지도 (Overview)

[← 개념 목록](index.md)

AI 인프라는 **대규모 모델을 학습하고 서빙하는 데 필요한 소프트웨어·하드웨어 시스템 전체**를 말한다.
논문은 대개 "어떤 자원(연산·메모리·통신·전력·비용)이 병목인가"를 정의하고, 그 병목을 줄이는 시스템 설계를 제안한다.

## 한눈에 보는 구조

| 축 | 핵심 질문 | 주요 개념 |
|----|-----------|-----------|
| **분산 학습** ([training](../training/index.md)) | 한 장의 GPU 에 안 들어가는 모델을 어떻게 나눠 빠르게 학습하나 | [데이터 병렬](data-parallelism.md) · [텐서 병렬](tensor-parallelism.md) · [파이프라인 병렬](pipeline-parallelism.md) · [ZeRO/FSDP 샤딩](sharded-data-parallelism.md) · [전문가 병렬](expert-parallelism.md) · [혼합 정밀도](mixed-precision-training.md) · [활성화 재계산](activation-checkpointing.md) |
| **추론·서빙** ([inference](../inference/index.md)) | 지연시간 목표를 지키며 GPU 당 처리량을 어떻게 높이나 | [KV 캐시](kv-cache.md) · [연속 배칭](continuous-batching.md) · [프리필/디코드](prefill-and-decode.md) · [추측 디코딩](speculative-decoding.md) · [양자화](quantization.md) · [서빙 지표](llm-serving-metrics.md) |
| **커널·컴파일러** ([kernels](../kernels/index.md)) | 같은 연산을 하드웨어 한계에 가깝게 돌리려면 | [GPU 메모리 계층](gpu-memory-hierarchy.md) · [루프라인 모델](roofline-model.md) · [커널 융합](kernel-fusion.md) |
| **클러스터·시스템** ([systems](../systems/index.md)) | 수천 장의 GPU 를 어떻게 묶고, 나누고, 장애에서 살리나 | [집합 통신](collective-communication.md) · 스케줄링 · 체크포인트 |
| **하드웨어** ([hardware](../hardware/index.md)) | 연산·메모리·인터커넥트를 어떻게 설계하나 | 가속기 아키텍처 · HBM · 인터커넥트 |

## 읽는 순서 추천

1. [루프라인 모델](roofline-model.md) 과 [GPU 메모리 계층](gpu-memory-hierarchy.md) — "연산 병목인가, 메모리 병목인가"를 가르는 기본 틀.
2. 학습 쪽: [데이터 병렬](data-parallelism.md) → [샤딩](sharded-data-parallelism.md) → [텐서](tensor-parallelism.md)·[파이프라인](pipeline-parallelism.md) 병렬 → [집합 통신](collective-communication.md).
3. 서빙 쪽: [프리필/디코드](prefill-and-decode.md) → [KV 캐시](kv-cache.md) → [연속 배칭](continuous-batching.md) → [서빙 지표](llm-serving-metrics.md).
4. 도구: [vLLM](../tools/vllm.md) · [SGLang](../tools/sglang.md) · [Megatron-LM](../tools/megatron-lm.md) · [DeepSpeed](../tools/deepspeed.md) · [NCCL](../tools/nccl.md) · [Triton](../tools/triton.md)

새 논문은 [`inbox/`](../inbox/README.md) 에 올리면 해당 섹션에 노트가 생기고, 관련 개념 노트의 **관련 논문** 목록에 자동으로 연결된다.

## 관련 논문

- [Transformers are RNNs: Fast Autoregressive Transformers with Linear Attention](../inference/linear-transformer.md) — 소프트맥스 어텐션의 O(N²) 비용과 느린 자기회귀 추론을, 커널 특징 맵 내적과 행렬곱 결합법칙으로 어텐션을 선형화하고 인과 어텐션을 고정 크기 상태의 RNN 으로 재구성해 해결한 논문이다.
- [DeepSeek-R1: Incentivizing Reasoning Capability in LLMs via Reinforcement Learning](../training/deepseek-r1.md) — 사람이 주석한 추론 궤적 없이 LLM 의 추론 능력을 키우기 위해, DeepSeek-V3-Base 에 규칙 기반 정답 보상과 GRPO 로 대규모 강화학습을 적용하고(R1-Zero) cold-start SFT·리젝션 샘플링·선호 보상을 더한 다단계 파이프라인(R1)과 전용 RL 인프라를 제시한 논문이다.
- [Generative Curation Yields Bigger and Better Data for Pretraining LLMs](../training/generative-curation.md) — 규칙 기반 추출기·필터 체인이 웹 데이터를 잘못 버리거나 망가뜨리는 문제를, LLM 이 자연어 명세(spec)대로 원시 HTML 을 걸러 학습 텍스트로 바꾸는 Generative Curation 과 이를 FastText·소형 트랜스포머·ModernBERT·Rust 추출기 캐스케이드로 증류해 웹 규모로 돌리는 방식으로 해결하고, 17.1T 토큰 Atlantic-CC 를 공개한 연구.
