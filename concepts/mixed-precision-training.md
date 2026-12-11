---
type: Concept
title: "혼합 정밀도 학습 (Mixed-Precision Training)"
description: "FP16·BF16·FP8 같은 낮은 정밀도로 계산하면서 정확도에 민감한 부분은 높은 정밀도로 유지해 속도와 메모리를 얻는 학습 기법."
tags: [ai-infra, precision, fp8, bf16]
timestamp: 2026-12-11
---

# 혼합 정밀도 학습 (Mixed-Precision Training)

[← 개념 목록](index.md)

## 정의

행렬 곱 같은 대부분의 연산을 낮은 정밀도(FP16·BF16, 최근에는 FP8)로 수행하고, 가중치의 **FP32 마스터 사본**과
누산(accumulation)·일부 민감한 연산은 높은 정밀도로 유지한다(Micikevicius et al., [arXiv:1710.03740](https://arxiv.org/abs/1710.03740), ICLR 2018).

## 왜 중요한가

텐서 코어의 저정밀 처리량이 훨씬 높고, 활성화·통신량이 줄어 학습이 빨라지고 메모리가 준다.

- **FP16** — 지수 범위가 좁아 작은 그래디언트가 0 이 되는 언더플로가 생기므로 **손실 스케일링(loss scaling)** 을 쓴다.
- **BF16** — FP32 와 같은 지수 범위를 가져 손실 스케일링 없이도 안정적이어서 대규모 학습의 기본값이 됐다.
- **FP8** — 범위·정밀도가 더 좁아 텐서(또는 블록)별 **스케일 팩터** 관리가 필수이며, 어떤 연산을 FP8 로 둘지가 연구 주제다.

## 함께 볼 개념

[양자화](quantization.md) (추론 쪽의 저정밀) · [ZeRO/FSDP](sharded-data-parallelism.md) (FP32 마스터 가중치가 메모리를 차지하는 이유)
