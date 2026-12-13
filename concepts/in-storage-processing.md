---
type: Concept
title: 스토리지 내 연산 (In-Storage Processing)
description: 데이터를 호스트로 옮기지 않고 SSD 안의 연산 장치로 처리해, 호스트 인터페이스를 지나는 데이터 양을 줄이는 near-data processing 구조.
tags: [ai-infra, concept]
generated_by: Claude Code (scheduled inbox ingest)
timestamp: "2026-12-13"
---

# 스토리지 내 연산 (In-Storage Processing)

[← 개념 목록](index.md)

## 정의

스토리지 내 연산(In-Storage Processing, ISP)은 데이터를 호스트 CPU·GPU 로 옮겨 계산하는 대신, 데이터가 저장된 SSD 안에서 연산을 실행하는 구조다. 연산 장치를 SSD 컨트롤러에 두기도 하고, NAND 채널이나 칩 가까이에 두기도 한다. 이런 장치를 연산형 저장 장치(computational storage device, CSSD)라고 부르며, 넓게는 데이터 곁에서 계산한다는 뜻의 near-data processing 에 속한다. 호스트는 블록 읽기·쓰기 대신 "이 데이터에 이 연산을 하라"는 명령을 보내고 결과만 돌려받는다.

## 왜 중요한가

저장 장치 내부의 NAND 채널들이 낼 수 있는 대역폭의 합은 호스트로 나가는 인터페이스(PCIe 등)의 대역폭보다 큰 경우가 많다. 큰 데이터를 통째로 호스트로 올려 계산하면 이 좁은 통로가 병목이 된다. ISP 는 결과가 입력보다 훨씬 작은 연산(필터링, 집계, 유사도 검색, 어텐션 등)을 장치 안에서 끝내 통로를 지나는 데이터 양을 줄인다.

LLM 추론에서는 [KV 캐시](kv-cache.md)가 GPU 메모리에 다 들어가지 않아 저장 장치로 내려가는 경우([KV 캐시 오프로딩](kv-cache-offloading.md))에 ISP 가 의미를 갖는다. 매 토큰마다 KV 캐시 전체를 다시 올려 보내는 대신 어텐션 계산을 저장 장치 쪽에서 하면 전송량이 문맥 길이에 비례하지 않게 된다. 대가도 있다. SSD 의 전력·면적 예산이 작아 넣을 수 있는 연산 장치가 제한되고, 내부 버스와 DRAM 이 새 병목이 될 수 있으며, 전용 명령과 소프트웨어 스택이 필요해 범용 저장 장치와 호환되지 않는다. 그래서 어떤 연산을 호스트에 남기고 어떤 연산을 장치로 내릴지 나누는 것이 설계의 중심이 된다.

## 관련 논문

- [MemLLM: End-to-end In-Storage Acceleration of On-device Retrieval-Augmented Generation using Precomputed KV Caches](../hardware/memllm.md)
