---
type: Concept
title: 루프 Transformer (Looped Transformer)
description: 같은 Transformer 층 묶음을 여러 번 반복 적용해 파라미터 수를 늘리지 않고 계산 깊이와 표현력을 높이는 모델 구조.
tags: [ai-infra, concept]
generated_by: Claude Code (scheduled inbox ingest)
timestamp: "2026-12-11"
---

# 루프 Transformer (Looped Transformer)

[← 개념 목록](index.md)

## 정의

루프 Transformer(looped 또는 depth-recurrent Transformer)는 서로 다른 가중치를 가진 층을 깊게 쌓는 대신, 하나의 층 묶음(공유 스택)을 입력에 여러 번 반복 적용하는 구조다. 한 번의 반복을 루프라고 하며, 앞 루프의 계산 결과를 다음 루프로 넘기는 방식을 루프 간 피드백이라 부른다. 가장 단순한 형태는 앞 루프의 최종 은닉 상태를 다음 루프의 입력으로 그대로 넘기는 잔차 피드백이다. Universal Transformer 와 ALBERT 의 층 간 가중치 공유에서 출발했으며, 최근에는 언어 모델의 사전학습, 토큰별로 루프 수를 바꾸는 적응형 깊이, 잠재 공간에서의 반복 추론 등으로 확장되고 있다.

## 왜 중요한가

루프 구조는 파라미터와 가중치 메모리를 고정한 채 계산 깊이를 늘릴 수 있어, 메모리나 가중치 대역폭이 제한된 환경에서 모델 품질을 높이는 수단이 된다. 그러나 비용이 사라지는 것은 아니다. 루프 수만큼 학습·추론 FLOPs 가 늘고, 잔차 피드백에서는 각 토큰이 자기 자신의 이전 루프 출력에 의존하므로 디코드 스텝마다 루프를 순차로 모두 실행해야 한다. 루프마다 별도의 KV 캐시를 두면 영속 KV 저장량도 루프 수에 비례해 커진다. 따라서 루프 모델을 실제로 서빙하려면 루프 간에 무엇을 넘길지, 루프를 병렬화하거나 생략할 수 있는지, KV 캐시를 어떻게 공유할지 같은 추론 시스템 측면의 설계가 품질만큼 중요하다.

## 관련 논문

- [Mixture-of-Loops Transformer](../inference/molt.md)
