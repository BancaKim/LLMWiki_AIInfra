---
type: Index
title: 추론·서빙 (Inference)
description: LLM 서빙 엔진, 배칭·스케줄링, KV 캐시 관리, 추측 디코딩, 프리필/디코드 분리, 양자화 서빙.
timestamp: '2026-12-11'
---

# 추론·서빙 (Inference)

[← 위키 홈](../index.md)

LLM 서빙 엔진, 배칭·스케줄링, KV 캐시 관리, 추측 디코딩, 프리필/디코드 분리, 양자화 서빙.

이 섹션에는 **4개**의 노트가 있습니다.

| ⭐ | 논문 | 연도 | 게재처 | 한 줄 요약 |
|:--:|------|:----:|--------|-----------|
| ⭐ | [DFlash: Block Diffusion for Flash Speculative Decoding](dflash.md) | 2026 | ICML 2026 | 자기회귀 초안 생성의 순차 비용 때문에 막혀 있던 추측 디코딩 속도를, 대상 모델 은닉 특징을 모든 초안 레이어의 KV 에 주입한 경량 블록 확산 초안 모델로 한 번의 순전파에 토큰 블록을 만들어 끌어올린 기법. |
|  | [DSpark: Confidence-Scheduled Speculative Decoding with Semi-Autoregressive Generation](dspark.md) | 2026 | arXiv preprint | 병렬 초안 모델의 접미부 수용률 감쇠와 고부하 시 검증 낭비를, 병렬 백본에 경량 순차 헤드를 붙인 반자기회귀 초안과 보정된 신뢰도·엔진 처리량 프로파일로 요청별 검증 길이를 정하는 하드웨어 인지 스케줄러로 해결해 DeepSeek-V4 서빙에 배치한 추측 디코딩 프레임워크. |
|  | [MiniMax Sparse Attention](minimax-sparse-attention.md) | 2026 | arXiv preprint | GQA 그룹마다 경량 인덱서가 top-k KV 블록을 골라 그 블록에만 softmax 어텐션을 계산하고, exp-free top-k 와 KV-outer 희소 어텐션 커널을 함께 설계해 1M 문맥에서 어텐션 FLOPs 를 28.4× 줄이고 H800 에서 prefill 14.2×·decode 7.6× 속도를 낸 블록 희소 어텐션. |
| ⭐ | [Transformers are RNNs: Fast Autoregressive Transformers with Linear Attention](linear-transformer.md) | 2020 | ICML 2020 | 소프트맥스 어텐션의 O(N²) 비용과 느린 자기회귀 추론을, 커널 특징 맵 내적과 행렬곱 결합법칙으로 어텐션을 선형화하고 인과 어텐션을 고정 크기 상태의 RNN 으로 재구성해 해결한 논문이다. |

> ⭐ = 탑티어 학회·저널 게재 (기준: [CLAUDE.md](../CLAUDE.md))
