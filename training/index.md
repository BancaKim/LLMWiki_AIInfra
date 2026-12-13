---
type: Index
title: 분산 학습 (Training)
description: '대규모 모델 학습 시스템: 데이터·텐서·파이프라인·전문가 병렬, 샤딩, 정밀도, 장애 내성.'
timestamp: '2026-12-13'
---

# 분산 학습 (Training)

[← 위키 홈](../index.md)

대규모 모델 학습 시스템: 데이터·텐서·파이프라인·전문가 병렬, 샤딩, 정밀도, 장애 내성.

이 섹션에는 **8개**의 노트가 있습니다.

| ⭐ | 논문 | 연도 | 게재처 | 한 줄 요약 |
|:--:|------|:----:|--------|-----------|
|  | [Generative Curation Yields Bigger and Better Data for Pretraining LLMs](generative-curation.md) | 2026 | arXiv preprint | 규칙 기반 추출기·필터 체인이 웹 데이터를 잘못 버리거나 망가뜨리는 문제를, LLM 이 자연어 명세(spec)대로 원시 HTML 을 걸러 학습 텍스트로 바꾸는 Generative Curation 과 이를 FastText·소형 트랜스포머·ModernBERT·Rust 추출기 캐스케이드로 증류해 웹 규모로 돌리는 방식으로 해결하고, 17.1T 토큰 Atlantic-CC 를 공개한 연구. |
|  | [GLM-5: from Vibe Coding to Agentic Engineering](glm-5.md) | 2026 | arXiv preprint | 장기 에이전트 작업용 744B MoE 모델의 학습·추론 비용과 에이전트 RL 의 GPU 유휴 문제를, dense MLA 모델의 DSA 희소 어텐션 연속 학습과 학습·추론을 분리한 비동기 에이전트 RL 인프라(slime·TITO·DP-aware 라우팅)로 해결한 기술 보고서. |
|  | [On the Design of Qwen3.8-Next Architecture: Evaluation, Efficiency, and Training Stability](qwen3-8-next.md) | 2026 | arXiv preprint | 125B-A6B MoE 인 Qwen3.8-Flash-Next 를 GDN 하이브리드 어텐션·압축 인덱서 희소 어텐션(QSA)·게이트 잔차(GR)·n-gram 임베딩과 Muon 옵티마이저로 설계하고, 손실·단계별 비용·하이퍼파라미터·학습 안정성을 함께 평가해 이전 397B-A17B 플래그십 수준의 품질을 약 1/9 학습 FLOPs 로 얻은 아키텍처 보고서. |
| ⭐ | [DeepSeek-R1: Incentivizing Reasoning Capability in LLMs via Reinforcement Learning](deepseek-r1.md) | 2025 | Nature 2025 | 사람이 주석한 추론 궤적 없이 LLM 의 추론 능력을 키우기 위해, DeepSeek-V3-Base 에 규칙 기반 정답 보상과 GRPO 로 대규모 강화학습을 적용하고(R1-Zero) cold-start SFT·리젝션 샘플링·선호 보상을 더한 다단계 파이프라인(R1)과 전용 RL 인프라를 제시한 논문이다. |
|  | [DeepSeek-V3.2: Pushing the Frontier of Open Large Language Models](deepseek-v3-2.md) | 2025 | arXiv preprint | 장문맥 효율과 오픈 모델의 추론·에이전트 성능 격차를 줄이기 위해, 경량 인덱서가 top-k 토큰을 고르는 DeepSeek Sparse Attention(DSA)을 계속 학습으로 도입하고, Keep Routing 등 MoE RL 안정화 장치로 사전학습 비용의 10% 를 넘는 RL 을 돌리며 대규모 합성 에이전트 과제로 후학습한 모델 보고서다. |
|  | [mHC: Manifold-Constrained Hyper-Connections](mhc.md) | 2025 | arXiv preprint | Hyper-Connections 의 넓힌 잔차 스트림이 대규모 학습에서 항등 사상을 잃어 신호가 폭발하는 문제를, 잔차 혼합 행렬을 Sinkhorn-Knopp 로 이중 확률 다양체에 사영해 해결하고 커널 융합·선택적 재계산·DualPipe 통신 중첩으로 n=4 에서 추가 학습 시간을 6.7% 로 억제한 논문이다. |
|  | [Generating Long Sequences with Sparse Transformers](sparse-transformer.md) | 2019 | arXiv preprint | self-attention 의 시퀀스 길이 제곱 비용 때문에 긴 시퀀스를 자기회귀로 모델링하기 어려운 문제를, 어텐션을 strided·fixed 희소 패턴으로 인수분해해 O(n√n) 으로 줄이고 재계산·융합 블록 희소 커널·깊은 네트워크용 초기화를 더해 이미지·텍스트·오디오에서 길이 수만 스텝을 수백 층으로 학습한 논문. |
|  | [Outrageously Large Neural Networks: The Sparsely-Gated Mixture-of-Experts Layer](sparsely-gated-moe.md) | 2017 | arXiv preprint | 모델 용량을 늘리면 연산이 비례해 늘어나는 문제를, 게이팅 네트워크가 예제마다 수천 개 FFN 전문가 중 소수만 고르는 Sparsely-Gated MoE 층과 noisy top-k 게이팅·부하 균형 손실·데이터/전문가 병렬 혼합 학습으로 해결해 최대 1370억 파라미터 MoE 로 언어 모델링·번역 성능을 낮은 연산으로 끌어올린 논문. |

> ⭐ = 탑티어 학회·저널 게재 (기준: [CLAUDE.md](../CLAUDE.md))
