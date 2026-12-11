---
type: Concept
title: "KV 캐시 (KV Cache)"
description: "자기회귀 디코딩에서 이전 토큰들의 어텐션 키·값을 저장해 재사용하는 메모리 구조이자 LLM 서빙의 핵심 자원."
tags: [ai-infra, kv-cache, llm-serving, memory]
timestamp: 2026-12-11
---

# KV 캐시 (KV Cache)

[← 개념 목록](index.md)

## 정의

트랜스포머 디코더는 새 토큰을 만들 때 이전 모든 토큰의 어텐션 **키(K)·값(V)** 이 필요하다. 매번 다시 계산하지 않도록
레이어마다 K·V 를 저장해 두는 것이 KV 캐시다. 크기는 대략 `2 × 레이어 수 × KV 헤드 수 × 헤드 차원 × 시퀀스 길이 × 배치 × 바이트 수` 에 비례한다.

## 왜 중요한가

서빙에서 HBM 의 상당 부분을 KV 캐시가 차지하므로, **동시에 처리할 수 있는 요청 수(=처리량)** 가 KV 캐시 관리에 달려 있다.

- **메모리 관리** — 요청마다 길이가 달라 연속 공간을 미리 잡으면 단편화로 낭비가 크다. 고정 크기 블록으로 나눠
  가상 메모리처럼 관리하는 페이징 방식(vLLM 의 PagedAttention, [arXiv:2309.06180](https://arxiv.org/abs/2309.06180), SOSP 2023)이 대표적이다.
- **재사용** — 공통 프롬프트(시스템 프롬프트, 대화 이력)의 KV 를 요청 간에 공유하는 **프리픽스 캐싱**.
- **축소** — MQA·GQA 로 KV 헤드 수를 줄이거나, KV 를 [양자화](quantization.md)·압축·토큰 선택(eviction)으로 줄인다.
- **계층화·이동** — CPU 메모리·SSD 로 내리거나, [프리필/디코드 분리](prefill-and-decode.md) 시 GPU 간에 전송한다.

## 함께 볼 개념

[연속 배칭](continuous-batching.md) · [루프라인 모델](roofline-model.md) · [서빙 지표](llm-serving-metrics.md)
