---
type: Concept
title: "KV 캐시 (KV Cache)"
description: "자기회귀 디코딩에서 이전 토큰들의 어텐션 키·값을 저장해 재사용하는 메모리 구조이자 LLM 서빙의 핵심 자원."
tags: [ai-infra, kv-cache, llm-serving, memory]
timestamp: 2026-12-11
---

# KV 캐시 (KV Cache)

[← 개념 목록](index.md)

## 정의

트랜스포머 디코더는 새 토큰을 만들 때 이전 모든 토큰의 어텐션 **키(K)·값(V)** 이 필요하다. 매번 다시 계산하지 않도록
레이어마다 K·V 를 저장해 두는 것이 KV 캐시다. 크기는 대략 `2 × 레이어 수 × KV 헤드 수 × 헤드 차원 × 시퀀스 길이 × 배치 × 바이트 수` 에 비례한다.

## 왜 중요한가

서빙에서 HBM 의 상당 부분을 KV 캐시가 차지하므로, **동시에 처리할 수 있는 요청 수(=처리량)** 가 KV 캐시 관리에 달려 있다.

- **메모리 관리** — 요청마다 길이가 달라 연속 공간을 미리 잡으면 단편화로 낭비가 크다. 고정 크기 블록으로 나눠
  가상 메모리처럼 관리하는 페이징 방식(vLLM 의 PagedAttention, [arXiv:2309.06180](https://arxiv.org/abs/2309.06180), SOSP 2023)이 대표적이다.
- **재사용** — 공통 프롬프트(시스템 프롬프트, 대화 이력)의 KV 를 요청 간에 공유하는 **프리픽스 캐싱**.
- **축소** — MQA·GQA 로 KV 헤드 수를 줄이거나, KV 를 [양자화](quantization.md)·압축·토큰 선택(eviction)으로 줄인다.
- **계층화·이동** — CPU 메모리·SSD 로 내리거나, [프리필/디코드 분리](prefill-and-decode.md) 시 GPU 간에 전송한다.

## 함께 볼 개념

[연속 배칭](continuous-batching.md) · [루프라인 모델](roofline-model.md) · [서빙 지표](llm-serving-metrics.md)

## 관련 논문

- [Transformers are RNNs: Fast Autoregressive Transformers with Linear Attention](../inference/linear-transformer.md) — 소프트맥스 어텐션의 O(N²) 비용과 느린 자기회귀 추론을, 커널 특징 맵 내적과 행렬곱 결합법칙으로 어텐션을 선형화하고 인과 어텐션을 고정 크기 상태의 RNN 으로 재구성해 해결한 논문이다.
- [DFlash: Block Diffusion for Flash Speculative Decoding](../inference/dflash.md) — 자기회귀 초안 생성의 순차 비용 때문에 막혀 있던 추측 디코딩 속도를, 대상 모델 은닉 특징을 모든 초안 레이어의 KV 에 주입한 경량 블록 확산 초안 모델로 한 번의 순전파에 토큰 블록을 만들어 끌어올린 기법.
- [DSpark: Confidence-Scheduled Speculative Decoding with Semi-Autoregressive Generation](../inference/dspark.md) — 병렬 초안 모델의 접미부 수용률 감쇠와 고부하 시 검증 낭비를, 병렬 백본에 경량 순차 헤드를 붙인 반자기회귀 초안과 보정된 신뢰도·엔진 처리량 프로파일로 요청별 검증 길이를 정하는 하드웨어 인지 스케줄러로 해결해 DeepSeek-V4 서빙에 배치한 추측 디코딩 프레임워크.
- [Gated DeltaNet-2: Decoupling Erase and Write in Linear Attention](../kernels/gated-deltanet-2.md) — 선형 어텐션의 델타 규칙에서 하나의 스칼라 게이트가 지우기와 쓰기를 함께 결정하던 제약을, 키 쪽 채널별 지우기 게이트와 값 쪽 채널별 쓰기 게이트로 분리하고 청크 단위 WY 알고리즘·게이트 인지 역전파 Triton 커널로 효율적 학습을 유지해 장문 검색 성능을 높인 순환 어텐션 레이어.
- [MiniMax Sparse Attention](../inference/minimax-sparse-attention.md) — GQA 그룹마다 경량 인덱서가 top-k KV 블록을 골라 그 블록에만 softmax 어텐션을 계산하고, exp-free top-k 와 KV-outer 희소 어텐션 커널을 함께 설계해 1M 문맥에서 어텐션 FLOPs 를 28.4× 줄이고 H800 에서 prefill 14.2×·decode 7.6× 속도를 낸 블록 희소 어텐션.
- [On the Design of Qwen3.8-Next Architecture: Evaluation, Efficiency, and Training Stability](../training/qwen3-8-next.md) — 125B-A6B MoE 인 Qwen3.8-Flash-Next 를 GDN 하이브리드 어텐션·압축 인덱서 희소 어텐션(QSA)·게이트 잔차(GR)·n-gram 임베딩과 Muon 옵티마이저로 설계하고, 손실·단계별 비용·하이퍼파라미터·학습 안정성을 함께 평가해 이전 397B-A17B 플래그십 수준의 품질을 약 1/9 학습 FLOPs 로 얻은 아키텍처 보고서.
- [MiniMax-M4: Scaling Model Intelligence Under Compute Constraints](../systems/minimax-m4.md) — HBM·연산이 제한된 이종 가속기에서 2.74T MoE 모델을 학습·서빙하기 위해, 하드웨어에 맞춘 희소 어텐션 MSA2·SSD 기반 KV 저장(MFlashKV)·전력 인지 추론 최적화·RL 인프라(Forge)를 모델과 함께 공동 설계한 기술 보고서.
- [DeepSeek-V4.1-Flash: Pushing the Limits of KV Cache Compression](../inference/deepseek-v4-1-flash.md) — 장기 에이전트 워크로드의 KV 캐시 저장·프리필 비용을 줄이기 위해 Causal Encoder-Decoder, 층 간 KV·인덱스를 재사용하는 CSA2, FP4 KV 캐시, SWA Bounded Replay 를 결합해 전역 KV 를 토큰당 890 바이트(V4-Flash 의 약 1/4), persistent KV 를 약 1/8 로 줄인 1M 컨텍스트 멀티모달 MoE 모델.
- [MFlashKV: LLM Model and Storage Infrastructure Co-Design for High-Performance Sparse Attention Serving](../inference/mflashkv.md) — 희소 어텐션 모델의 KV 기록을 분리형 SSD 풀에 두고도 HBM 수준 속도로 서빙하기 위해, 학습된 2-layer lookahead 선택·Softmax Pool FP4 인덱스·4 KiB 페이지 정렬 KV·전역 LRU 캐시·GPU 주도 RDMA–NVMe 엔진을 공동 설계한 시스템.
- [Mixture-of-Loops Transformer](../inference/molt.md) — 루프 Transformer 의 루프 간 피드백을 잔차 상태 대신 KV 메모리로 바꾸고(Mixture-of-Loops Attention), loop forcing 학습과 단일 통과 MoL 디코딩·U-MoLT 인코더–디코더 분리로 비루프 모델 수준의 디코딩 지연과 KV 저장량을 유지하면서 품질을 높인 모델 구조.
- [Efficient Memory Management for Large Language Model Serving with PagedAttention](../inference/pagedattention.md) — LLM 서빙에서 연속 할당·최대 길이 예약 때문에 KV 캐시 메모리가 단편화·중복으로 낭비되는 문제를, 운영체제의 가상 메모리·페이징처럼 KV 캐시를 비연속 고정 크기 블록으로 관리하는 PagedAttention 과 블록 공유·copy-on-write 를 갖춘 서빙 엔진 vLLM 으로 해결해 같은 지연에서 처리량을 2–4× 높인 논문.
- [MemLLM: End-to-end In-Storage Acceleration of On-device Retrieval-Augmented Generation using Precomputed KV Caches](../hardware/memllm.md) — 온디바이스 RAG 에서 사전 계산 KV 캐시를 좁은 PCIe 로 옮기느라 생기는 I/O 병목을, 선택적 재계산과 쿼리 어텐션을 한 번의 NAND 읽기로 합친 융합 커널과 NAND 채널별 Elastic-SIMD 가속기로 어텐션 전체를 SSD 안에서 실행해 없앤 스토리지 내 연산 구조.
