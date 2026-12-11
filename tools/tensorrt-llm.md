---
type: Tool
title: "TensorRT-LLM"
description: "NVIDIA GPU 에 최적화된 커널과 런타임으로 LLM 추론을 가속하는 NVIDIA 의 오픈소스 라이브러리."
tags: [ai-infra, llm-serving, inference-engine, nvidia]
resource: https://github.com/NVIDIA/TensorRT-LLM
timestamp: 2026-12-11
---

# TensorRT-LLM

[← 도구 목록](index.md)

> 저장소: https://github.com/NVIDIA/TensorRT-LLM


NVIDIA GPU 용 LLM 추론 라이브러리. 융합 어텐션 커널([커널 융합](../concepts/kernel-fusion.md)), 인플라이트 배칭([연속 배칭](../concepts/continuous-batching.md)),
페이징 [KV 캐시](../concepts/kv-cache.md), FP8·INT4 등 [양자화](../concepts/quantization.md), [추측 디코딩](../concepts/speculative-decoding.md) 을 지원한다.
