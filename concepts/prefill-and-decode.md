---
type: Concept
title: "프리필과 디코드 (Prefill and Decode)"
description: "LLM 추론의 두 단계 — 프롬프트 전체를 한 번에 처리하는 프리필과 토큰을 하나씩 생성하는 디코드 — 의 서로 다른 성질과 분리 서빙."
tags: [ai-infra, prefill, decode, disaggregation, llm-serving]
timestamp: 2026-12-11
---

# 프리필과 디코드 (Prefill and Decode)

[← 개념 목록](index.md)

## 정의

- **프리필(prefill)**: 입력 프롬프트의 모든 토큰을 병렬로 처리해 [KV 캐시](kv-cache.md) 를 만들고 첫 토큰을 낸다. 큰 행렬 곱 → **연산 병목**에 가깝다. 첫 토큰 지연(TTFT)을 정한다.
- **디코드(decode)**: 토큰을 하나씩 생성하며 매 스텝 가중치와 KV 캐시를 읽는다 → **메모리 대역폭 병목**. 토큰 간 지연(TPOT)을 정한다.

## 왜 중요한가

성질이 다른 두 단계를 같은 GPU·같은 배치에서 돌리면 서로 간섭한다(프리필이 디코드를 막아 TPOT 이 튐).
그래서 다음 설계가 나왔다.

- **chunked prefill** — 프리필을 조각내 디코드 배치와 섞어 간섭을 줄인다.
- **프리필/디코드 분리(disaggregation)** — 두 단계를 다른 GPU 풀에서 실행하고 KV 캐시를 전송한다. 단계별로 병렬화 방식·자원량을
  따로 맞출 수 있다 (예: DistServe [arXiv:2401.09670](https://arxiv.org/abs/2401.09670) OSDI 2024, Splitwise ISCA 2024).
  대가는 KV 캐시 전송 대역폭과 시스템 복잡도다.

## 함께 볼 개념

[루프라인 모델](roofline-model.md) · [연속 배칭](continuous-batching.md) · [서빙 지표](llm-serving-metrics.md)
