---
type: Index
title: 분산 학습 (Training)
description: '대규모 모델 학습 시스템: 데이터·텐서·파이프라인·전문가 병렬, 샤딩, 정밀도, 장애 내성.'
timestamp: '2026-12-11'
---

# 분산 학습 (Training)

[← 위키 홈](../index.md)

대규모 모델 학습 시스템: 데이터·텐서·파이프라인·전문가 병렬, 샤딩, 정밀도, 장애 내성.

이 섹션에는 **2개**의 노트가 있습니다.

| ⭐ | 논문 | 연도 | 게재처 | 한 줄 요약 |
|:--:|------|:----:|--------|-----------|
|  | [On the Design of Qwen3.8-Next Architecture: Evaluation, Efficiency, and Training Stability](qwen3-8-next.md) | 2026 | arXiv preprint | 125B-A6B MoE 인 Qwen3.8-Flash-Next 를 GDN 하이브리드 어텐션·압축 인덱서 희소 어텐션(QSA)·게이트 잔차(GR)·n-gram 임베딩과 Muon 옵티마이저로 설계하고, 손실·단계별 비용·하이퍼파라미터·학습 안정성을 함께 평가해 이전 397B-A17B 플래그십 수준의 품질을 약 1/9 학습 FLOPs 로 얻은 아키텍처 보고서. |
|  | [DeepSeek-R1: Incentivizing Reasoning Capability in LLMs via Reinforcement Learning](deepseek-r1.md) | 2025 | arXiv preprint | 사람이 주석한 추론 궤적 없이 LLM 의 추론 능력을 키우기 위해, DeepSeek-V3-Base 에 규칙 기반 정답 보상과 GRPO 로 대규모 강화학습을 적용하고(R1-Zero) cold-start SFT·리젝션 샘플링·선호 보상을 더한 다단계 파이프라인(R1)과 전용 RL 인프라를 제시한 논문이다. |

> ⭐ = 탑티어 학회·저널 게재 (기준: [CLAUDE.md](../CLAUDE.md))
