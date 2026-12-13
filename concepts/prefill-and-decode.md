---
type: Concept
title: "프리필과 디코드 (Prefill and Decode)"
description: "LLM 추론의 두 단계 — 프롬프트 전체를 한 번에 처리하는 프리필과 토큰을 하나씩 생성하는 디코드 — 의 서로 다른 성질과 분리 서빙."
tags: [ai-infra, prefill, decode, disaggregation, llm-serving]
timestamp: 2026-12-11
---

# 프리필과 디코드 (Prefill and Decode)

[← 개념 목록](index.md)

## 정의

- **프리필(prefill)**: 입력 프롬프트의 모든 토큰을 병렬로 처리해 [KV 캐시](kv-cache.md) 를 만들고 첫 토큰을 낸다. 큰 행렬 곱 → **연산 병목**에 가깝다. 첫 토큰 지연(TTFT)을 정한다.
- **디코드(decode)**: 토큰을 하나씩 생성하며 매 스텝 가중치와 KV 캐시를 읽는다 → **메모리 대역폭 병목**. 토큰 간 지연(TPOT)을 정한다.

## 왜 중요한가

성질이 다른 두 단계를 같은 GPU·같은 배치에서 돌리면 서로 간섭한다(프리필이 디코드를 막아 TPOT 이 튐).
그래서 다음 설계가 나왔다.

- **chunked prefill** — 프리필을 조각내 디코드 배치와 섞어 간섭을 줄인다.
- **프리필/디코드 분리(disaggregation)** — 두 단계를 다른 GPU 풀에서 실행하고 KV 캐시를 전송한다. 단계별로 병렬화 방식·자원량을
  따로 맞출 수 있다 (예: DistServe [arXiv:2401.09670](https://arxiv.org/abs/2401.09670) OSDI 2024, Splitwise ISCA 2024).
  대가는 KV 캐시 전송 대역폭과 시스템 복잡도다.

## 함께 볼 개념

[루프라인 모델](roofline-model.md) · [연속 배칭](continuous-batching.md) · [서빙 지표](llm-serving-metrics.md)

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
- [GLM-5: from Vibe Coding to Agentic Engineering](../training/glm-5.md) — 장기 에이전트 작업용 744B MoE 모델의 학습·추론 비용과 에이전트 RL 의 GPU 유휴 문제를, dense MLA 모델의 DSA 희소 어텐션 연속 학습과 학습·추론을 분리한 비동기 에이전트 RL 인프라(slime·TITO·DP-aware 라우팅)로 해결한 기술 보고서.
- [MemLLM: End-to-end In-Storage Acceleration of On-device Retrieval-Augmented Generation using Precomputed KV Caches](../hardware/memllm.md) — 온디바이스 RAG 에서 사전 계산 KV 캐시를 좁은 PCIe 로 옮기느라 생기는 I/O 병목을, 선택적 재계산과 쿼리 어텐션을 한 번의 NAND 읽기로 합친 융합 커널과 NAND 채널별 Elastic-SIMD 가속기로 어텐션 전체를 SSD 안에서 실행해 없앤 스토리지 내 연산 구조.
