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
