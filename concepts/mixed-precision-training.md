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

## 관련 논문

- [Gated DeltaNet-2: Decoupling Erase and Write in Linear Attention](../kernels/gated-deltanet-2.md) — 선형 어텐션의 델타 규칙에서 하나의 스칼라 게이트가 지우기와 쓰기를 함께 결정하던 제약을, 키 쪽 채널별 지우기 게이트와 값 쪽 채널별 쓰기 게이트로 분리하고 청크 단위 WY 알고리즘·게이트 인지 역전파 Triton 커널로 효율적 학습을 유지해 장문 검색 성능을 높인 순환 어텐션 레이어.
- [On the Design of Qwen3.8-Next Architecture: Evaluation, Efficiency, and Training Stability](../training/qwen3-8-next.md) — 125B-A6B MoE 인 Qwen3.8-Flash-Next 를 GDN 하이브리드 어텐션·압축 인덱서 희소 어텐션(QSA)·게이트 잔차(GR)·n-gram 임베딩과 Muon 옵티마이저로 설계하고, 손실·단계별 비용·하이퍼파라미터·학습 안정성을 함께 평가해 이전 397B-A17B 플래그십 수준의 품질을 약 1/9 학습 FLOPs 로 얻은 아키텍처 보고서.
- [Generating Long Sequences with Sparse Transformers](../training/sparse-transformer.md) — self-attention 의 시퀀스 길이 제곱 비용 때문에 긴 시퀀스를 자기회귀로 모델링하기 어려운 문제를, 어텐션을 strided·fixed 희소 패턴으로 인수분해해 O(n√n) 으로 줄이고 재계산·융합 블록 희소 커널·깊은 네트워크용 초기화를 더해 이미지·텍스트·오디오에서 길이 수만 스텝을 수백 층으로 학습한 논문.
- [mHC: Manifold-Constrained Hyper-Connections](../training/mhc.md) — Hyper-Connections 의 넓힌 잔차 스트림이 대규모 학습에서 항등 사상을 잃어 신호가 폭발하는 문제를, 잔차 혼합 행렬을 Sinkhorn-Knopp 로 이중 확률 다양체에 사영해 해결하고 커널 융합·선택적 재계산·DualPipe 통신 중첩으로 n=4 에서 추가 학습 시간을 6.7% 로 억제한 논문이다.
