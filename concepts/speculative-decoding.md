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

## 관련 논문

- [DFlash: Block Diffusion for Flash Speculative Decoding](../inference/dflash.md) — 자기회귀 초안 생성의 순차 비용 때문에 막혀 있던 추측 디코딩 속도를, 대상 모델 은닉 특징을 모든 초안 레이어의 KV 에 주입한 경량 블록 확산 초안 모델로 한 번의 순전파에 토큰 블록을 만들어 끌어올린 기법.
- [DSpark: Confidence-Scheduled Speculative Decoding with Semi-Autoregressive Generation](../inference/dspark.md) — 병렬 초안 모델의 접미부 수용률 감쇠와 고부하 시 검증 낭비를, 병렬 백본에 경량 순차 헤드를 붙인 반자기회귀 초안과 보정된 신뢰도·엔진 처리량 프로파일로 요청별 검증 길이를 정하는 하드웨어 인지 스케줄러로 해결해 DeepSeek-V4 서빙에 배치한 추측 디코딩 프레임워크.
- [DeepSeek-R1: Incentivizing Reasoning Capability in LLMs via Reinforcement Learning](../training/deepseek-r1.md) — 사람이 주석한 추론 궤적 없이 LLM 의 추론 능력을 키우기 위해, DeepSeek-V3-Base 에 규칙 기반 정답 보상과 GRPO 로 대규모 강화학습을 적용하고(R1-Zero) cold-start SFT·리젝션 샘플링·선호 보상을 더한 다단계 파이프라인(R1)과 전용 RL 인프라를 제시한 논문이다.
- [On the Design of Qwen3.8-Next Architecture: Evaluation, Efficiency, and Training Stability](../training/qwen3-8-next.md) — 125B-A6B MoE 인 Qwen3.8-Flash-Next 를 GDN 하이브리드 어텐션·압축 인덱서 희소 어텐션(QSA)·게이트 잔차(GR)·n-gram 임베딩과 Muon 옵티마이저로 설계하고, 손실·단계별 비용·하이퍼파라미터·학습 안정성을 함께 평가해 이전 397B-A17B 플래그십 수준의 품질을 약 1/9 학습 FLOPs 로 얻은 아키텍처 보고서.
- [MiniMax-M4: Scaling Model Intelligence Under Compute Constraints](../systems/minimax-m4.md) — HBM·연산이 제한된 이종 가속기에서 2.74T MoE 모델을 학습·서빙하기 위해, 하드웨어에 맞춘 희소 어텐션 MSA2·SSD 기반 KV 저장(MFlashKV)·전력 인지 추론 최적화·RL 인프라(Forge)를 모델과 함께 공동 설계한 기술 보고서.
- [DeepSeek-V4.1-Flash: Pushing the Limits of KV Cache Compression](../inference/deepseek-v4-1-flash.md) — 장기 에이전트 워크로드의 KV 캐시 저장·프리필 비용을 줄이기 위해 Causal Encoder-Decoder, 층 간 KV·인덱스를 재사용하는 CSA2, FP4 KV 캐시, SWA Bounded Replay 를 결합해 전역 KV 를 토큰당 890 바이트(V4-Flash 의 약 1/4), persistent KV 를 약 1/8 로 줄인 1M 컨텍스트 멀티모달 MoE 모델.
- [GLM-5: from Vibe Coding to Agentic Engineering](../training/glm-5.md) — 장기 에이전트 작업용 744B MoE 모델의 학습·추론 비용과 에이전트 RL 의 GPU 유휴 문제를, dense MLA 모델의 DSA 희소 어텐션 연속 학습과 학습·추론을 분리한 비동기 에이전트 RL 인프라(slime·TITO·DP-aware 라우팅)로 해결한 기술 보고서.
