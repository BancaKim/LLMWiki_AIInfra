---
type: Concept
title: "LLM 서빙 지표 (Serving Metrics)"
description: "TTFT·TPOT·처리량·goodput·SLO 등 LLM 서빙 시스템을 평가할 때 쓰는 지표의 정의와 상충 관계."
tags: [ai-infra, metrics, slo, llm-serving]
timestamp: 2026-12-11
---

# LLM 서빙 지표 (Serving Metrics)

[← 개념 목록](index.md)

## 정의

| 지표 | 뜻 |
|------|----|
| **TTFT** (Time To First Token) | 요청 도착부터 첫 토큰까지 — 대기 + [프리필](prefill-and-decode.md) 시간 |
| **TPOT / ITL** (Time Per Output Token / Inter-Token Latency) | 이후 토큰 사이 간격 — 디코드 속도 |
| **E2E 지연** | 전체 응답 완료까지 ≈ TTFT + TPOT × (출력 토큰 수 − 1) |
| **처리량** | 초당 요청 수 또는 초당 토큰 수 |
| **Goodput** | **지연 SLO 를 지킨** 요청만 센 처리량 |

## 왜 중요한가

서빙 논문의 주장은 대부분 "같은 SLO 에서 처리량(또는 goodput)이 몇 배" 형태다. 그래서 비교할 때
**어떤 SLO·워크로드(입출력 길이 분포)·도착률**에서 측정했는지 확인해야 한다.

- 배치를 키우면 처리량은 오르지만 TPOT·TTFT 가 나빠질 수 있다 → [연속 배칭](continuous-batching.md), 스케줄링.
- 프리필과 디코드는 서로 다른 지표에 영향을 준다 → 분리 서빙.
- 평균보다 꼬리 지연(P90·P99)이 사용자 경험과 SLO 위반을 결정한다.

## 관련 논문

- [DFlash: Block Diffusion for Flash Speculative Decoding](../inference/dflash.md) — 자기회귀 초안 생성의 순차 비용 때문에 막혀 있던 추측 디코딩 속도를, 대상 모델 은닉 특징을 모든 초안 레이어의 KV 에 주입한 경량 블록 확산 초안 모델로 한 번의 순전파에 토큰 블록을 만들어 끌어올린 기법.
- [DSpark: Confidence-Scheduled Speculative Decoding with Semi-Autoregressive Generation](../inference/dspark.md) — 병렬 초안 모델의 접미부 수용률 감쇠와 고부하 시 검증 낭비를, 병렬 백본에 경량 순차 헤드를 붙인 반자기회귀 초안과 보정된 신뢰도·엔진 처리량 프로파일로 요청별 검증 길이를 정하는 하드웨어 인지 스케줄러로 해결해 DeepSeek-V4 서빙에 배치한 추측 디코딩 프레임워크.
- [MFlashKV: LLM Model and Storage Infrastructure Co-Design for High-Performance Sparse Attention Serving](../inference/mflashkv.md) — 희소 어텐션 모델의 KV 기록을 분리형 SSD 풀에 두고도 HBM 수준 속도로 서빙하기 위해, 학습된 2-layer lookahead 선택·Softmax Pool FP4 인덱스·4 KiB 페이지 정렬 KV·전역 LRU 캐시·GPU 주도 RDMA–NVMe 엔진을 공동 설계한 시스템.
- [Efficient Memory Management for Large Language Model Serving with PagedAttention](../inference/pagedattention.md) — LLM 서빙에서 연속 할당·최대 길이 예약 때문에 KV 캐시 메모리가 단편화·중복으로 낭비되는 문제를, 운영체제의 가상 메모리·페이징처럼 KV 캐시를 비연속 고정 크기 블록으로 관리하는 PagedAttention 과 블록 공유·copy-on-write 를 갖춘 서빙 엔진 vLLM 으로 해결해 같은 지연에서 처리량을 2–4× 높인 논문.
