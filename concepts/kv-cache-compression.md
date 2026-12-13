---
type: Concept
title: KV 캐시 압축 (KV Cache Compression)
description: 토큰당 KV 캐시 크기를 엔트리 크기·시퀀스·레이어 축에서 줄여 긴 컨텍스트 서빙의 메모리·저장·전송 비용을 낮추는 기법군.
tags: [ai-infra, concept]
generated_by: Claude Code (scheduled inbox ingest)
timestamp: "2026-12-11"
---

# KV 캐시 압축 (KV Cache Compression)

[← 개념 목록](index.md)

## 정의

KV 캐시 압축은 자기회귀 디코딩에서 재사용하는 키·값 텐서의 저장량을 줄이는 기법들을 통칭한다. 줄일 수 있는 축은 대략 세 가지다. 첫째는 **엔트리 크기** 축으로, 여러 어텐션 헤드가 KV 를 공유하는 GQA·MQA, 작은 잠재 벡터로 KV 를 표현하는 MLA, 그리고 KV 를 FP8·FP4 같은 낮은 비트로 저장하는 양자화가 여기에 속한다. 둘째는 **시퀀스** 축으로, 여러 토큰을 하나의 압축 엔트리로 합치거나 중요하지 않은 토큰을 버리는(eviction) 방식이다. 셋째는 **레이어** 축으로, 인접하거나 먼 층이 같은 KV 를 공유하거나 한 층의 출력에서 여러 층의 KV 를 투영해 층별 캐시를 따로 두지 않는 방식이다. 이 축들은 곱셈으로 작용하므로 함께 적용하면 효과가 누적된다.

## 왜 중요한가

긴 컨텍스트와 다중 턴 에이전트 워크로드에서는 KV 캐시가 모델 가중치보다 커지기 쉽고, GPU HBM 에 들어갈 동시 요청 수와 배치 크기를 직접 제한한다. 또 프리픽스 재사용을 위해 KV 를 호스트 메모리나 SSD 에 보관하고 옮길 때는 저장 용량과 네트워크·PCIe 대역폭이 병목이 된다. KV 를 압축하면 HBM 용량, 오프로딩 계층의 저장 비용, 캐시 이동 시간이 함께 줄어 서빙 처리량과 비용이 개선된다. 다만 압축은 정보 손실을 동반하므로, 정확도 저하를 막기 위해 학습 단계에서 압축 구조나 양자화를 함께 학습시키는 경우가 많고, 압축 형식이 어텐션 커널·저장 단위와 잘 맞아야 실제 속도 이득으로 이어진다.

## 관련 논문

- [DeepSeek-V4.1-Flash: Pushing the Limits of KV Cache Compression](../inference/deepseek-v4-1-flash.md)
- [DeepSeek-V3.2: Pushing the Frontier of Open Large Language Models](../training/deepseek-v3-2.md) — 장문맥 효율과 오픈 모델의 추론·에이전트 성능 격차를 줄이기 위해, 경량 인덱서가 top-k 토큰을 고르는 DeepSeek Sparse Attention(DSA)을 계속 학습으로 도입하고, Keep Routing 등 MoE RL 안정화 장치로 사전학습 비용의 10% 를 넘는 RL 을 돌리며 대규모 합성 에이전트 과제로 후학습한 모델 보고서다.
- [MemLLM: End-to-end In-Storage Acceleration of On-device Retrieval-Augmented Generation using Precomputed KV Caches](../hardware/memllm.md) — 온디바이스 RAG 에서 사전 계산 KV 캐시를 좁은 PCIe 로 옮기느라 생기는 I/O 병목을, 선택적 재계산과 쿼리 어텐션을 한 번의 NAND 읽기로 합친 융합 커널과 NAND 채널별 Elastic-SIMD 가속기로 어텐션 전체를 SSD 안에서 실행해 없앤 스토리지 내 연산 구조.
