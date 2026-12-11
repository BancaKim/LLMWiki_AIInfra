---
type: Concept
title: "전문가 병렬 (Expert Parallelism)"
description: "Mixture-of-Experts 모델의 전문가(expert)들을 여러 장치에 나눠 두고 토큰을 all-to-all 로 보내는 병렬 방식."
tags: [ai-infra, moe, parallelism, all-to-all]
timestamp: 2026-12-11
---

# 전문가 병렬 (Expert Parallelism)

[← 개념 목록](index.md)

## 정의

**Mixture-of-Experts(MoE)** 레이어는 여러 개의 전문가 FFN 과 라우터를 두고, 토큰마다 상위 k 개 전문가만 계산한다.
전문가 병렬은 전문가들을 장치에 분산하고, 라우팅 결과에 따라 토큰을 해당 전문가가 있는 장치로 보냈다가
결과를 되돌려 받는다. 이 교환이 [all-to-all](collective-communication.md) 통신이다.

## 왜 중요한가

MoE 는 파라미터 수에 비해 토큰당 계산량이 작아 큰 모델을 상대적으로 싸게 학습·서빙할 수 있지만, 시스템 문제가 따른다.

- **all-to-all 통신 비용** — 레이어마다 두 번의 all-to-all 이 생기고, 노드 사이 대역폭이 병목이 되기 쉽다.
- **부하 불균형** — 특정 전문가에 토큰이 몰리면 그 장치가 느려진다. 보조 손실, 용량 제한(capacity factor), 토큰 드롭,
  동적 재배치 등으로 다룬다.
- **서빙** — 전문가 가중치가 커서 메모리 배치와 배치 크기가 성능을 크게 좌우한다.

## 함께 볼 개념

[텐서 병렬](tensor-parallelism.md) · [데이터 병렬](data-parallelism.md)

## 관련 논문

- [DeepSeek-R1: Incentivizing Reasoning Capability in LLMs via Reinforcement Learning](../training/deepseek-r1.md) — 사람이 주석한 추론 궤적 없이 LLM 의 추론 능력을 키우기 위해, DeepSeek-V3-Base 에 규칙 기반 정답 보상과 GRPO 로 대규모 강화학습을 적용하고(R1-Zero) cold-start SFT·리젝션 샘플링·선호 보상을 더한 다단계 파이프라인(R1)과 전용 RL 인프라를 제시한 논문이다.
- [MiniMax-M4: Scaling Model Intelligence Under Compute Constraints](../systems/minimax-m4.md) — HBM·연산이 제한된 이종 가속기에서 2.74T MoE 모델을 학습·서빙하기 위해, 하드웨어에 맞춘 희소 어텐션 MSA2·SSD 기반 KV 저장(MFlashKV)·전력 인지 추론 최적화·RL 인프라(Forge)를 모델과 함께 공동 설계한 기술 보고서.
- [MFlashKV: LLM Model and Storage Infrastructure Co-Design for High-Performance Sparse Attention Serving](../inference/mflashkv.md) — 희소 어텐션 모델의 KV 기록을 분리형 SSD 풀에 두고도 HBM 수준 속도로 서빙하기 위해, 학습된 2-layer lookahead 선택·Softmax Pool FP4 인덱스·4 KiB 페이지 정렬 KV·전역 LRU 캐시·GPU 주도 RDMA–NVMe 엔진을 공동 설계한 시스템.
- [Outrageously Large Neural Networks: The Sparsely-Gated Mixture-of-Experts Layer](../training/sparsely-gated-moe.md) — 모델 용량을 늘리면 연산이 비례해 늘어나는 문제를, 게이팅 네트워크가 예제마다 수천 개 FFN 전문가 중 소수만 고르는 Sparsely-Gated MoE 층과 noisy top-k 게이팅·부하 균형 손실·데이터/전문가 병렬 혼합 학습으로 해결해 최대 1370억 파라미터 MoE 로 언어 모델링·번역 성능을 낮은 연산으로 끌어올린 논문.
