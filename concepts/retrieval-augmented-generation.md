---
type: Concept
title: 검색 증강 생성 (Retrieval-Augmented Generation)
description: 외부 지식 베이스에서 검색한 문서 조각을 질문에 붙여 생성하는 방식으로, 긴 문맥과 짧은 답 때문에 프리필이 지연을 지배하는 서빙 워크로드.
tags: [ai-infra, concept]
generated_by: Claude Code (scheduled inbox ingest)
timestamp: "2026-12-13"
---

# 검색 증강 생성 (Retrieval-Augmented Generation)

[← 개념 목록](index.md)

## 정의

검색 증강 생성(Retrieval-Augmented Generation, RAG)은 질문이 들어오면 먼저 외부 지식 베이스에서 관련 문서 조각을 검색하고, 그 조각들을 질문과 이어 붙여 언어 모델에 넣어 답을 생성하는 방식이다. 보통 문서를 미리 벡터로 색인해 두고 유사도 검색으로 상위 k 개 조각을 고른다. 모델을 다시 학습하지 않고도 최신 정보나 개인·조직의 문서를 답에 반영할 수 있다.

## 왜 중요한가

시스템 관점에서 RAG 는 일반 대화와 부하의 모양이 다르다. 검색된 문맥은 길고 생성되는 답은 짧아서, 토큰을 하나씩 만드는 디코드보다 긴 입력을 한 번에 처리하는 [프리필](prefill-and-decode.md)이 지연의 대부분을 차지한다. 그래서 RAG 서빙의 최적화는 프리필을 줄이는 쪽에 모인다.

대표적인 방법은 지식 베이스가 자주 바뀌지 않는다는 점을 이용해 문서의 [KV 캐시](kv-cache.md)를 미리 계산해 저장해 두고 재사용하는 것이다. 이때 두 가지 문제가 따라온다. 문서별로 따로 계산한 KV 캐시에는 문서 사이의 어텐션이 빠져 있어, 일부 토큰을 다시 계산해 품질을 되돌리는 절차가 필요하다. 그리고 저장해 둔 KV 캐시는 원문보다 훨씬 커서, 저장 용량과 저장 장치에서 연산 장치로 옮기는 대역폭이 새 병목이 된다([KV 캐시 오프로딩](kv-cache-offloading.md), [KV 캐시 압축](kv-cache-compression.md)). 메모리와 인터커넥트가 좁은 엣지 기기에서는 이 전송 비용이 아낀 연산보다 커질 수 있다. 검색 단계 자체의 비용(벡터 검색, 재순위화, 다단계 검색)도 전체 지연의 일부이므로 함께 봐야 한다.

## 관련 논문

- [MemLLM: End-to-end In-Storage Acceleration of On-device Retrieval-Augmented Generation using Precomputed KV Caches](../hardware/memllm.md)
