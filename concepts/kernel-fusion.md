---
type: Concept
title: "커널 융합 (Kernel Fusion)"
description: "여러 연산을 하나의 GPU 커널로 합쳐 중간 결과의 메모리 왕복과 커널 실행 오버헤드를 없애는 최적화."
tags: [ai-infra, kernels, compiler, optimization]
timestamp: 2026-12-11
---

# 커널 융합 (Kernel Fusion)

[← 개념 목록](index.md)

## 정의

연산마다 별도 커널을 실행하면 각 커널이 입력을 HBM 에서 읽고 결과를 다시 HBM 에 쓴다. 융합은 연속된 연산을
한 커널 안에서 처리해 중간 결과를 레지스터·공유 메모리에 둔다([GPU 메모리 계층](gpu-memory-hierarchy.md)).

## 왜 중요한가

정규화·활성화·잔차 더하기·소프트맥스처럼 산술 집약도가 낮은 연산은 메모리 병목이라([루프라인 모델](roofline-model.md))
융합만으로 크게 빨라진다. 어텐션 전체를 타일 단위로 한 커널에서 계산하는 FlashAttention
([arXiv:2205.14135](https://arxiv.org/abs/2205.14135), NeurIPS 2022)이 대표 사례다.

- **손으로 작성** — CUDA·CUTLASS, 또는 블록 단위 프로그래밍 언어 [Triton](../tools/triton.md).
- **컴파일러 자동화** — 그래프 수준에서 융합 기회를 찾아 커널을 생성하는 ML 컴파일러(XLA, TorchInductor, TVM 등).
- **통신과의 융합** — 집합 통신을 계산 커널과 합쳐 겹치는 방향도 연구된다.
