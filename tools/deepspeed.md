---
type: Tool
title: "DeepSpeed"
description: "ZeRO 샤딩·오프로딩 등 대규모 학습·추론 최적화를 제공하는 Microsoft 의 오픈소스 라이브러리."
tags: [ai-infra, distributed-training, zero]
resource: https://github.com/microsoft/DeepSpeed
timestamp: 2026-12-11
---

# DeepSpeed

[← 도구 목록](index.md)

> 저장소: https://github.com/microsoft/DeepSpeed


PyTorch 위에서 동작하는 대규모 학습 최적화 라이브러리. [ZeRO](../concepts/sharded-data-parallelism.md) 단계별 샤딩과 CPU·NVMe 오프로딩,
[파이프라인 병렬](../concepts/pipeline-parallelism.md), [MoE](../concepts/expert-parallelism.md) 학습, [혼합 정밀도](../concepts/mixed-precision-training.md) 를 지원한다.
