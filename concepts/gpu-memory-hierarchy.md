---
type: Concept
title: "GPU 메모리 계층 (GPU Memory Hierarchy)"
description: "레지스터·온칩 SRAM·HBM 으로 이어지는 GPU 메모리 계층과, 데이터 이동이 성능을 좌우하는 이유."
tags: [ai-infra, gpu, memory, hbm]
timestamp: 2026-12-11
---

# GPU 메모리 계층 (GPU Memory Hierarchy)

[← 개념 목록](index.md)

## 정의

GPU 메모리는 빠르고 작은 곳에서 느리고 큰 곳 순으로 **레지스터 → 공유 메모리/L1(온칩 SRAM) → L2 캐시 → HBM(디바이스 메모리)** 계층을 이룬다.
그 바깥에는 호스트(CPU) 메모리와 다른 GPU 메모리가 있고, PCIe·NVLink 같은 인터커넥트로 연결된다.
아래로 갈수록 용량은 커지고 대역폭은 작아진다.

## 왜 중요한가

현대 가속기는 연산 처리량이 메모리 대역폭보다 훨씬 빠르게 늘어 왔다. 그래서 많은 연산(정규화, 활성화 함수,
어텐션의 소프트맥스, 디코딩 단계의 행렬-벡터 곱)은 **계산보다 HBM 읽기·쓰기에 시간이 더 든다**.
AI 인프라 논문의 상당수는 결국 "데이터를 덜 옮기는" 방법이다.

- **타일링·IO-aware 커널** — 데이터를 SRAM 크기 블록으로 잘라 HBM 왕복을 줄인다 (예: FlashAttention 계열).
- **[커널 융합](kernel-fusion.md)** — 중간 결과를 HBM 에 쓰지 않고 다음 연산으로 바로 넘긴다.
- **메모리 용량 관리** — 학습의 옵티마이저 상태·활성화, 서빙의 [KV 캐시](kv-cache.md) 가 HBM 용량을 두고 경쟁한다.
- **오프로딩** — HBM 이 부족하면 CPU 메모리·NVMe 로 내보내되, 느린 링크를 계산과 겹쳐 숨긴다.

## 함께 볼 개념

[루프라인 모델](roofline-model.md) — 어떤 연산이 메모리 병목인지 판단하는 틀.

## 관련 논문

- [Transformers are RNNs: Fast Autoregressive Transformers with Linear Attention](../inference/linear-transformer.md) — 소프트맥스 어텐션의 O(N²) 비용과 느린 자기회귀 추론을, 커널 특징 맵 내적과 행렬곱 결합법칙으로 어텐션을 선형화하고 인과 어텐션을 고정 크기 상태의 RNN 으로 재구성해 해결한 논문이다.
- [Gated DeltaNet-2: Decoupling Erase and Write in Linear Attention](../kernels/gated-deltanet-2.md) — 선형 어텐션의 델타 규칙에서 하나의 스칼라 게이트가 지우기와 쓰기를 함께 결정하던 제약을, 키 쪽 채널별 지우기 게이트와 값 쪽 채널별 쓰기 게이트로 분리하고 청크 단위 WY 알고리즘·게이트 인지 역전파 Triton 커널로 효율적 학습을 유지해 장문 검색 성능을 높인 순환 어텐션 레이어.
- [MiniMax Sparse Attention](../inference/minimax-sparse-attention.md) — GQA 그룹마다 경량 인덱서가 top-k KV 블록을 골라 그 블록에만 softmax 어텐션을 계산하고, exp-free top-k 와 KV-outer 희소 어텐션 커널을 함께 설계해 1M 문맥에서 어텐션 FLOPs 를 28.4× 줄이고 H800 에서 prefill 14.2×·decode 7.6× 속도를 낸 블록 희소 어텐션.
- [MFlashKV: LLM Model and Storage Infrastructure Co-Design for High-Performance Sparse Attention Serving](../inference/mflashkv.md) — 희소 어텐션 모델의 KV 기록을 분리형 SSD 풀에 두고도 HBM 수준 속도로 서빙하기 위해, 학습된 2-layer lookahead 선택·Softmax Pool FP4 인덱스·4 KiB 페이지 정렬 KV·전역 LRU 캐시·GPU 주도 RDMA–NVMe 엔진을 공동 설계한 시스템.
- [mHC: Manifold-Constrained Hyper-Connections](../training/mhc.md) — Hyper-Connections 의 넓힌 잔차 스트림이 대규모 학습에서 항등 사상을 잃어 신호가 폭발하는 문제를, 잔차 혼합 행렬을 Sinkhorn-Knopp 로 이중 확률 다양체에 사영해 해결하고 커널 융합·선택적 재계산·DualPipe 통신 중첩으로 n=4 에서 추가 학습 시간을 6.7% 로 억제한 논문이다.
