---
type: Concept
title: "데이터 병렬 (Data Parallelism)"
description: "모델을 장치마다 복제하고 미니배치를 나눠 처리한 뒤 그래디언트를 all-reduce 로 합치는 가장 기본적인 분산 학습 방식."
tags: [ai-infra, parallelism, distributed-training]
timestamp: 2026-12-11
---

# 데이터 병렬 (Data Parallelism)

[← 개념 목록](index.md)

## 정의

각 장치(GPU)가 **모델 전체 복사본**을 갖고, 전역 미니배치를 장치 수만큼 나눠 각자 순전파·역전파를 한다.
역전파가 끝나면 그래디언트를 [all-reduce](collective-communication.md) 로 평균 내 모든 복사본이 같은 업데이트를 하게 한다.

## 왜 중요한가

구현이 단순하고 장치 수에 따라 처리량이 잘 늘어 거의 모든 대규모 학습의 바깥 축으로 쓰인다.

- **한계 1 — 메모리**: 모든 장치가 파라미터·그래디언트·옵티마이저 상태를 중복 보관한다. 모델이 커지면
  [ZeRO/FSDP 샤딩](sharded-data-parallelism.md) 이나 [텐서](tensor-parallelism.md)·[파이프라인](pipeline-parallelism.md) 병렬과 결합한다.
- **한계 2 — 통신**: 매 스텝 그래디언트 크기만큼 all-reduce 가 필요하다. 역전파 계산과 통신을 겹치고(버킷팅),
  그래디언트 압축·누적으로 줄인다.
- **한계 3 — 큰 배치**: 장치를 늘리면 전역 배치가 커져 학습률 스케줄 등 최적화 쪽 조정이 필요할 수 있다.

## 3D 병렬

대규모 학습은 데이터·텐서·파이프라인 병렬을 겹쳐 쓴다(흔히 "3D 병렬"). 보통 통신이 잦은 텐서 병렬은 노드 안,
파이프라인은 노드 사이, 데이터 병렬은 가장 바깥에 둔다. 도구: [Megatron-LM](../tools/megatron-lm.md), [DeepSpeed](../tools/deepspeed.md).

## 관련 논문

- [DeepSeek-R1: Incentivizing Reasoning Capability in LLMs via Reinforcement Learning](../training/deepseek-r1.md) — 사람이 주석한 추론 궤적 없이 LLM 의 추론 능력을 키우기 위해, DeepSeek-V3-Base 에 규칙 기반 정답 보상과 GRPO 로 대규모 강화학습을 적용하고(R1-Zero) cold-start SFT·리젝션 샘플링·선호 보상을 더한 다단계 파이프라인(R1)과 전용 RL 인프라를 제시한 논문이다.
- [Outrageously Large Neural Networks: The Sparsely-Gated Mixture-of-Experts Layer](../training/sparsely-gated-moe.md) — 모델 용량을 늘리면 연산이 비례해 늘어나는 문제를, 게이팅 네트워크가 예제마다 수천 개 FFN 전문가 중 소수만 고르는 Sparsely-Gated MoE 층과 noisy top-k 게이팅·부하 균형 손실·데이터/전문가 병렬 혼합 학습으로 해결해 최대 1370억 파라미터 MoE 로 언어 모델링·번역 성능을 낮은 연산으로 끌어올린 논문.
