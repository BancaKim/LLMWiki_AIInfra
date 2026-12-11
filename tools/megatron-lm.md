---
type: Tool
title: "Megatron-LM"
description: "텐서·파이프라인·데이터 병렬을 결합해 대규모 트랜스포머를 학습하는 NVIDIA 의 오픈소스 프레임워크."
tags: [ai-infra, distributed-training, 3d-parallelism]
resource: https://github.com/NVIDIA/Megatron-LM
timestamp: 2026-12-11
---

# Megatron-LM

[← 도구 목록](index.md)

> 저장소: https://github.com/NVIDIA/Megatron-LM


대규모 트랜스포머 학습 프레임워크. 트랜스포머 블록의 [텐서 병렬](../concepts/tensor-parallelism.md) 분할 방식
([arXiv:1909.08053](https://arxiv.org/abs/1909.08053))으로 알려졌고, [파이프라인 병렬](../concepts/pipeline-parallelism.md)(interleaved 스케줄 포함),
시퀀스 병렬, [전문가 병렬](../concepts/expert-parallelism.md) 등을 결합한 3D 병렬 학습의 기준 구현으로 자주 쓰인다. 핵심 부품은 Megatron-Core 로 분리되어 있다.

## 관련 논문

- [On the Design of Qwen3.8-Next Architecture: Evaluation, Efficiency, and Training Stability](../training/qwen3-8-next.md) — 125B-A6B MoE 인 Qwen3.8-Flash-Next 를 GDN 하이브리드 어텐션·압축 인덱서 희소 어텐션(QSA)·게이트 잔차(GR)·n-gram 임베딩과 Muon 옵티마이저로 설계하고, 손실·단계별 비용·하이퍼파라미터·학습 안정성을 함께 평가해 이전 397B-A17B 플래그십 수준의 품질을 약 1/9 학습 FLOPs 로 얻은 아키텍처 보고서.
