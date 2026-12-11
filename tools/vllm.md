---
type: Tool
title: "vLLM"
description: "PagedAttention 기반 KV 캐시 관리와 연속 배칭을 갖춘 오픈소스 LLM 추론·서빙 엔진."
tags: [ai-infra, llm-serving, inference-engine]
resource: https://github.com/vllm-project/vllm
timestamp: 2026-12-11
---

# vLLM

[← 도구 목록](index.md)

> 저장소: https://github.com/vllm-project/vllm


오픈소스 LLM 추론·서빙 엔진. [KV 캐시](../concepts/kv-cache.md) 를 고정 크기 블록으로 관리하는 **PagedAttention**
(Kwon et al., [arXiv:2309.06180](https://arxiv.org/abs/2309.06180), SOSP 2023)에서 출발했고 [연속 배칭](../concepts/continuous-batching.md),
프리픽스 캐싱, [추측 디코딩](../concepts/speculative-decoding.md), [양자화](../concepts/quantization.md), 텐서·파이프라인 병렬 등을 지원한다.
