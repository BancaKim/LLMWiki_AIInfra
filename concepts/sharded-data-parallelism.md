---
type: Concept
title: "샤딩 데이터 병렬 — ZeRO·FSDP (Sharded Data Parallelism)"
description: "데이터 병렬의 중복 저장을 없애기 위해 옵티마이저 상태·그래디언트·파라미터를 장치들에 나눠 보관하는 방식."
tags: [ai-infra, zero, fsdp, memory, distributed-training]
timestamp: 2026-12-11
---

# 샤딩 데이터 병렬 — ZeRO·FSDP (Sharded Data Parallelism)

[← 개념 목록](index.md)

## 정의

[데이터 병렬](data-parallelism.md) 은 모든 장치가 같은 상태를 중복 저장한다. **ZeRO**(Zero Redundancy Optimizer,
[arXiv:1910.02054](https://arxiv.org/abs/1910.02054), SC 2020)는 이 중복을 단계적으로 제거한다.

| 단계 | 나눠 보관하는 것 |
|------|------------------|
| ZeRO-1 | 옵티마이저 상태 (Adam 의 모멘트 등) |
| ZeRO-2 | + 그래디언트 |
| ZeRO-3 | + 파라미터 (필요할 때 all-gather 로 모았다가 버림) |

PyTorch 의 **FSDP**(Fully Sharded Data Parallel)는 ZeRO-3 와 같은 발상을 PyTorch 에 내장한 구현이다.

## 왜 중요한가

혼합 정밀도 + Adam 학습에서는 파라미터 자체보다 그래디언트·FP32 마스터 가중치·옵티마이저 상태가 훨씬 많은 메모리를 차지한다.
샤딩하면 장치 수에 거의 비례해 장치당 메모리가 줄어, 코드 구조를 크게 바꾸지 않고 큰 모델을 학습할 수 있다.

- **대가는 통신**: 파라미터를 쓸 때마다 [all-gather](collective-communication.md), 그래디언트는 reduce-scatter 가 필요하다.
  계산과 통신을 겹치는 프리페치가 성능의 핵심이다.
- **오프로딩**: 상태를 CPU 메모리나 NVMe 로 내보내 더 큰 모델을 다루는 확장(ZeRO-Offload/Infinity 계열)도 있다.

도구: [DeepSpeed](../tools/deepspeed.md)

## 관련 논문

- [On the Design of Qwen3.8-Next Architecture: Evaluation, Efficiency, and Training Stability](../training/qwen3-8-next.md) — 125B-A6B MoE 인 Qwen3.8-Flash-Next 를 GDN 하이브리드 어텐션·압축 인덱서 희소 어텐션(QSA)·게이트 잔차(GR)·n-gram 임베딩과 Muon 옵티마이저로 설계하고, 손실·단계별 비용·하이퍼파라미터·학습 안정성을 함께 평가해 이전 397B-A17B 플래그십 수준의 품질을 약 1/9 학습 FLOPs 로 얻은 아키텍처 보고서.
