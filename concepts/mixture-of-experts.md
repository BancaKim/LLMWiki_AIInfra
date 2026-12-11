---
type: Concept
title: 전문가 혼합 (Mixture-of-Experts)
description: 여러 FFN 전문가 중 라우터가 토큰마다 일부만 골라 실행해, 총 파라미터는 크게 하면서 토큰당 연산은 작게 유지하는 희소 모델 구조.
tags: [ai-infra, concept]
generated_by: Claude Code (scheduled inbox ingest)
timestamp: "2026-12-11"
---

# 전문가 혼합 (Mixture-of-Experts)

[← 개념 목록](index.md)

## 정의

전문가 혼합(MoE)은 트랜스포머의 FFN 레이어를 여러 개의 전문가(expert) FFN 으로 바꾸고, 학습되는 라우터(gating network)가 각 토큰에 대해 점수가 높은 소수(top-k)의 전문가만 실행하도록 하는 구조다. 선택된 전문가 출력은 라우터 가중치로 합쳐진다. 모든 토큰이 항상 통과하는 공유 전문가(shared expert)를 함께 두는 변형도 흔하다. 전문가 간 부하가 한쪽으로 쏠리지 않도록 보조 손실이나 전문가별 라우팅 bias 조정 같은 부하 균형 장치를 쓴다.

## 왜 중요한가

MoE 는 총 파라미터 수(모델 용량)와 토큰당 활성 파라미터 수(연산량)를 분리해, 같은 FLOPs 예산으로 더 큰 모델을 학습·서빙할 수 있게 한다. 대신 시스템 측면의 부담이 커진다. 전체 가중치를 담을 메모리가 필요하고, 전문가를 여러 장치에 나누는 전문가 병렬에서는 토큰을 보내고 모으는 all-to-all 통신(dispatch/combine)이 병목이 되기 쉽다. 라우팅 불균형은 일부 장치에 작업이 몰리는 지연 꼬리를 만들어 핫 전문가 복제나 재배치가 필요해진다. 추론 디코딩에서는 전문가당 들어오는 토큰 수가 적어 가중치 읽기가 지배하는 메모리 바운드 상태가 되므로, 여러 요청의 토큰을 모아 전문가 배치를 키우거나 어텐션과 FFN 을 분리해 서로 다른 배치 크기로 운용하는 설계가 등장한다. 전문가 가중치는 저비트 양자화의 주요 대상이기도 하다.

## 관련 논문

- [MiniMax-M4: Scaling Model Intelligence Under Compute Constraints](../systems/minimax-m4.md)
- [Outrageously Large Neural Networks: The Sparsely-Gated Mixture-of-Experts Layer](../training/sparsely-gated-moe.md) — 모델 용량을 늘리면 연산이 비례해 늘어나는 문제를, 게이팅 네트워크가 예제마다 수천 개 FFN 전문가 중 소수만 고르는 Sparsely-Gated MoE 층과 noisy top-k 게이팅·부하 균형 손실·데이터/전문가 병렬 혼합 학습으로 해결해 최대 1370억 파라미터 MoE 로 언어 모델링·번역 성능을 낮은 연산으로 끌어올린 논문.
- [GLM-5: from Vibe Coding to Agentic Engineering](../training/glm-5.md) — 장기 에이전트 작업용 744B MoE 모델의 학습·추론 비용과 에이전트 RL 의 GPU 유휴 문제를, dense MLA 모델의 DSA 희소 어텐션 연속 학습과 학습·추론을 분리한 비동기 에이전트 RL 인프라(slime·TITO·DP-aware 라우팅)로 해결한 기술 보고서.
- [DeepSeek-V3.2: Pushing the Frontier of Open Large Language Models](../training/deepseek-v3-2.md) — 장문맥 효율과 오픈 모델의 추론·에이전트 성능 격차를 줄이기 위해, 경량 인덱서가 top-k 토큰을 고르는 DeepSeek Sparse Attention(DSA)을 계속 학습으로 도입하고, Keep Routing 등 MoE RL 안정화 장치로 사전학습 비용의 10% 를 넘는 RL 을 돌리며 대규모 합성 에이전트 과제로 후학습한 모델 보고서다.
- [mHC: Manifold-Constrained Hyper-Connections](../training/mhc.md) — Hyper-Connections 의 넓힌 잔차 스트림이 대규모 학습에서 항등 사상을 잃어 신호가 폭발하는 문제를, 잔차 혼합 행렬을 Sinkhorn-Knopp 로 이중 확률 다양체에 사영해 해결하고 커널 융합·선택적 재계산·DualPipe 통신 중첩으로 n=4 에서 추가 학습 시간을 6.7% 로 억제한 논문이다.
