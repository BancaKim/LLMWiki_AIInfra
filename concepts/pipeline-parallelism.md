---
type: Concept
title: "파이프라인 병렬 (Pipeline Parallelism)"
description: "모델의 레이어를 여러 단계(stage)로 나눠 장치에 배치하고 마이크로배치를 흘려 보내는 모델 병렬 방식."
tags: [ai-infra, parallelism, model-parallelism, distributed-training]
timestamp: 2026-12-11
---

# 파이프라인 병렬 (Pipeline Parallelism)

[← 개념 목록](index.md)

## 정의

모델을 연속된 레이어 묶음(stage)으로 잘라 장치마다 하나씩 맡긴다. 미니배치를 여러 **마이크로배치**로 쪼개
앞 단계가 다음 마이크로배치를 처리하는 동안 뒤 단계가 이전 것을 처리하게 해 장치들을 동시에 일하게 한다.

## 왜 중요한가

단계 사이에는 경계의 활성화만 주고받으므로 통신량이 적어 **노드 사이**로 모델을 나눌 때 유리하다.

- **파이프라인 버블** — 시작과 끝에 일부 장치가 노는 구간이 생긴다. 마이크로배치 수를 늘리면 비율이 준다.
- **스케줄** — GPipe([arXiv:1811.06965](https://arxiv.org/abs/1811.06965))식 "전부 순전파 후 역전파", PipeDream 계열의 **1F1B**
  (순전파·역전파를 번갈아 수행해 보관할 활성화를 줄임), 단계를 여러 조각으로 나누는 interleaved 스케줄 등이 있다.
- **부하 균형** — 단계마다 계산량·메모리가 고르게 나뉘어야 가장 느린 단계에 끌려가지 않는다.

## 함께 볼 개념

[텐서 병렬](tensor-parallelism.md) · [데이터 병렬](data-parallelism.md) · [활성화 재계산](activation-checkpointing.md)

## 관련 논문

- [DeepSeek-R1: Incentivizing Reasoning Capability in LLMs via Reinforcement Learning](../training/deepseek-r1.md) — 사람이 주석한 추론 궤적 없이 LLM 의 추론 능력을 키우기 위해, DeepSeek-V3-Base 에 규칙 기반 정답 보상과 GRPO 로 대규모 강화학습을 적용하고(R1-Zero) cold-start SFT·리젝션 샘플링·선호 보상을 더한 다단계 파이프라인(R1)과 전용 RL 인프라를 제시한 논문이다.
- [MiniMax-M4: Scaling Model Intelligence Under Compute Constraints](../systems/minimax-m4.md) — HBM·연산이 제한된 이종 가속기에서 2.74T MoE 모델을 학습·서빙하기 위해, 하드웨어에 맞춘 희소 어텐션 MSA2·SSD 기반 KV 저장(MFlashKV)·전력 인지 추론 최적화·RL 인프라(Forge)를 모델과 함께 공동 설계한 기술 보고서.
- [DeepSeek-V4.1-Flash: Pushing the Limits of KV Cache Compression](../inference/deepseek-v4-1-flash.md) — 장기 에이전트 워크로드의 KV 캐시 저장·프리필 비용을 줄이기 위해 Causal Encoder-Decoder, 층 간 KV·인덱스를 재사용하는 CSA2, FP4 KV 캐시, SWA Bounded Replay 를 결합해 전역 KV 를 토큰당 890 바이트(V4-Flash 의 약 1/4), persistent KV 를 약 1/8 로 줄인 1M 컨텍스트 멀티모달 MoE 모델.
- [GLM-5: from Vibe Coding to Agentic Engineering](../training/glm-5.md) — 장기 에이전트 작업용 744B MoE 모델의 학습·추론 비용과 에이전트 RL 의 GPU 유휴 문제를, dense MLA 모델의 DSA 희소 어텐션 연속 학습과 학습·추론을 분리한 비동기 에이전트 RL 인프라(slime·TITO·DP-aware 라우팅)로 해결한 기술 보고서.
- [mHC: Manifold-Constrained Hyper-Connections](../training/mhc.md) — Hyper-Connections 의 넓힌 잔차 스트림이 대규모 학습에서 항등 사상을 잃어 신호가 폭발하는 문제를, 잔차 혼합 행렬을 Sinkhorn-Knopp 로 이중 확률 다양체에 사영해 해결하고 커널 융합·선택적 재계산·DualPipe 통신 중첩으로 n=4 에서 추가 학습 시간을 6.7% 로 억제한 논문이다.
