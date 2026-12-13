---
type: Concept
title: 사전학습 데이터 큐레이션 (Pretraining Data Curation)
description: Common Crawl 같은 원시 웹 데이터에서 텍스트를 추출하고 언어 판별·중복 제거·품질 필터링·혼합 비율 조정을 거쳐 LLM 사전학습 말뭉치를 만드는 과정.
tags: [ai-infra, concept]
generated_by: Claude Code (scheduled inbox ingest)
timestamp: "2026-12-13"
---

# 사전학습 데이터 큐레이션 (Pretraining Data Curation)

[← 개념 목록](index.md)

## 정의

사전학습 데이터 큐레이션은 원시 웹 크롤(HTML)에서 학습에 쓸 텍스트를 만드는 전 과정을 말한다. 보통 (1) HTML 에서 본문 텍스트를 뽑는 추출, (2) 언어 판별·URL 차단·길이와 반복률 같은 휴리스틱 필터, (3) 정확·근사(MinHash-LSH 등) 중복 제거, (4) 교육적 가치나 품질을 점수화하는 분류기 기반 필터, (5) 평가 세트와 겹치는 문서를 지우는 오염 제거, (6) 주제·품질 구간별 비율을 정하는 데이터 혼합으로 이루어진다. DCLM·FineWeb·Nemotron-CC 같은 공개 말뭉치는 이런 파이프라인의 결과물이다.

## 왜 중요한가

같은 연산량에서도 어떤 데이터로 학습하느냐가 모델 품질을 크게 바꾼다. 그런데 웹 규모(수조~수천조 토큰)에서는 각 단계가 아주 싸야 하므로, 정확도가 낮은 규칙과 경량 분류기를 쓸 수밖에 없고 단계마다 오류가 누적된다. 수식·코드·표가 추출 과정에서 깨지거나 유용한 문서가 휴리스틱에 걸려 버려지는 일이 흔하다. 또 필터를 강하게 걸수록 남는 고유 토큰이 줄어 큰 모델은 같은 데이터를 여러 번 반복(epoch)해야 하므로, 품질과 양 사이의 균형이 데이터 한계에 가까운 대규모 학습에서 핵심 설계 문제가 된다. 최근에는 LLM 의 판단을 소형 분류기로 증류하거나 LLM 으로 문서를 재작성·추출하는 방식이 이 비용-품질 균형을 바꾸려 시도하고 있다.

## 관련 논문

- [Generative Curation Yields Bigger and Better Data for Pretraining LLMs](../training/generative-curation.md)
