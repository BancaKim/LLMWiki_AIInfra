---
type: Concept
title: "텐서 병렬 (Tensor Parallelism)"
description: "한 레이어의 가중치 행렬을 여러 장치로 쪼개 같은 연산을 나눠 계산하는 모델 병렬 방식."
tags: [ai-infra, parallelism, model-parallelism, distributed-training]
timestamp: 2026-12-11
---

# 텐서 병렬 (Tensor Parallelism)

[← 개념 목록](index.md)

## 정의

레이어 내부의 행렬 곱을 장치들에 나눈다. 트랜스포머에서는 MLP 의 첫 행렬을 **열 방향**, 두 번째 행렬을 **행 방향**으로
나누면 중간에 통신 없이 계산하고 블록 끝에서 한 번 [all-reduce](collective-communication.md) 하면 된다
(어텐션은 헤드 단위로 나눈다). 이 분할 방식은 Megatron-LM([arXiv:1909.08053](https://arxiv.org/abs/1909.08053))이 널리 알렸다.

## 왜 중요한가

장치 하나에 레이어 하나도 다 안 들어갈 만큼 큰 모델을 학습·서빙할 수 있게 하고, 레이어당 계산 시간도 줄인다.

- **통신 빈도가 높다** — 레이어마다 집합 통신이 있으므로 NVLink 처럼 빠른 **노드 내부** 연결에서 주로 쓴다.
- **시퀀스 병렬** — 텐서 병렬에서 복제되던 LayerNorm·드롭아웃 구간의 활성화를 시퀀스 축으로 나눠 메모리를 더 줄이는 확장.
- **서빙** — 큰 모델을 여러 GPU 에 올릴 때 지연시간을 줄이는 기본 수단이다.

## 함께 볼 개념

[데이터 병렬](data-parallelism.md) · [파이프라인 병렬](pipeline-parallelism.md) · [전문가 병렬](expert-parallelism.md)

## 관련 논문

- [On the Design of Qwen3.8-Next Architecture: Evaluation, Efficiency, and Training Stability](../training/qwen3-8-next.md) — 125B-A6B MoE 인 Qwen3.8-Flash-Next 를 GDN 하이브리드 어텐션·압축 인덱서 희소 어텐션(QSA)·게이트 잔차(GR)·n-gram 임베딩과 Muon 옵티마이저로 설계하고, 손실·단계별 비용·하이퍼파라미터·학습 안정성을 함께 평가해 이전 397B-A17B 플래그십 수준의 품질을 약 1/9 학습 FLOPs 로 얻은 아키텍처 보고서.
- [Efficient Memory Management for Large Language Model Serving with PagedAttention](../inference/pagedattention.md) — LLM 서빙에서 연속 할당·최대 길이 예약 때문에 KV 캐시 메모리가 단편화·중복으로 낭비되는 문제를, 운영체제의 가상 메모리·페이징처럼 KV 캐시를 비연속 고정 크기 블록으로 관리하는 PagedAttention 과 블록 공유·copy-on-write 를 갖춘 서빙 엔진 vLLM 으로 해결해 같은 지연에서 처리량을 2–4× 높인 논문.
