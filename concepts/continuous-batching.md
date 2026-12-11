---
type: Concept
title: "연속 배칭 (Continuous Batching)"
description: "요청 단위가 아니라 디코딩 반복(iteration) 단위로 배치를 다시 구성해, 끝난 요청 자리에 새 요청을 즉시 넣는 LLM 서빙 스케줄링."
tags: [ai-infra, batching, scheduling, llm-serving]
timestamp: 2026-12-11
---

# 연속 배칭 (Continuous Batching)

[← 개념 목록](index.md)

## 정의

정적 배칭은 배치의 모든 요청이 끝날 때까지 새 요청을 받지 못해, 짧은 요청이 긴 요청을 기다리고 GPU 가 논다.
**반복 단위 스케줄링(iteration-level scheduling)** 은 디코드 한 스텝마다 배치를 다시 짜서 끝난 요청을 빼고 대기 요청을 넣는다.
Orca(Yu et al., OSDI 2022)가 이 방식을 제안했고, 이후 대부분의 서빙 엔진이 기본으로 채택했다.

## 왜 중요한가

디코드는 메모리 병목이라([루프라인 모델](roofline-model.md)) 배치를 크게 유지할수록 처리량이 오른다. 연속 배칭은
지연시간을 크게 늘리지 않고 배치를 꽉 채운다.

- **프리필과 디코드 섞기** — 새 요청의 프리필이 진행 중인 디코드를 지연시킨다. 프리필을 조각내 디코드와 섞는
  chunked prefill, 또는 두 단계를 아예 다른 GPU 로 나누는 [분리 서빙](prefill-and-decode.md) 이 대안이다.
- **메모리와 함께 설계** — 배치에 넣을 수 있는 요청 수는 [KV 캐시](kv-cache.md) 여유 공간이 정한다. 선점(preemption)·스왑 정책이 필요하다.

## 함께 볼 개념

[서빙 지표](llm-serving-metrics.md) · 도구: [vLLM](../tools/vllm.md), [SGLang](../tools/sglang.md), [TensorRT-LLM](../tools/tensorrt-llm.md)

## 관련 논문

- [DSpark: Confidence-Scheduled Speculative Decoding with Semi-Autoregressive Generation](../inference/dspark.md) — 병렬 초안 모델의 접미부 수용률 감쇠와 고부하 시 검증 낭비를, 병렬 백본에 경량 순차 헤드를 붙인 반자기회귀 초안과 보정된 신뢰도·엔진 처리량 프로파일로 요청별 검증 길이를 정하는 하드웨어 인지 스케줄러로 해결해 DeepSeek-V4 서빙에 배치한 추측 디코딩 프레임워크.
- [Efficient Memory Management for Large Language Model Serving with PagedAttention](../inference/pagedattention.md) — LLM 서빙에서 연속 할당·최대 길이 예약 때문에 KV 캐시 메모리가 단편화·중복으로 낭비되는 문제를, 운영체제의 가상 메모리·페이징처럼 KV 캐시를 비연속 고정 크기 블록으로 관리하는 PagedAttention 과 블록 공유·copy-on-write 를 갖춘 서빙 엔진 vLLM 으로 해결해 같은 지연에서 처리량을 2–4× 높인 논문.
