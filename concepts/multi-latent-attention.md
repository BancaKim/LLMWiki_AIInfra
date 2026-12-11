---
type: Concept
title: 멀티 잠재 어텐션 (Multi-head Latent Attention)
description: 키·값을 헤드별로 저장하지 않고 저차원 잠재 벡터 하나로 압축해 캐시하고, 계산 시 헤드별 키·값으로 복원하거나 흡수해 KV 캐시 크기를 크게 줄이는 어텐션 구조.
tags: [ai-infra, concept]
generated_by: Claude Code (scheduled inbox ingest)
timestamp: "2026-12-11"
---

# 멀티 잠재 어텐션 (Multi-head Latent Attention)

[← 개념 목록](index.md)

## 정의

멀티 잠재 어텐션(MLA)은 각 토큰의 키·값을 헤드마다 따로 저장하는 대신, 저차원 잠재 벡터로 압축(down-projection)해 그것만 KV 캐시에 저장하는 어텐션이다. 어텐션을 계산할 때는 up-projection 으로 헤드별 키·값을 복원하거나, 그 행렬을 쿼리·출력 projection 에 미리 흡수해 잠재 공간에서 직접 계산한다. 위치 인코딩(RoPE)은 압축과 따로 처리하기 위해 작은 분리된 차원을 덧붙이는 경우가 많다. 학습과 프리필에서는 복원된 키·값으로 일반 멀티헤드 어텐션처럼 계산하고, 디코딩에서는 흡수 형태로 모든 헤드가 하나의 잠재 KV 를 공유하는 멀티쿼리 어텐션처럼 계산할 수 있다.

## 왜 중요한가

긴 문맥 서빙에서 KV 캐시는 메모리 용량과 대역폭을 가장 많이 잡아먹는 자원이다. MLA 는 토큰당 캐시 크기를 GQA 같은 방식보다 더 작게 만들면서 표현력은 멀티헤드에 가깝게 유지하려는 설계라, 동시 요청 수와 최대 문맥 길이를 늘리는 데 직접 기여한다. 반면 디코딩 때 잠재 차원 전체에 대한 내적을 해야 해 헤드당 연산이 늘어나므로, 헤드 수·헤드 차원은 가속기의 연산 대 대역폭 비율에 맞춰 골라야 한다. 또 잠재 표현 위에서 동작하는 희소 어텐션 인덱서, 추측 디코딩, 프리픽스 캐시 같은 서빙 기법과의 결합 방식이 성능을 좌우한다.

## 관련 논문

- [GLM-5: from Vibe Coding to Agentic Engineering](../training/glm-5.md)
- [DeepSeek-V3.2: Pushing the Frontier of Open Large Language Models](../training/deepseek-v3-2.md) — 장문맥 효율과 오픈 모델의 추론·에이전트 성능 격차를 줄이기 위해, 경량 인덱서가 top-k 토큰을 고르는 DeepSeek Sparse Attention(DSA)을 계속 학습으로 도입하고, Keep Routing 등 MoE RL 안정화 장치로 사전학습 비용의 10% 를 넘는 RL 을 돌리며 대규모 합성 에이전트 과제로 후학습한 모델 보고서다.
