---
type: Research Paper
title: "Transformers are RNNs: Fast Autoregressive Transformers with Linear Attention"
description: 소프트맥스 어텐션의 O(N²) 비용과 느린 자기회귀 추론을, 커널 특징 맵 내적과 행렬곱 결합법칙으로 어텐션을 선형화하고 인과 어텐션을 고정 크기 상태의 RNN 으로 재구성해 해결한 논문이다.
tags: [ai-infra, linear-attention, efficient-attention, kernel-methods, autoregressive-decoding, recurrent-neural-network, long-sequence]
authors: [Angelos Katharopoulos, Apoorv Vyas, Nikolaos Pappas, François Fleuret]
year: 2020
venue: ICML 2020
venue_tier: top-tier
must_read: true
arxiv: "2006.16236"
resource: https://arxiv.org/abs/2006.16236
source_pdf: sources/pdf/linear-transformer.pdf
source_sha256: 2e655ef4a8d85428b576c8e0827d68f1c97950318ba03c9887c5b019a9a332fd
generated_by: Claude Code (scheduled inbox ingest)
timestamp: "2026-12-11"
---

# ⭐ Transformers are RNNs: Fast Autoregressive Transformers with Linear Attention

> ⭐ **필독 (MUST-READ)** · 탑티어 학회 게재: **ICML 2020**

> 📄 원문: [PDF](../sources/pdf/linear-transformer.pdf) · [arXiv:2006.16236](https://arxiv.org/abs/2006.16236) · 게재처: ICML 2020 · Claude 자동 작성 노트 — 수치·주장은 원문으로 확인

> 게재처 근거: “Proceedings of the 37th International Conference on Machine Learning, Online, PMLR 119, 2020. Copyright 2020 by the author(s).”

**한 줄 요약:** 소프트맥스 어텐션의 O(N²) 비용과 느린 자기회귀 추론을, 커널 특징 맵 내적과 행렬곱 결합법칙으로 어텐션을 선형화하고 인과 어텐션을 고정 크기 상태의 RNN 으로 재구성해 해결한 논문이다.

## 문제

트랜스포머의 소프트맥스 셀프 어텐션은 길이 N 인 입력에 대해 시간·메모리가 모두 O(N²) 로 커진다. 학습 때는 쿼리·키·값에 대한 그래디언트를 구하려고 전체 어텐션 행렬을 저장해야 하고, 자기회귀 추론 때는 타임스텝 i 의 출력이 i+1 의 입력이 되므로 병렬화가 불가능하며 매 스텝마다 이전 모든 위치에 대해 어텐션을 다시 계산해야 한다. 그 결과 긴 시퀀스에서 학습이 느리고 문맥 길이가 제한된다.

기존 효율화 연구는 두 갈래였다. 가지치기·양자화·지식 증류 등은 상수 배를 줄일 뿐 시퀀스 길이에 대한 이차 복잡도를 바꾸지 못한다. Sparse Transformer(O(N√N))와 Reformer(LSH, O(N log N))는 복잡도를 낮췄지만 긴 시퀀스 **학습**을 빠르게 할 뿐 **자기회귀 추론**은 가속하지 못한다. 특히 Reformer 는 LSH 를 쓰려고 키를 쿼리와 같게 제약하므로 키와 쿼리가 달라야 하는 디코딩 과제에는 쓸 수 없다고 저자들은 지적한다.

## 방법

**일반화된 어텐션.** 출력 V'ᵢ 를 유사도 sim(Qᵢ, Kⱼ) 로 가중한 Vⱼ 의 정규화된 합으로 쓰면, 소프트맥스 어텐션은 sim(q, k) = exp(qᵀk/√D) 인 특수한 경우다. 어텐션 함수가 되려면 sim 이 음수가 아니기만 하면 되므로, 임의의 양의 커널을 쓸 수 있다.

**커널 선형화.** 커널을 특징 맵 φ 의 내적 sim(Q, K) = φ(Q)ᵀφ(K) 로 두면 행렬곱의 결합법칙에 의해 (φ(Q)φ(K)ᵀ)V = φ(Q)(φ(K)ᵀV) 가 된다. Σⱼ φ(Kⱼ)Vⱼᵀ 와 Σⱼ φ(Kⱼ) 를 **한 번만** 계산해 모든 쿼리가 재사용하므로 시간·메모리가 O(N) 이 된다. 논문의 비용 분석에서 소프트맥스 어텐션은 O(N² max(D, M)), 특징 차원 C 인 선형 어텐션은 O(NCM) 이다. 지수 커널의 특징 맵은 무한 차원이라 소프트맥스를 정확히 선형화할 수는 없고, 2차 다항 커널은 O(ND²M) 으로 N > D² 일 때 유리하다. 실험에는 φ(x) = elu(x) + 1 을 써서 O(NDM) 을 얻는다(음수 입력에서 그래디언트가 0 이 되지 않도록 relu 대신 elu 를 택함).

**인과 마스킹.** 위치 i 가 j ≤ i 만 보게 하면 Sᵢ = Σ_{j≤i} φ(Kⱼ)Vⱼᵀ, Zᵢ = Σ_{j≤i} φ(Kⱼ) 로 쓸 수 있고 V'ᵢ = φ(Qᵢ)ᵀSᵢ / φ(Qᵢ)ᵀZᵢ 이다. Sᵢ·Zᵢ 는 직전 값에서 상수 시간에 갱신된다. 다만 프레임워크에서 순진하게 구현하면 역전파용으로 모든 Sᵢ 를 저장해 메모리가 max(D, M) 배로 늘어난다. 저자들은 분자의 그래디언트를 **누적합**으로 유도해, 순전파·역전파 모두 선형 시간·상수 메모리(연산 O(NCM), 메모리 O(N max(C, M)))로 계산하는 알고리즘을 제시하고 약 200줄의 CUDA 코드로 구현했다.

**트랜스포머 = RNN.** 인과 선형 어텐션 레이어는 은닉 상태 두 개 — 어텐션 메모리 s 와 정규화 메모리 z — 를 가진 순환 신경망으로 다시 쓸 수 있다: sᵢ = sᵢ₋₁ + φ(xᵢW_K)(xᵢW_V)ᵀ, zᵢ = zᵢ₋₁ + φ(xᵢW_K). 학습 때는 전체 시퀀스를 병렬로 처리하고, 추론 때는 RNN 처럼 고정 크기 상태만 갱신하므로 **토큰당 비용과 메모리가 시퀀스 길이와 무관하게 일정**하다. 소프트맥스 디코딩에서 [KV 캐시](../concepts/kv-cache.md)가 길이에 비례해 커지는 것과 대조된다. 저자들은 이 정식화가 특징 함수에 제약을 두지 않으므로 이론상 소프트맥스를 포함한 어떤 트랜스포머에도 적용된다고 본다.

## 핵심 기여

- 셀프 어텐션을 커널 특징 맵의 선형 내적으로 표현하고 결합법칙을 이용해 복잡도를 O(N²) 에서 O(N) 으로 낮춘 [선형 어텐션](../concepts/linear-attention.md) 정식화.
- 인과 마스킹을 유지하면서도 선형 시간·상수 메모리로 순전파와 역전파를 계산하는 누적합 기반 그래디언트 유도와 CUDA 구현.
- 인과 트랜스포머 레이어가 고정 크기 상태를 가진 RNN 이라는 관점을 제시해, 병렬 학습과 상수 비용 자기회귀 추론을 함께 얻음.

## 결과

비교 대상은 PyTorch 기본 구현의 소프트맥스 트랜스포머와 Reformer(lsh-X, X 는 해싱 라운드 수)다.

- **합성 복사 과제**(최대 길이 128, 기호 10종, 4층·8헤드, 배치 64, RAdam): 선형 어텐션은 안정적으로 수렴해 소프트맥스와 같은 최종 손실에 도달했고, 해싱 노이즈가 있는 lsh 보다 낮은 손실을 보였다.
- **메모리·시간**(N = 2⁹~2¹⁶, NVIDIA GTX 1080 Ti 11GB, 순전파+역전파): 메모리 한계로 소프트맥스는 4,096, lsh-4·lsh-8 은 16,384 까지만 측정 가능했다. 선형 어텐션은 모든 설정에서 기준선보다 빠르고 메모리를 덜 썼으며, Reformer 와 함께 길이에 선형으로 늘었다.
- **MNIST 이미지 생성**(8층·8헤드, 250 에폭, 배치 10): bits/dim 은 소프트맥스 0.621, 선형 0.644 로 비슷했고 생성 처리량은 0.45 대 142.8 images/sec 로 **317배**였다. 상태 sᵢ·zᵢ 만 저장하면 되므로 단일 GPU 에서 MNIST 이미지 10,000장을 동시에 생성할 수 있었다.
- **CIFAR-10 이미지 생성**(16층, 단일 GPU 에서 7일 학습; 소프트맥스는 24GB P40 에서 배치 1, 나머지는 배치 4): 선형 모델은 같은 시간에 소프트맥스보다 3배 많은 에폭을 돌아 bits/dim 3.40(소프트맥스 3.47)을 얻었고, 처리량은 17.85 대 0.004 images/sec 로 **4,462배**였다.
- **음성 인식**(WSJ 80시간, CTC, 9층·6헤드): 음소 오류율(PER)·에폭당 시간이 소프트맥스 5.12 / 2,711초, LSH-4 9.33 / 2,250초, Bi-LSTM 10.94 / 1,047초, 선형 8.08 / 824초였다. PER 은 소프트맥스가 가장 낮지만 선형은 에폭당 3배 이상 빠르다.
- **부록 — KV 를 저장해 재사용하는 stateful-softmax 기준선**: 처리량이 MNIST 7.56, CIFAR-10 0.32 images/sec 로 일반 소프트맥스보다 빨랐지만, CIFAR-10 에서 선형 모델이 여전히 50배 이상 빨랐다. 배치 1 로 이미지 한 장을 만드는 시간(CIFAR-10)은 선형 45.1초(CPU)·61.3초(GPU), 소프트맥스 8,651.4초·300.1초, stateful-softmax 71.9초·70.4초였다.

## 한계와 시사점

- **품질 격차**: 음성 인식에서는 소프트맥스가 PER 과 수렴 모두에서 분명히 앞섰다. 이미지 생성의 bits/dim 도 MNIST 에서는 소프트맥스가 약간 낫다.
- **특징 맵 선택**: 실험에 쓴 elu(x)+1 은 소프트맥스의 근사가 아니며, 어떤 특징 맵이 좋은지는 열린 문제로 남았다. 저자들은 무작위 푸리에 특징으로 RBF 커널을 근사하면 소프트맥스로 사전학습된 모델을 활용할 수 있을 것이라고 제안한다.
- **하드웨어 활용**: 배치 1 생성에서는 모든 방법이 GPU 를 충분히 쓰지 못했고, 선형 모델은 오히려 CPU 에서 더 빨랐다. 어텐션 비용이 작아져 시퀀스를 도는 바깥 루프가 병목이 되기 때문이며, 순환형 디코딩의 GPU 효율은 별도 과제다.
- **실험 범위**: 검증은 합성 과제, MNIST(784 픽셀)·CIFAR-10 이미지 생성, 음성 인식에 한정되며 대규모 언어 모델 학습은 다루지 않는다.
- **시사점**: 상태 크기가 고정된 순환형 어텐션은 디코딩 메모리를 문맥 길이와 분리하므로, 긴 문맥 서빙에서 KV 캐시가 차지하는 메모리·대역폭 문제와 [프리필/디코드](../concepts/prefill-and-decode.md) 비대칭을 다른 방식으로 푸는 출발점이 된다. 학습은 병렬, 추론은 순환으로 하는 이중 모드 설계도 이 논문이 명시적으로 제시했다.

## 관련 항목

- [KV 캐시 (KV Cache)](../concepts/kv-cache.md)
- [프리필과 디코드 (Prefill and Decode)](../concepts/prefill-and-decode.md)
- [GPU 메모리 계층 (GPU Memory Hierarchy)](../concepts/gpu-memory-hierarchy.md)
- [AI 인프라 지도 (Overview)](../concepts/ai-infra-overview.md)
- [선형 어텐션 (Linear Attention)](../concepts/linear-attention.md)

## 참고문헌

- Angelos Katharopoulos, Apoorv Vyas, Nikolaos Pappas, François Fleuret (2020). *Transformers are RNNs: Fast Autoregressive Transformers with Linear Attention*. ICML 2020. arXiv:2006.16236 — https://arxiv.org/abs/2006.16236

## 관련 논문

- [Generating Long Sequences with Sparse Transformers](../training/sparse-transformer.md) — self-attention 의 시퀀스 길이 제곱 비용 때문에 긴 시퀀스를 자기회귀로 모델링하기 어려운 문제를, 어텐션을 strided·fixed 희소 패턴으로 인수분해해 O(n√n) 으로 줄이고 재계산·융합 블록 희소 커널·깊은 네트워크용 초기화를 더해 이미지·텍스트·오디오에서 길이 수만 스텝을 수백 층으로 학습한 논문.
