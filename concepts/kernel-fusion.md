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

## 관련 논문

- [Gated DeltaNet-2: Decoupling Erase and Write in Linear Attention](../kernels/gated-deltanet-2.md) — 선형 어텐션의 델타 규칙에서 하나의 스칼라 게이트가 지우기와 쓰기를 함께 결정하던 제약을, 키 쪽 채널별 지우기 게이트와 값 쪽 채널별 쓰기 게이트로 분리하고 청크 단위 WY 알고리즘·게이트 인지 역전파 Triton 커널로 효율적 학습을 유지해 장문 검색 성능을 높인 순환 어텐션 레이어.
- [MiniMax Sparse Attention](../inference/minimax-sparse-attention.md) — GQA 그룹마다 경량 인덱서가 top-k KV 블록을 골라 그 블록에만 softmax 어텐션을 계산하고, exp-free top-k 와 KV-outer 희소 어텐션 커널을 함께 설계해 1M 문맥에서 어텐션 FLOPs 를 28.4× 줄이고 H800 에서 prefill 14.2×·decode 7.6× 속도를 낸 블록 희소 어텐션.
- [MiniMax-M4: Scaling Model Intelligence Under Compute Constraints](../systems/minimax-m4.md) — HBM·연산이 제한된 이종 가속기에서 2.74T MoE 모델을 학습·서빙하기 위해, 하드웨어에 맞춘 희소 어텐션 MSA2·SSD 기반 KV 저장(MFlashKV)·전력 인지 추론 최적화·RL 인프라(Forge)를 모델과 함께 공동 설계한 기술 보고서.
- [DeepSeek-V4.1-Flash: Pushing the Limits of KV Cache Compression](../inference/deepseek-v4-1-flash.md) — 장기 에이전트 워크로드의 KV 캐시 저장·프리필 비용을 줄이기 위해 Causal Encoder-Decoder, 층 간 KV·인덱스를 재사용하는 CSA2, FP4 KV 캐시, SWA Bounded Replay 를 결합해 전역 KV 를 토큰당 890 바이트(V4-Flash 의 약 1/4), persistent KV 를 약 1/8 로 줄인 1M 컨텍스트 멀티모달 MoE 모델.
- [Mixture-of-Loops Transformer](../inference/molt.md) — 루프 Transformer 의 루프 간 피드백을 잔차 상태 대신 KV 메모리로 바꾸고(Mixture-of-Loops Attention), loop forcing 학습과 단일 통과 MoL 디코딩·U-MoLT 인코더–디코더 분리로 비루프 모델 수준의 디코딩 지연과 KV 저장량을 유지하면서 품질을 높인 모델 구조.
- [Generating Long Sequences with Sparse Transformers](../training/sparse-transformer.md) — self-attention 의 시퀀스 길이 제곱 비용 때문에 긴 시퀀스를 자기회귀로 모델링하기 어려운 문제를, 어텐션을 strided·fixed 희소 패턴으로 인수분해해 O(n√n) 으로 줄이고 재계산·융합 블록 희소 커널·깊은 네트워크용 초기화를 더해 이미지·텍스트·오디오에서 길이 수만 스텝을 수백 층으로 학습한 논문.
- [mHC: Manifold-Constrained Hyper-Connections](../training/mhc.md) — Hyper-Connections 의 넓힌 잔차 스트림이 대규모 학습에서 항등 사상을 잃어 신호가 폭발하는 문제를, 잔차 혼합 행렬을 Sinkhorn-Knopp 로 이중 확률 다양체에 사영해 해결하고 커널 융합·선택적 재계산·DualPipe 통신 중첩으로 n=4 에서 추가 학습 시간을 6.7% 로 억제한 논문이다.
