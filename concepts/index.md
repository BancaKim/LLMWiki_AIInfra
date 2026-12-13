---
type: Index
title: 개념 (Concepts)
description: 병렬화·메모리·통신·서빙 등 AI 인프라 논문을 읽는 데 필요한 공통 개념.
timestamp: '2026-12-13'
---

# 개념 (Concepts)

[← 위키 홈](../index.md)

병렬화·메모리·통신·서빙 등 AI 인프라 논문을 읽는 데 필요한 공통 개념.

이 섹션에는 **34개**의 노트가 있습니다.

- [AI 인프라 지도 (Overview)](ai-infra-overview.md) — AI 인프라 논문을 학습·추론·커널·시스템·하드웨어 축으로 나눠 보는 이 위키의 출발점.
- [GPU 메모리 계층 (GPU Memory Hierarchy)](gpu-memory-hierarchy.md) — 레지스터·온칩 SRAM·HBM 으로 이어지는 GPU 메모리 계층과, 데이터 이동이 성능을 좌우하는 이유.
- [KV 캐시 (KV Cache)](kv-cache.md) — 자기회귀 디코딩에서 이전 토큰들의 어텐션 키·값을 저장해 재사용하는 메모리 구조이자 LLM 서빙의 핵심 자원.
- [KV 캐시 압축 (KV Cache Compression)](kv-cache-compression.md) — 토큰당 KV 캐시 크기를 엔트리 크기·시퀀스·레이어 축에서 줄여 긴 컨텍스트 서빙의 메모리·저장·전송 비용을 낮추는 기법군.
- [KV 캐시 오프로딩 (KV Cache Offloading)](kv-cache-offloading.md) — GPU HBM 에 다 담기지 않는 KV 캐시를 호스트 DRAM·SSD 같은 하위 저장 계층에 두고 필요할 때 다시 가져와 서빙 용량을 늘리는 기법.
- [LLM 강화학습 (Reinforcement Learning for LLMs)](llm-reinforcement-learning.md) — 생성 응답에 보상을 매겨 언어 모델 정책을 갱신하는 후학습 방식과, 롤아웃 생성이 지배하는 그 시스템적 특성.
- [LLM 서빙 지표 (Serving Metrics)](llm-serving-metrics.md) — TTFT·TPOT·처리량·goodput·SLO 등 LLM 서빙 시스템을 평가할 때 쓰는 지표의 정의와 상충 관계.
- [검색 증강 생성 (Retrieval-Augmented Generation)](retrieval-augmented-generation.md) — 외부 지식 베이스에서 검색한 문서 조각을 질문에 붙여 생성하는 방식으로, 긴 문맥과 짧은 답 때문에 프리필이 지연을 지배하는 서빙 워크로드.
- [데이터 병렬 (Data Parallelism)](data-parallelism.md) — 모델을 장치마다 복제하고 미니배치를 나눠 처리한 뒤 그래디언트를 all-reduce 로 합치는 가장 기본적인 분산 학습 방식.
- [루프 Transformer (Looped Transformer)](looped-transformer.md) — 같은 Transformer 층 묶음을 여러 번 반복 적용해 파라미터 수를 늘리지 않고 계산 깊이와 표현력을 높이는 모델 구조.
- [루프라인 모델 (Roofline Model)](roofline-model.md) — 산술 집약도(FLOPs/byte)로 연산이 연산 병목인지 메모리 대역폭 병목인지 판단하는 성능 모델.
- [멀티 잠재 어텐션 (Multi-head Latent Attention)](multi-latent-attention.md) — 키·값을 헤드별로 저장하지 않고 저차원 잠재 벡터 하나로 압축해 캐시하고, 계산 시 헤드별 키·값으로 복원하거나 흡수해 KV 캐시 크기를 크게 줄이는 어텐션 구조.
- [비동기 강화학습 학습 (Asynchronous RL Training)](asynchronous-rl-training.md) — 롤아웃 생성(추론)과 정책 갱신(학습)을 서로 다른 장치·엔진으로 분리해 동시에 돌려, 길이가 불균형한 롤아웃 때문에 생기는 GPU 유휴를 없애는 LLM 강화학습 시스템 방식.
- [사전학습 데이터 큐레이션 (Pretraining Data Curation)](pretraining-data-curation.md) — Common Crawl 같은 원시 웹 데이터에서 텍스트를 추출하고 언어 판별·중복 제거·품질 필터링·혼합 비율 조정을 거쳐 LLM 사전학습 말뭉치를 만드는 과정.
- [샤딩 데이터 병렬 — ZeRO·FSDP (Sharded Data Parallelism)](sharded-data-parallelism.md) — 데이터 병렬의 중복 저장을 없애기 위해 옵티마이저 상태·그래디언트·파라미터를 장치들에 나눠 보관하는 방식.
- [선형 어텐션 (Linear Attention)](linear-attention.md) — 어텐션 유사도를 특징 맵 내적으로 바꿔 시퀀스 길이에 선형인 비용과 고정 크기 순환 상태로 계산하는 어텐션 계열.
- [스토리지 내 연산 (In-Storage Processing)](in-storage-processing.md) — 데이터를 호스트로 옮기지 않고 SSD 안의 연산 장치로 처리해, 호스트 인터페이스를 지나는 데이터 양을 줄이는 near-data processing 구조.
- [양자화 (Quantization)](quantization.md) — 가중치·활성화·KV 캐시를 INT8·INT4·FP8 같은 적은 비트로 표현해 메모리와 대역폭을 줄이는 기법.
- [연속 배칭 (Continuous Batching)](continuous-batching.md) — 요청 단위가 아니라 디코딩 반복(iteration) 단위로 배치를 다시 구성해, 끝난 요청 자리에 새 요청을 즉시 넣는 LLM 서빙 스케줄링.
- [전문가 병렬 (Expert Parallelism)](expert-parallelism.md) — Mixture-of-Experts 모델의 전문가(expert)들을 여러 장치에 나눠 두고 토큰을 all-to-all 로 보내는 병렬 방식.
- [전문가 혼합 (Mixture-of-Experts)](mixture-of-experts.md) — 여러 FFN 전문가 중 라우터가 토큰마다 일부만 골라 실행해, 총 파라미터는 크게 하면서 토큰당 연산은 작게 유지하는 희소 모델 구조.
- [집합 통신 (Collective Communication)](collective-communication.md) — all-reduce·all-gather·reduce-scatter·all-to-all 처럼 여러 장치가 함께 참여하는 통신 연산과 그 알고리즘.
- [추측 디코딩 (Speculative Decoding)](speculative-decoding.md) — 작은 초안 모델이 여러 토큰을 미리 제안하고 큰 모델이 한 번에 검증해, 출력 분포를 바꾸지 않고 디코딩을 빠르게 하는 기법.
- [커널 융합 (Kernel Fusion)](kernel-fusion.md) — 여러 연산을 하나의 GPU 커널로 합쳐 중간 결과의 메모리 왕복과 커널 실행 오버헤드를 없애는 최적화.
- [텐서 병렬 (Tensor Parallelism)](tensor-parallelism.md) — 한 레이어의 가중치 행렬을 여러 장치로 쪼개 같은 연산을 나눠 계산하는 모델 병렬 방식.
- [파이프라인 병렬 (Pipeline Parallelism)](pipeline-parallelism.md) — 모델의 레이어를 여러 단계(stage)로 나눠 장치에 배치하고 마이크로배치를 흘려 보내는 모델 병렬 방식.
- [페이지 기반 KV 캐시 (Paged KV Cache)](paged-kv-cache.md) — KV 캐시를 고정 크기 블록으로 나눠 블록 테이블로 비연속 물리 메모리에 매핑하고, 필요할 때만 블록을 할당·공유해 단편화를 없애는 LLM 서빙 메모리 관리 방식.
- [프리필과 디코드 (Prefill and Decode)](prefill-and-decode.md) — LLM 추론의 두 단계 — 프롬프트 전체를 한 번에 처리하는 프리필과 토큰을 하나씩 생성하는 디코드 — 의 서로 다른 성질과 분리 서빙.
- [하이브리드 어텐션 (Hybrid Attention)](hybrid-attention.md) — 선형 어텐션·SSM·슬라이딩 윈도우 같은 선형 비용 레이어와 전역 softmax 어텐션 레이어를 레이어별로 섞어 장문맥 비용과 검색 능력을 함께 얻는 모델 구조.
- [하이퍼 커넥션 (Hyper-Connections)](hyper-connections.md) — 잔차 스트림을 n 개의 병렬 스트림으로 넓히고 학습 가능한 작은 행렬로 스트림 간 혼합과 층 입출력 연결 강도를 정하는 잔차 연결의 일반화.
- [혼합 정밀도 학습 (Mixed-Precision Training)](mixed-precision-training.md) — FP16·BF16·FP8 같은 낮은 정밀도로 계산하면서 정확도에 민감한 부분은 높은 정밀도로 유지해 속도와 메모리를 얻는 학습 기법.
- [확산 언어 모델 (Diffusion Language Model)](diffusion-language-model.md) — 마스크된 토큰 시퀀스를 여러 단계에 걸쳐 병렬로 복원해 텍스트를 생성하는 언어 모델로, 자기회귀 디코딩의 순차성을 깨는 대안.
- [활성화 재계산 (Activation Checkpointing)](activation-checkpointing.md) — 역전파에 필요한 활성화를 모두 저장하지 않고 일부만 저장했다가 다시 계산해 메모리를 줄이는 기법.
- [희소 어텐션 (Sparse Attention)](sparse-attention.md) — 각 쿼리가 문맥 전체가 아니라 인덱서나 고정 패턴으로 고른 일부 토큰·블록에만 softmax 어텐션을 계산해 장문맥 비용을 줄이는 기법.
