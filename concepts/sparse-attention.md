---
type: Concept
title: 희소 어텐션 (Sparse Attention)
description: 각 쿼리가 문맥 전체가 아니라 인덱서나 고정 패턴으로 고른 일부 토큰·블록에만 softmax 어텐션을 계산해 장문맥 비용을 줄이는 기법.
tags: [ai-infra, concept]
generated_by: Claude Code (scheduled inbox ingest)
timestamp: "2026-12-11"
---

# 희소 어텐션 (Sparse Attention)

[← 개념 목록](index.md)

## 정의

희소 어텐션(sparse attention)은 각 쿼리가 앞선 모든 키·값을 보는 대신, 일부 위치만 골라 그 위에서 softmax 어텐션을 계산하는 방식이다. 어떤 위치를 볼지는 슬라이딩 윈도우·전역 토큰·attention sink 같은 고정 패턴으로 정하거나, 쿼리 내용에 따라 동적으로 고른다. 동적 방식은 보통 두 단계로 나뉜다. 가벼운 인덱서(selector)가 후보 토큰이나 블록에 점수를 매겨 top-k 를 고르고, 본 어텐션은 고른 집합 안에서만 정확한 softmax 를 계산한다. 선택 단위는 토큰 단위(정밀하지만 GPU 행렬 연산에 매핑하기 어렵다)와 연속된 블록 단위(메모리 접근이 규칙적이다)로 나뉜다. 인덱서를 서빙 시점에만 붙이는 방법과 사전학습·지속학습 중에 함께 학습하는 방법이 있다.

## 왜 중요한가

표준 softmax 어텐션의 연산량은 시퀀스 길이에 대해 제곱으로 늘고, 디코딩 때마다 KV 캐시 전체를 읽어야 한다. 수십만~수백만 토큰 문맥에서는 이것이 prefill 시간과 decode 대역폭을 모두 지배한다. 희소 어텐션은 쿼리당 보는 토큰 수를 고정해 비용을 문맥 길이와 거의 무관하게 만들면서도, 선형 어텐션과 달리 고른 위치에 대해서는 정확한 softmax 를 유지한다. 다만 이론적 FLOPs 절감이 실제 속도로 이어지려면 인덱서 자체의 비용, top-k 선택, 불규칙한 gather 접근, 특정 블록에 몰리는 부하를 커널 수준에서 다뤄야 한다. 그래서 알고리즘과 GPU 커널을 함께 설계하는 것이 핵심 과제가 된다. 인덱서 품질이 낮으면 중요한 문맥을 놓쳐 장문맥 검색 성능이 떨어질 수 있다는 점도 설계상 상충 관계다.

## 관련 논문

- [MiniMax Sparse Attention](../inference/minimax-sparse-attention.md)
- [On the Design of Qwen3.8-Next Architecture: Evaluation, Efficiency, and Training Stability](../training/qwen3-8-next.md) — 125B-A6B MoE 인 Qwen3.8-Flash-Next 를 GDN 하이브리드 어텐션·압축 인덱서 희소 어텐션(QSA)·게이트 잔차(GR)·n-gram 임베딩과 Muon 옵티마이저로 설계하고, 손실·단계별 비용·하이퍼파라미터·학습 안정성을 함께 평가해 이전 397B-A17B 플래그십 수준의 품질을 약 1/9 학습 FLOPs 로 얻은 아키텍처 보고서.
- [MiniMax-M4: Scaling Model Intelligence Under Compute Constraints](../systems/minimax-m4.md) — HBM·연산이 제한된 이종 가속기에서 2.74T MoE 모델을 학습·서빙하기 위해, 하드웨어에 맞춘 희소 어텐션 MSA2·SSD 기반 KV 저장(MFlashKV)·전력 인지 추론 최적화·RL 인프라(Forge)를 모델과 함께 공동 설계한 기술 보고서.
- [DeepSeek-V4.1-Flash: Pushing the Limits of KV Cache Compression](../inference/deepseek-v4-1-flash.md) — 장기 에이전트 워크로드의 KV 캐시 저장·프리필 비용을 줄이기 위해 Causal Encoder-Decoder, 층 간 KV·인덱스를 재사용하는 CSA2, FP4 KV 캐시, SWA Bounded Replay 를 결합해 전역 KV 를 토큰당 890 바이트(V4-Flash 의 약 1/4), persistent KV 를 약 1/8 로 줄인 1M 컨텍스트 멀티모달 MoE 모델.
- [MFlashKV: LLM Model and Storage Infrastructure Co-Design for High-Performance Sparse Attention Serving](../inference/mflashkv.md) — 희소 어텐션 모델의 KV 기록을 분리형 SSD 풀에 두고도 HBM 수준 속도로 서빙하기 위해, 학습된 2-layer lookahead 선택·Softmax Pool FP4 인덱스·4 KiB 페이지 정렬 KV·전역 LRU 캐시·GPU 주도 RDMA–NVMe 엔진을 공동 설계한 시스템.
- [Generating Long Sequences with Sparse Transformers](../training/sparse-transformer.md) — self-attention 의 시퀀스 길이 제곱 비용 때문에 긴 시퀀스를 자기회귀로 모델링하기 어려운 문제를, 어텐션을 strided·fixed 희소 패턴으로 인수분해해 O(n√n) 으로 줄이고 재계산·융합 블록 희소 커널·깊은 네트워크용 초기화를 더해 이미지·텍스트·오디오에서 길이 수만 스텝을 수백 층으로 학습한 논문.
- [GLM-5: from Vibe Coding to Agentic Engineering](../training/glm-5.md) — 장기 에이전트 작업용 744B MoE 모델의 학습·추론 비용과 에이전트 RL 의 GPU 유휴 문제를, dense MLA 모델의 DSA 희소 어텐션 연속 학습과 학습·추론을 분리한 비동기 에이전트 RL 인프라(slime·TITO·DP-aware 라우팅)로 해결한 기술 보고서.
- [DeepSeek-V3.2: Pushing the Frontier of Open Large Language Models](../training/deepseek-v3-2.md) — 장문맥 효율과 오픈 모델의 추론·에이전트 성능 격차를 줄이기 위해, 경량 인덱서가 top-k 토큰을 고르는 DeepSeek Sparse Attention(DSA)을 계속 학습으로 도입하고, Keep Routing 등 MoE RL 안정화 장치로 사전학습 비용의 10% 를 넘는 RL 을 돌리며 대규모 합성 에이전트 과제로 후학습한 모델 보고서다.
