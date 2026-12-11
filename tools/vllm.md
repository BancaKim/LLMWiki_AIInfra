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

## 관련 논문

- [DFlash: Block Diffusion for Flash Speculative Decoding](../inference/dflash.md) — 자기회귀 초안 생성의 순차 비용 때문에 막혀 있던 추측 디코딩 속도를, 대상 모델 은닉 특징을 모든 초안 레이어의 KV 에 주입한 경량 블록 확산 초안 모델로 한 번의 순전파에 토큰 블록을 만들어 끌어올린 기법.
- [DeepSeek-R1: Incentivizing Reasoning Capability in LLMs via Reinforcement Learning](../training/deepseek-r1.md) — 사람이 주석한 추론 궤적 없이 LLM 의 추론 능력을 키우기 위해, DeepSeek-V3-Base 에 규칙 기반 정답 보상과 GRPO 로 대규모 강화학습을 적용하고(R1-Zero) cold-start SFT·리젝션 샘플링·선호 보상을 더한 다단계 파이프라인(R1)과 전용 RL 인프라를 제시한 논문이다.
- [Efficient Memory Management for Large Language Model Serving with PagedAttention](../inference/pagedattention.md) — LLM 서빙에서 연속 할당·최대 길이 예약 때문에 KV 캐시 메모리가 단편화·중복으로 낭비되는 문제를, 운영체제의 가상 메모리·페이징처럼 KV 캐시를 비연속 고정 크기 블록으로 관리하는 PagedAttention 과 블록 공유·copy-on-write 를 갖춘 서빙 엔진 vLLM 으로 해결해 같은 지연에서 처리량을 2–4× 높인 논문.
