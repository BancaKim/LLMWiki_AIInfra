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
