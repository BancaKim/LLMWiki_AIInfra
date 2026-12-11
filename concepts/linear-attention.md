---
type: Concept
title: 선형 어텐션 (Linear Attention)
description: 어텐션 유사도를 특징 맵 내적으로 바꿔 시퀀스 길이에 선형인 비용과 고정 크기 순환 상태로 계산하는 어텐션 계열.
tags: [ai-infra, concept]
generated_by: Claude Code (scheduled inbox ingest)
timestamp: "2026-12-11"
---

# 선형 어텐션 (Linear Attention)

[← 개념 목록](index.md)

## 정의

선형 어텐션은 셀프 어텐션의 유사도 함수를 지수 함수 대신 특징 맵 φ 의 내적 φ(q)ᵀφ(k) 로 바꿔, 행렬곱의 결합법칙으로 계산 순서를 (QKᵀ)V 에서 Q(KᵀV) 로 바꾸는 기법이다. 키·값의 요약 Σφ(k)vᵀ 를 한 번 만들어 모든 쿼리가 재사용하므로 시퀀스 길이 N 에 대해 시간·메모리가 이차가 아니라 선형으로 늘어난다. 인과 마스킹을 걸면 이 요약이 위치마다 누적되는 고정 크기 상태가 되어, 레이어 전체를 순환 신경망처럼 한 토큰씩 갱신할 수 있다. 특징 맵 선택, 상태를 어떻게 잊고 덮어쓸지(게이트·감쇠·델타 규칙 등)에 따라 다양한 변형이 있다.

## 왜 중요한가

소프트맥스 어텐션 기반 LLM 은 디코딩 때 이전 토큰의 키·값을 모두 KV 캐시에 들고 있어야 하므로, 문맥이 길수록 메모리와 대역폭 부담이 커지고 토큰당 비용도 늘어난다. 선형 어텐션은 문맥 길이와 무관한 고정 크기 상태만 유지하므로 긴 문맥 추론의 메모리 사용량과 지연을 크게 줄일 수 있고, 학습은 병렬 형태로, 추론은 순환 형태로 수행하는 이중 모드가 가능하다. 대신 고정 크기 상태에 정보를 압축하므로 정확한 회상(recall)·검색 능력이 소프트맥스보다 떨어질 수 있어, 실제 모델에서는 소프트맥스 어텐션 레이어와 섞는 하이브리드 구성이 흔하다. 또한 누적합·청크 단위 병렬 계산을 GPU 에서 효율적으로 돌리는 커널 설계가 성능을 좌우한다.

## 관련 논문

- [Transformers are RNNs: Fast Autoregressive Transformers with Linear Attention](../inference/linear-transformer.md)
- [Gated DeltaNet-2: Decoupling Erase and Write in Linear Attention](../kernels/gated-deltanet-2.md) — 선형 어텐션의 델타 규칙에서 하나의 스칼라 게이트가 지우기와 쓰기를 함께 결정하던 제약을, 키 쪽 채널별 지우기 게이트와 값 쪽 채널별 쓰기 게이트로 분리하고 청크 단위 WY 알고리즘·게이트 인지 역전파 Triton 커널로 효율적 학습을 유지해 장문 검색 성능을 높인 순환 어텐션 레이어.
- [Generating Long Sequences with Sparse Transformers](../training/sparse-transformer.md) — self-attention 의 시퀀스 길이 제곱 비용 때문에 긴 시퀀스를 자기회귀로 모델링하기 어려운 문제를, 어텐션을 strided·fixed 희소 패턴으로 인수분해해 O(n√n) 으로 줄이고 재계산·융합 블록 희소 커널·깊은 네트워크용 초기화를 더해 이미지·텍스트·오디오에서 길이 수만 스텝을 수백 층으로 학습한 논문.
