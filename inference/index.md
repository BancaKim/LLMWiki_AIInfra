---
type: Index
title: 추론·서빙 (Inference)
description: LLM 서빙 엔진, 배칭·스케줄링, KV 캐시 관리, 추측 디코딩, 프리필/디코드 분리, 양자화 서빙.
timestamp: '2026-12-11'
---

# 추론·서빙 (Inference)

[← 위키 홈](../index.md)

LLM 서빙 엔진, 배칭·스케줄링, KV 캐시 관리, 추측 디코딩, 프리필/디코드 분리, 양자화 서빙.

이 섹션에는 **8개**의 노트가 있습니다.

| ⭐ | 논문 | 연도 | 게재처 | 한 줄 요약 |
|:--:|------|:----:|--------|-----------|
|  | [DeepSeek-V4.1-Flash: Pushing the Limits of KV Cache Compression](deepseek-v4-1-flash.md) | 2026 | arXiv preprint | 장기 에이전트 워크로드의 KV 캐시 저장·프리필 비용을 줄이기 위해 Causal Encoder-Decoder, 층 간 KV·인덱스를 재사용하는 CSA2, FP4 KV 캐시, SWA Bounded Replay 를 결합해 전역 KV 를 토큰당 890 바이트(V4-Flash 의 약 1/4), persistent KV 를 약 1/8 로 줄인 1M 컨텍스트 멀티모달 MoE 모델. |
| ⭐ | [DFlash: Block Diffusion for Flash Speculative Decoding](dflash.md) | 2026 | ICML 2026 | 자기회귀 초안 생성의 순차 비용 때문에 막혀 있던 추측 디코딩 속도를, 대상 모델 은닉 특징을 모든 초안 레이어의 KV 에 주입한 경량 블록 확산 초안 모델로 한 번의 순전파에 토큰 블록을 만들어 끌어올린 기법. |
|  | [DSpark: Confidence-Scheduled Speculative Decoding with Semi-Autoregressive Generation](dspark.md) | 2026 | arXiv preprint | 병렬 초안 모델의 접미부 수용률 감쇠와 고부하 시 검증 낭비를, 병렬 백본에 경량 순차 헤드를 붙인 반자기회귀 초안과 보정된 신뢰도·엔진 처리량 프로파일로 요청별 검증 길이를 정하는 하드웨어 인지 스케줄러로 해결해 DeepSeek-V4 서빙에 배치한 추측 디코딩 프레임워크. |
|  | [MFlashKV: LLM Model and Storage Infrastructure Co-Design for High-Performance Sparse Attention Serving](mflashkv.md) | 2026 | arXiv preprint | 희소 어텐션 모델의 KV 기록을 분리형 SSD 풀에 두고도 HBM 수준 속도로 서빙하기 위해, 학습된 2-layer lookahead 선택·Softmax Pool FP4 인덱스·4 KiB 페이지 정렬 KV·전역 LRU 캐시·GPU 주도 RDMA–NVMe 엔진을 공동 설계한 시스템. |
|  | [MiniMax Sparse Attention](minimax-sparse-attention.md) | 2026 | arXiv preprint | GQA 그룹마다 경량 인덱서가 top-k KV 블록을 골라 그 블록에만 softmax 어텐션을 계산하고, exp-free top-k 와 KV-outer 희소 어텐션 커널을 함께 설계해 1M 문맥에서 어텐션 FLOPs 를 28.4× 줄이고 H800 에서 prefill 14.2×·decode 7.6× 속도를 낸 블록 희소 어텐션. |
|  | [Mixture-of-Loops Transformer](molt.md) | 2026 | arXiv preprint | 루프 Transformer 의 루프 간 피드백을 잔차 상태 대신 KV 메모리로 바꾸고(Mixture-of-Loops Attention), loop forcing 학습과 단일 통과 MoL 디코딩·U-MoLT 인코더–디코더 분리로 비루프 모델 수준의 디코딩 지연과 KV 저장량을 유지하면서 품질을 높인 모델 구조. |
| ⭐ | [Efficient Memory Management for Large Language Model Serving with PagedAttention](pagedattention.md) | 2023 | SOSP 2023 | LLM 서빙에서 연속 할당·최대 길이 예약 때문에 KV 캐시 메모리가 단편화·중복으로 낭비되는 문제를, 운영체제의 가상 메모리·페이징처럼 KV 캐시를 비연속 고정 크기 블록으로 관리하는 PagedAttention 과 블록 공유·copy-on-write 를 갖춘 서빙 엔진 vLLM 으로 해결해 같은 지연에서 처리량을 2–4× 높인 논문. |
| ⭐ | [Transformers are RNNs: Fast Autoregressive Transformers with Linear Attention](linear-transformer.md) | 2020 | ICML 2020 | 소프트맥스 어텐션의 O(N²) 비용과 느린 자기회귀 추론을, 커널 특징 맵 내적과 행렬곱 결합법칙으로 어텐션을 선형화하고 인과 어텐션을 고정 크기 상태의 RNN 으로 재구성해 해결한 논문이다. |

> ⭐ = 탑티어 학회·저널 게재 (기준: [CLAUDE.md](../CLAUDE.md))
