---
type: Concept
title: "활성화 재계산 (Activation Checkpointing)"
description: "역전파에 필요한 활성화를 모두 저장하지 않고 일부만 저장했다가 다시 계산해 메모리를 줄이는 기법."
tags: [ai-infra, memory, recomputation]
timestamp: 2026-12-11
---

# 활성화 재계산 (Activation Checkpointing)

[← 개념 목록](index.md)

## 정의

역전파는 순전파의 중간 활성화를 필요로 한다. 활성화 재계산(gradient checkpointing)은 레이어 경계 등 일부 지점만 저장하고,
역전파 때 필요한 구간의 순전파를 **다시 계산**한다(Chen et al., [arXiv:1604.06174](https://arxiv.org/abs/1604.06174)).

## 왜 중요한가

긴 시퀀스·큰 배치에서는 활성화가 파라미터보다 많은 메모리를 차지한다. 재계산은 **연산을 조금 더 써서 메모리를 크게 아끼는**
거래이며, 어떤 텐서를 저장하고 어떤 것을 다시 계산할지(선택적 재계산)가 처리량을 좌우한다.

## 함께 볼 개념

[파이프라인 병렬](pipeline-parallelism.md) (단계별로 보관할 활성화 수) · [ZeRO/FSDP](sharded-data-parallelism.md) · [GPU 메모리 계층](gpu-memory-hierarchy.md)

## 관련 논문

- [Generating Long Sequences with Sparse Transformers](../training/sparse-transformer.md) — self-attention 의 시퀀스 길이 제곱 비용 때문에 긴 시퀀스를 자기회귀로 모델링하기 어려운 문제를, 어텐션을 strided·fixed 희소 패턴으로 인수분해해 O(n√n) 으로 줄이고 재계산·융합 블록 희소 커널·깊은 네트워크용 초기화를 더해 이미지·텍스트·오디오에서 길이 수만 스텝을 수백 층으로 학습한 논문.
- [Outrageously Large Neural Networks: The Sparsely-Gated Mixture-of-Experts Layer](../training/sparsely-gated-moe.md) — 모델 용량을 늘리면 연산이 비례해 늘어나는 문제를, 게이팅 네트워크가 예제마다 수천 개 FFN 전문가 중 소수만 고르는 Sparsely-Gated MoE 층과 noisy top-k 게이팅·부하 균형 손실·데이터/전문가 병렬 혼합 학습으로 해결해 최대 1370억 파라미터 MoE 로 언어 모델링·번역 성능을 낮은 연산으로 끌어올린 논문.
- [mHC: Manifold-Constrained Hyper-Connections](../training/mhc.md) — Hyper-Connections 의 넓힌 잔차 스트림이 대규모 학습에서 항등 사상을 잃어 신호가 폭발하는 문제를, 잔차 혼합 행렬을 Sinkhorn-Knopp 로 이중 확률 다양체에 사영해 해결하고 커널 융합·선택적 재계산·DualPipe 통신 중첩으로 n=4 에서 추가 학습 시간을 6.7% 로 억제한 논문이다.
