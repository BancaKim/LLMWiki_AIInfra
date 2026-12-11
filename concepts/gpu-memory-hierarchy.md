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
