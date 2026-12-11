---
type: Research Paper
title: "Outrageously Large Neural Networks: The Sparsely-Gated Mixture-of-Experts Layer"
description: 모델 용량을 늘리면 연산이 비례해 늘어나는 문제를, 게이팅 네트워크가 예제마다 수천 개 FFN 전문가 중 소수만 고르는 Sparsely-Gated MoE 층과 noisy top-k 게이팅·부하 균형 손실·데이터/전문가 병렬 혼합 학습으로 해결해 최대 1370억 파라미터 MoE 로 언어 모델링·번역 성능을 낮은 연산으로 끌어올린 논문.
tags: [ai-infra, mixture-of-experts, conditional-computation, sparse-gating, expert-parallelism, load-balancing, language-modeling]
authors: [Noam Shazeer, Azalia Mirhoseini, Krzysztof Maziarz, Andy Davis, Quoc Le, Geoffrey Hinton, Jeff Dean]
year: 2017
venue: arXiv preprint
must_read: false
arxiv: "1701.06538"
resource: https://arxiv.org/abs/1701.06538
source_pdf: sources/pdf/sparsely-gated-moe.pdf
source_sha256: 2567713d198a376b65b92f0c60b9f58c8c5f66755530b92203533a17c4ec4b8e
generated_by: Claude Code (scheduled inbox ingest)
timestamp: "2026-12-11"
---

# Outrageously Large Neural Networks: The Sparsely-Gated Mixture-of-Experts Layer

> 📄 원문: [PDF](../sources/pdf/sparsely-gated-moe.pdf) · [arXiv:1701.06538](https://arxiv.org/abs/1701.06538) · 게재처: arXiv preprint · Claude 자동 작성 노트 — 수치·주장은 원문으로 확인

> 게재처 근거: “arXiv:1701.06538v1 [cs.LG] 23 Jan 2017”

**한 줄 요약:** 모델 용량을 늘리면 연산이 비례해 늘어나는 문제를, 게이팅 네트워크가 예제마다 수천 개 FFN 전문가 중 소수만 고르는 Sparsely-Gated MoE 층과 noisy top-k 게이팅·부하 균형 손실·데이터/전문가 병렬 혼합 학습으로 해결해 최대 1370억 파라미터 MoE 로 언어 모델링·번역 성능을 낮은 연산으로 끌어올린 논문.

## 문제

신경망이 흡수할 수 있는 정보량은 파라미터 수에 묶여 있다. 모든 예제에 모델 전체를 활성화하면 데이터와 모델을 함께 키울 때 학습 비용이 대략 제곱으로 늘어난다. 예제마다 네트워크 일부만 켜는 **조건부 연산(conditional computation)** 이 이론적 해법으로 제안돼 왔지만, 모델 용량·학습 시간·품질에서 큰 개선을 보인 연구는 없었다. 저자들은 원인을 다섯 가지로 정리한다. GPU 는 분기보다 산술이 훨씬 빠르다. 조건부 연산은 활성화된 부분이 받는 배치를 줄인다. 클러스터의 연산 대 네트워크 대역폭 비율이 커서 통신이 병목이 된다. 희소성과 부하 균형을 위해 별도의 손실이 필요하다. 기존 연구는 최대 60만 장 규모의 작은 이미지 데이터에 머물러 수십억 파라미터를 학습할 신호가 부족했다.

## 방법

**Sparsely-Gated Mixture-of-Experts(MoE) 층**: n 개의 전문가(각각 단순한 FFN)와 학습되는 게이팅 네트워크 G 로 이뤄지고, 출력은 Σ G(x)_i · E_i(x) 다. G(x)_i = 0 인 전문가는 계산하지 않는다. 게이트는 **noisy top-k gating** 이다. 입력에 W_g 를 곱한 값에, 학습되는 W_noise 로 크기를 조절한 가우시안 잡음을 더한 뒤 상위 k 개만 남기고 나머지를 −∞ 로 만들어 softmax 를 취한다. 잡음은 부하 균형을 돕는다. 게이트는 나머지 모델과 함께 역전파로 학습된다(k > 1 이면 상위 k 게이트 값이 게이트 가중치에 대해 0 이 아닌 미분을 가진다). 전문가 수가 매우 많을 때는 1차 게이트가 2차 MoE 들을 고르는 2단 **계층형 MoE** 를 쓴다. 이 논문에서는 MoE 를 쌓은 LSTM 층 사이에 두고, 텍스트의 각 위치마다 한 번씩 합성곱처럼 적용한다.

**배치 축소 문제 해결**: n 개 중 k 개를 고르면 각 전문가는 배치 b 중 약 kb/n 개만 받는다. 저자들은 표준 층과 게이트는 [데이터 병렬](../concepts/data-parallelism.md)로 복제하고, 전문가는 장치마다 일부씩 하나의 공유 사본만 두는 방식을 섞었다. d 개 장치의 배치를 합쳐 전문가에 보내므로 전문가 배치가 kbd/n 으로 d 배 커진다. 이는 오늘날의 [전문가 병렬](../concepts/expert-parallelism.md)에 해당한다. 장치를 늘리는 만큼 전문가 수(=파라미터)를 늘려도 장치당 메모리·대역폭과 스텝 시간은 일정하게 유지된다. 여기에 모든 타임스텝을 한 번에 MoE 에 넣는 합성곱식 적용(convolutionality)으로 배치를 타임스텝 수만큼 더 키운다.

**네트워크 대역폭**: 통신은 대부분 전문가 입출력 전송이므로, 전문가의 연산 대 입출력 비율(=은닉층 크기)을 키워 장치의 연산 대 네트워크 비율을 넘기게 했다. 은닉층이 수천 유닛인 전문가를 쓴다.

**부하 균형**: 게이트는 소수 전문가에 큰 가중치를 몰아주는 상태로 수렴하는 경향이 있고, 선택된 전문가가 더 빨리 학습되며 쏠림이 스스로 강화된다. 배치 내 게이트 값 합(중요도)의 변동계수 제곱에 비례하는 L_importance 를 더하고, 잡음을 이용해 전문가별 할당 수의 매끄러운 추정치(Load)를 만들어 그 변동계수 제곱인 L_load 도 더했다. 초기 쏠림으로 메모리가 넘치지 않게 W_g·W_noise 를 0 으로 초기화한다.

**메모리 최적화**(100B 단어 실험): 전문가 은닉층 활성화를 저장하지 않고 역전파 때 다시 계산하며, Adam 의 β1 = 0 으로 1차 모멘트를 없애고 2차 모멘트를 행·열 평균의 외적으로 근사해 GPU 당 최대 10억 파라미터를 담았다.

## 핵심 기여

- 조건부 연산을 실제 대규모 모델에서 처음 실현해, 계산 효율 손실을 작게 유지하면서 모델 용량을 1000배 이상 늘렸고 MoE 층 파라미터를 최대 1370억 개까지 키웠다.
- noisy top-k 게이팅, 계층형 MoE, 중요도·부하 보조 손실로 [전문가 혼합](../concepts/mixture-of-experts.md)을 딥러닝의 범용 층으로 만들었다.
- 데이터 병렬과 전문가 단위 모델 병렬을 섞어 배치 축소와 통신 문제를 푸는 분산 학습 방식을 제시했다.

## 결과

**1B 단어 언어 모델링**(LSTM 2층 사이에 MoE, K40 16–32장): 타임스텝당 연산 약 800만으로 맞춘 모델끼리 비교하면, 전문가 4096개 계층형 MoE 가 테스트 perplexity 를 24% 낮췄다. 표 1 에서 이전 최고 결과(perplexity 34.7, 10 epoch 기준, 1억 5100만 파라미터, 타임스텝당 연산 1억 5100만, K40 32장 59시간)에 비해 저예산 MoE 는 34.1(연산 890만, K40 16장 15시간), 고예산 MoE 는 28.0(연산 1억 4270만, K40 32장 47시간)이었다. 가장 빠른 모델도 연산 6% 만으로 기존 최고치를 넘었다. 계산 효율은 MoE 없는 기준선이 1.07–1.29 TFLOPS/GPU, 저연산 MoE 가 0.74–0.90, 최고연산 MoE 가 1.56 TFLOPS/GPU 였다(K40 이론 최대 4.29).

**100B 단어 Google News**: 같은 연산 예산에서 전문가 65536개(680억 파라미터) 모델이 계산량을 맞춘 기준선보다 perplexity 가 39% 낮았고, 131072개에서는 지나친 희소성 때문인지 다시 나빠졌다. 99.994% 층 희소도에서도 0.72 TFLOPS/GPU 를 유지했지만, 가장 큰 모델은 0.30 TFLOPS/GPU 에 그쳤다.

**기계 번역**(GNMT 변형, 전문가 2048개, 총 87억 파라미터, 타임스텝당 연산 8500만): WMT'14 영→불 40.56 BLEU, 영→독 26.03 BLEU 로 GNMT 기준선 대비 각각 1.34, 1.12 BLEU 를 높였다. Google 영→불 프로덕션 데이터에서는 학습 시간 1/6 로 테스트 BLEU 를 1.01 높였다. 12개 언어쌍 다국어 모델은 다국어 GNMT 보다 dev perplexity 가 19% 낮았고 12쌍 중 11쌍에서 BLEU 가 높았다(최대 5.84). 다만 영→한은 1.79 낮았다.

**부하 균형 절삭**(MoE-256, 표 6): 보조 손실이 없으면 perplexity 39.8, 최다 부하 전문가의 평균 대비 부하가 17.80 이었다. 두 손실 중 하나라도 쓰면 perplexity 35.6–35.7 로 비슷했고, w_load 가 클수록 최대 부하 비율이 낮아졌다(두 계수 1.0 에서 1.07).

## 한계와 시사점

1B 단어 코퍼스에서는 MoE 파라미터가 10억을 넘으면 이득이 줄었고, 100B 단어에서도 전문가가 너무 많으면 품질이 떨어졌다. 최대 모델은 GPU 수에 비례해 배치를 늘리지 않아 효율이 낮았다. 기계 번역 일부 실험은 인프라 사정으로 전문가마다 정확히 같은 수의 예제를 받는 배치 단위 엄격 균형 게이팅을 따로 써야 했다. 추론 시에는 학습한 임계값 마스크로 이를 근사한다. 재귀적으로 MoE 를 쓰는 RNN 은 다루지 않았고, 조 단위 파라미터 학습은 목표로만 남았다. 모델은 LSTM 기반이고, 이 PDF 는 "Under review as a conference paper at ICLR 2017" 판본이다.

이 논문이 정리한 문제들(배치 축소, 전문가 간 all-to-all [집합 통신](../concepts/collective-communication.md), 부하 쏠림과 보조 손실, 전문가 활성화 재계산)은 이후 Transformer MoE 에서도 그대로 핵심 시스템 문제로 이어진다. 총 파라미터와 토큰당 연산을 분리한다는 발상은 [Qwen3.8-Next](qwen3-8-next.md)나 [MiniMax-M4](../systems/minimax-m4.md) 같은 대형 MoE 모델 설계의 출발점이다.

## 관련 항목

- [전문가 혼합 (Mixture-of-Experts)](../concepts/mixture-of-experts.md)
- [전문가 병렬 (Expert Parallelism)](../concepts/expert-parallelism.md)
- [데이터 병렬 (Data Parallelism)](../concepts/data-parallelism.md)
- [집합 통신 (Collective Communication)](../concepts/collective-communication.md)
- [활성화 재계산 (Activation Checkpointing)](../concepts/activation-checkpointing.md)
- [On the Design of Qwen3.8-Next Architecture: Evaluation, Efficiency, and Training Stability](qwen3-8-next.md)
- [MiniMax-M4: Scaling Model Intelligence Under Compute Constraints](../systems/minimax-m4.md)

## 참고문헌

- Noam Shazeer, Azalia Mirhoseini, Krzysztof Maziarz, Andy Davis, Quoc Le, Geoffrey Hinton et al. (2017). *Outrageously Large Neural Networks: The Sparsely-Gated Mixture-of-Experts Layer*. arXiv preprint. arXiv:1701.06538 — https://arxiv.org/abs/1701.06538
