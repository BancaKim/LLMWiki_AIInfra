---
type: Concept
title: "추측 디코딩 (Speculative Decoding)"
description: "작은 초안 모델이 여러 토큰을 미리 제안하고 큰 모델이 한 번에 검증해, 출력 분포를 바꾸지 않고 디코딩을 빠르게 하는 기법."
tags: [ai-infra, decoding, latency, llm-serving]
timestamp: 2026-12-11
---

# 추측 디코딩 (Speculative Decoding)

[← 개념 목록](index.md)

## 정의

디코드는 토큰마다 큰 모델을 한 번씩 실행해야 해서 느리다. 추측 디코딩은 빠른 **초안(draft)** 이 k 개 토큰을 제안하면
**대상(target)** 모델이 그 k 개를 한 번의 순전파로 병렬 검증하고, 수용된 접두부까지 받아들인다.
수용·거절을 확률적으로 처리하면 **대상 모델의 출력 분포가 그대로 보존**된다
(Leviathan et al., [arXiv:2211.17192](https://arxiv.org/abs/2211.17192), ICML 2023; Chen et al., 2023).

## 왜 중요한가

디코드는 메모리 병목이라 한 번에 토큰 여러 개를 검증해도 비용이 크게 늘지 않는다([루프라인 모델](roofline-model.md)).
속도 향상은 **수용률**과 초안 비용에 달려 있다.

- **초안의 종류** — 별도 소형 모델, 대상 모델에 붙인 추가 헤드, 대상 모델의 일부 레이어(self-speculation), n-gram/검색 기반 초안.
- **트리 검증** — 여러 후보 시퀀스를 트리로 만들어 한 번에 검증해 수용 길이를 늘린다.
- **배치와의 관계** — 배치가 커지면 GPU 가 이미 바빠 이득이 줄어들 수 있어, 서빙 엔진에서는 부하에 따라 켜고 끄는 정책이 필요하다.

## 함께 볼 개념

[프리필과 디코드](prefill-and-decode.md) · [서빙 지표](llm-serving-metrics.md)
