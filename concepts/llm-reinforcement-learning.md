---
type: Concept
title: LLM 강화학습 (Reinforcement Learning for LLMs)
description: 생성 응답에 보상을 매겨 언어 모델 정책을 갱신하는 후학습 방식과, 롤아웃 생성이 지배하는 그 시스템적 특성.
tags: [ai-infra, concept]
generated_by: Claude Code (scheduled inbox ingest)
timestamp: "2026-12-11"
---

# LLM 강화학습 (Reinforcement Learning for LLMs)

[← 개념 목록](index.md)

## 정의

LLM 강화학습은 사전학습된 언어 모델을 정책으로 보고, 모델이 생성한 응답에 보상을 매겨 그 보상의 기대값이 커지도록 파라미터를 갱신하는 후학습 방식이다. 보상은 사람 선호를 학습한 보상 모델(RLHF), 정답 비교·단위 테스트·형식 검사 같은 규칙 기반 검증기(검증 가능한 보상), 또는 다른 LLM 의 판정에서 나온다. 알고리즘으로는 가치 모델을 함께 학습하는 PPO, 같은 질문에 대한 여러 샘플의 보상을 그룹 안에서 정규화해 가치 모델을 없앤 GRPO 류, 선호 쌍에서 바로 정책을 최적화하는 DPO 류 등이 쓰이며, 대개 참조 모델에 대한 KL 페널티로 정책이 지나치게 벗어나지 않게 한다.

## 왜 중요한가

수학·코딩처럼 정답을 자동으로 검증할 수 있는 과제에서는 사람이 쓴 추론 시연 없이도 강화학습만으로 긴 연쇄 사고와 자기 검증 같은 추론 행동을 끌어낼 수 있어, 추론 모델 학습의 핵심 단계가 되었다. 시스템 관점에서는 매 스텝 대량의 응답을 생성하는 롤아웃이 비용의 대부분을 차지하므로, 학습 프레임워크 안에 고성능 추론 엔진을 넣고 생성·보상 계산·참조/보상 모델 순전파·파라미터 갱신을 하나의 파이프라인으로 조율해야 한다. 응답 길이 편차로 인한 꼬리 지연, 생성용과 학습용 모델 간 가중치 동기화, GPU 메모리 공유와 오프로딩, 보상 해킹을 막는 신뢰할 만한 검증기 설계가 주요 과제다.

## 관련 논문

- [DeepSeek-R1: Incentivizing Reasoning Capability in LLMs via Reinforcement Learning](../training/deepseek-r1.md)
- [GLM-5: from Vibe Coding to Agentic Engineering](../training/glm-5.md) — 장기 에이전트 작업용 744B MoE 모델의 학습·추론 비용과 에이전트 RL 의 GPU 유휴 문제를, dense MLA 모델의 DSA 희소 어텐션 연속 학습과 학습·추론을 분리한 비동기 에이전트 RL 인프라(slime·TITO·DP-aware 라우팅)로 해결한 기술 보고서.
- [DeepSeek-V3.2: Pushing the Frontier of Open Large Language Models](../training/deepseek-v3-2.md) — 장문맥 효율과 오픈 모델의 추론·에이전트 성능 격차를 줄이기 위해, 경량 인덱서가 top-k 토큰을 고르는 DeepSeek Sparse Attention(DSA)을 계속 학습으로 도입하고, Keep Routing 등 MoE RL 안정화 장치로 사전학습 비용의 10% 를 넘는 RL 을 돌리며 대규모 합성 에이전트 과제로 후학습한 모델 보고서다.
