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
