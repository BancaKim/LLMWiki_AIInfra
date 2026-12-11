---
type: Concept
title: "집합 통신 (Collective Communication)"
description: "all-reduce·all-gather·reduce-scatter·all-to-all 처럼 여러 장치가 함께 참여하는 통신 연산과 그 알고리즘."
tags: [ai-infra, communication, all-reduce, nccl, networking]
timestamp: 2026-12-11
---

# 집합 통신 (Collective Communication)

[← 개념 목록](index.md)

## 정의

| 연산 | 결과 | 주로 쓰는 곳 |
|------|------|--------------|
| **all-reduce** | 모든 장치의 값을 합(평균)해 모두가 같은 결과를 가짐 | [데이터 병렬](data-parallelism.md) 그래디언트 동기화, [텐서 병렬](tensor-parallelism.md) |
| **all-gather** | 각자의 조각을 모아 모두가 전체를 가짐 | [ZeRO-3/FSDP](sharded-data-parallelism.md) 파라미터 수집 |
| **reduce-scatter** | 합한 결과를 조각내 각자 한 조각씩 가짐 | ZeRO 그래디언트 |
| **all-to-all** | 각자가 장치마다 다른 데이터를 보냄 | [MoE 전문가 병렬](expert-parallelism.md) |
| **broadcast** | 한 장치의 값을 모두에게 | 초기화·설정 배포 |

all-reduce 는 reduce-scatter + all-gather 로 구현할 수 있다.

## 왜 중요한가

대규모 학습의 확장성은 대부분 통신이 계산 뒤에 숨겨지는지에 달려 있다.

- **알고리즘** — 링(ring) 알고리즘은 대역폭 효율이 좋고, 트리 계열은 장치 수가 많을 때 지연이 작다. 토폴로지(NVLink·NVSwitch·InfiniBand·RoCE)에 맞춘 계층적 알고리즘이 쓰인다.
- **겹치기** — 통신을 계산과 동시에 수행하도록 연산을 쪼개고 순서를 바꾼다.
- **네트워크** — 혼잡 제어, 장애 링크, 대규모 클러스터의 토폴로지 설계가 시스템 논문의 주요 주제다.

도구: [NCCL](../tools/nccl.md)

## 관련 논문

- [Outrageously Large Neural Networks: The Sparsely-Gated Mixture-of-Experts Layer](../training/sparsely-gated-moe.md) — 모델 용량을 늘리면 연산이 비례해 늘어나는 문제를, 게이팅 네트워크가 예제마다 수천 개 FFN 전문가 중 소수만 고르는 Sparsely-Gated MoE 층과 noisy top-k 게이팅·부하 균형 손실·데이터/전문가 병렬 혼합 학습으로 해결해 최대 1370억 파라미터 MoE 로 언어 모델링·번역 성능을 낮은 연산으로 끌어올린 논문.
