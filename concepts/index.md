---
type: Index
title: 개념 (Concepts)
description: 병렬화·메모리·통신·서빙 등 AI 인프라 논문을 읽는 데 필요한 공통 개념.
timestamp: '2026-12-11'
---

# 개념 (Concepts)

[← 위키 홈](../index.md)

병렬화·메모리·통신·서빙 등 AI 인프라 논문을 읽는 데 필요한 공통 개념.

이 섹션에는 **18개**의 노트가 있습니다.

- [AI 인프라 지도 (Overview)](ai-infra-overview.md) — AI 인프라 논문을 학습·추론·커널·시스템·하드웨어 축으로 나눠 보는 이 위키의 출발점.
- [GPU 메모리 계층 (GPU Memory Hierarchy)](gpu-memory-hierarchy.md) — 레지스터·온칩 SRAM·HBM 으로 이어지는 GPU 메모리 계층과, 데이터 이동이 성능을 좌우하는 이유.
- [KV 캐시 (KV Cache)](kv-cache.md) — 자기회귀 디코딩에서 이전 토큰들의 어텐션 키·값을 저장해 재사용하는 메모리 구조이자 LLM 서빙의 핵심 자원.
- [LLM 서빙 지표 (Serving Metrics)](llm-serving-metrics.md) — TTFT·TPOT·처리량·goodput·SLO 등 LLM 서빙 시스템을 평가할 때 쓰는 지표의 정의와 상충 관계.
- [데이터 병렬 (Data Parallelism)](data-parallelism.md) — 모델을 장치마다 복제하고 미니배치를 나눠 처리한 뒤 그래디언트를 all-reduce 로 합치는 가장 기본적인 분산 학습 방식.
- [루프라인 모델 (Roofline Model)](roofline-model.md) — 산술 집약도(FLOPs/byte)로 연산이 연산 병목인지 메모리 대역폭 병목인지 판단하는 성능 모델.
- [샤딩 데이터 병렬 — ZeRO·FSDP (Sharded Data Parallelism)](sharded-data-parallelism.md) — 데이터 병렬의 중복 저장을 없애기 위해 옵티마이저 상태·그래디언트·파라미터를 장치들에 나눠 보관하는 방식.
- [양자화 (Quantization)](quantization.md) — 가중치·활성화·KV 캐시를 INT8·INT4·FP8 같은 적은 비트로 표현해 메모리와 대역폭을 줄이는 기법.
- [연속 배칭 (Continuous Batching)](continuous-batching.md) — 요청 단위가 아니라 디코딩 반복(iteration) 단위로 배치를 다시 구성해, 끝난 요청 자리에 새 요청을 즉시 넣는 LLM 서빙 스케줄링.
- [전문가 병렬 (Expert Parallelism)](expert-parallelism.md) — Mixture-of-Experts 모델의 전문가(expert)들을 여러 장치에 나눠 두고 토큰을 all-to-all 로 보내는 병렬 방식.
- [집합 통신 (Collective Communication)](collective-communication.md) — all-reduce·all-gather·reduce-scatter·all-to-all 처럼 여러 장치가 함께 참여하는 통신 연산과 그 알고리즘.
- [추측 디코딩 (Speculative Decoding)](speculative-decoding.md) — 작은 초안 모델이 여러 토큰을 미리 제안하고 큰 모델이 한 번에 검증해, 출력 분포를 바꾸지 않고 디코딩을 빠르게 하는 기법.
- [커널 융합 (Kernel Fusion)](kernel-fusion.md) — 여러 연산을 하나의 GPU 커널로 합쳐 중간 결과의 메모리 왕복과 커널 실행 오버헤드를 없애는 최적화.
- [텐서 병렬 (Tensor Parallelism)](tensor-parallelism.md) — 한 레이어의 가중치 행렬을 여러 장치로 쪼개 같은 연산을 나눠 계산하는 모델 병렬 방식.
- [파이프라인 병렬 (Pipeline Parallelism)](pipeline-parallelism.md) — 모델의 레이어를 여러 단계(stage)로 나눠 장치에 배치하고 마이크로배치를 흘려 보내는 모델 병렬 방식.
- [프리필과 디코드 (Prefill and Decode)](prefill-and-decode.md) — LLM 추론의 두 단계 — 프롬프트 전체를 한 번에 처리하는 프리필과 토큰을 하나씩 생성하는 디코드 — 의 서로 다른 성질과 분리 서빙.
- [혼합 정밀도 학습 (Mixed-Precision Training)](mixed-precision-training.md) — FP16·BF16·FP8 같은 낮은 정밀도로 계산하면서 정확도에 민감한 부분은 높은 정밀도로 유지해 속도와 메모리를 얻는 학습 기법.
- [활성화 재계산 (Activation Checkpointing)](activation-checkpointing.md) — 역전파에 필요한 활성화를 모두 저장하지 않고 일부만 저장했다가 다시 계산해 메모리를 줄이는 기법.
