---
type: Concept
title: 전문가 혼합 (Mixture-of-Experts)
description: 여러 FFN 전문가 중 라우터가 토큰마다 일부만 골라 실행해, 총 파라미터는 크게 하면서 토큰당 연산은 작게 유지하는 희소 모델 구조.
tags: [ai-infra, concept]
generated_by: Claude Code (scheduled inbox ingest)
timestamp: "2026-12-11"
---

# 전문가 혼합 (Mixture-of-Experts)

[← 개념 목록](index.md)

## 정의

전문가 혼합(MoE)은 트랜스포머의 FFN 레이어를 여러 개의 전문가(expert) FFN 으로 바꾸고, 학습되는 라우터(gating network)가 각 토큰에 대해 점수가 높은 소수(top-k)의 전문가만 실행하도록 하는 구조다. 선택된 전문가 출력은 라우터 가중치로 합쳐진다. 모든 토큰이 항상 통과하는 공유 전문가(shared expert)를 함께 두는 변형도 흔하다. 전문가 간 부하가 한쪽으로 쏠리지 않도록 보조 손실이나 전문가별 라우팅 bias 조정 같은 부하 균형 장치를 쓴다.

## 왜 중요한가

MoE 는 총 파라미터 수(모델 용량)와 토큰당 활성 파라미터 수(연산량)를 분리해, 같은 FLOPs 예산으로 더 큰 모델을 학습·서빙할 수 있게 한다. 대신 시스템 측면의 부담이 커진다. 전체 가중치를 담을 메모리가 필요하고, 전문가를 여러 장치에 나누는 전문가 병렬에서는 토큰을 보내고 모으는 all-to-all 통신(dispatch/combine)이 병목이 되기 쉽다. 라우팅 불균형은 일부 장치에 작업이 몰리는 지연 꼬리를 만들어 핫 전문가 복제나 재배치가 필요해진다. 추론 디코딩에서는 전문가당 들어오는 토큰 수가 적어 가중치 읽기가 지배하는 메모리 바운드 상태가 되므로, 여러 요청의 토큰을 모아 전문가 배치를 키우거나 어텐션과 FFN 을 분리해 서로 다른 배치 크기로 운용하는 설계가 등장한다. 전문가 가중치는 저비트 양자화의 주요 대상이기도 하다.

## 관련 논문

- [MiniMax-M4: Scaling Model Intelligence Under Compute Constraints](../systems/minimax-m4.md)
