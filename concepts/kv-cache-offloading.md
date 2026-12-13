---
type: Concept
title: KV 캐시 오프로딩 (KV Cache Offloading)
description: GPU HBM 에 다 담기지 않는 KV 캐시를 호스트 DRAM·SSD 같은 하위 저장 계층에 두고 필요할 때 다시 가져와 서빙 용량을 늘리는 기법.
tags: [ai-infra, concept]
generated_by: Claude Code (scheduled inbox ingest)
timestamp: "2026-12-11"
---

# KV 캐시 오프로딩 (KV Cache Offloading)

[← 개념 목록](index.md)

## 정의

KV 캐시 오프로딩은 LLM 서빙 중 생성된 키·값 캐시의 일부 또는 전부를 GPU HBM 밖의 저장 계층, 즉 호스트 DRAM, 로컬 NVMe SSD, 여러 노드가 공유하는 분리형(disaggregated) 저장 풀로 옮겨 두는 방식이다. 대상은 크게 두 가지다. 하나는 다중 턴 대화나 에이전트 세션에서 다음 턴까지 재사용할 프리픽스 KV 로, 세션이 쉬는 동안 하위 계층에 보관했다가 다시 불러온다. 다른 하나는 현재 디코딩 중인 요청의 KV 로, 층별·스텝별로 필요한 부분만 HBM 으로 가져오며 계산과 전송을 겹친다. 후자는 희소 어텐션처럼 매 스텝 일부 KV 만 읽는 모델에서 특히 유용하다.

## 왜 중요한가

긴 컨텍스트와 다중 턴 에이전트에서는 동시에 유지해야 할 KV 총량이 GPU HBM 용량을 크게 넘어서며, HBM 에 담을 수 있는 세션 수가 곧 처리량 상한이 된다. 오프로딩은 바이트당 비용이 훨씬 낮은 계층으로 용량을 넓혀 재계산 없이 더 많은 세션을 서빙하게 해 준다. 대신 하위 계층은 지연이 길고 대역폭이 낮으며, 작은 무작위 읽기는 페이지 단위 낭비와 CPU 처리 오버헤드를 낳는다. 그래서 무엇을 언제 가져올지 미리 아는 것, 전송을 연산 뒤에 숨기는 파이프라이닝, 저장 단위와 KV 레이아웃의 정렬, CPU 개입을 줄인 GPU 주도 I/O 등이 오프로딩 성능을 좌우한다.

## 관련 논문

- [MFlashKV: LLM Model and Storage Infrastructure Co-Design for High-Performance Sparse Attention Serving](../inference/mflashkv.md)
- [Efficient Memory Management for Large Language Model Serving with PagedAttention](../inference/pagedattention.md) — LLM 서빙에서 연속 할당·최대 길이 예약 때문에 KV 캐시 메모리가 단편화·중복으로 낭비되는 문제를, 운영체제의 가상 메모리·페이징처럼 KV 캐시를 비연속 고정 크기 블록으로 관리하는 PagedAttention 과 블록 공유·copy-on-write 를 갖춘 서빙 엔진 vLLM 으로 해결해 같은 지연에서 처리량을 2–4× 높인 논문.
- [MemLLM: End-to-end In-Storage Acceleration of On-device Retrieval-Augmented Generation using Precomputed KV Caches](../hardware/memllm.md) — 온디바이스 RAG 에서 사전 계산 KV 캐시를 좁은 PCIe 로 옮기느라 생기는 I/O 병목을, 선택적 재계산과 쿼리 어텐션을 한 번의 NAND 읽기로 합친 융합 커널과 NAND 채널별 Elastic-SIMD 가속기로 어텐션 전체를 SSD 안에서 실행해 없앤 스토리지 내 연산 구조.
