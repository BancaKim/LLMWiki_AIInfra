---
type: Research Paper
title: Generating Long Sequences with Sparse Transformers
description: self-attention 의 시퀀스 길이 제곱 비용 때문에 긴 시퀀스를 자기회귀로 모델링하기 어려운 문제를, 어텐션을 strided·fixed 희소 패턴으로 인수분해해 O(n√n) 으로 줄이고 재계산·융합 블록 희소 커널·깊은 네트워크용 초기화를 더해 이미지·텍스트·오디오에서 길이 수만 스텝을 수백 층으로 학습한 논문.
tags: [ai-infra, sparse-attention, long-context, efficient-attention, activation-recomputation, gpu-kernels, autoregressive-modeling]
authors: [Rewon Child, Scott Gray, Alec Radford, Ilya Sutskever]
year: 2019
venue: arXiv preprint
must_read: false
arxiv: "1904.10509"
resource: https://arxiv.org/abs/1904.10509
source_pdf: sources/pdf/sparse-transformer.pdf
source_sha256: 5b6a655a493557f38d2a40fc6ed4f88f0f111ee32197cebddceb4f4fdd10b415
generated_by: Claude Code (scheduled inbox ingest)
timestamp: "2026-12-11"
---

# Generating Long Sequences with Sparse Transformers

> 📄 원문: [PDF](../sources/pdf/sparse-transformer.pdf) · [arXiv:1904.10509](https://arxiv.org/abs/1904.10509) · 게재처: arXiv preprint · Claude 자동 작성 노트 — 수치·주장은 원문으로 확인

> 게재처 근거: “arXiv:1904.10509v1 [cs.LG] 23 Apr 2019”

**한 줄 요약:** self-attention 의 시퀀스 길이 제곱 비용 때문에 긴 시퀀스를 자기회귀로 모델링하기 어려운 문제를, 어텐션을 strided·fixed 희소 패턴으로 인수분해해 O(n√n) 으로 줄이고 재계산·융합 블록 희소 커널·깊은 네트워크용 초기화를 더해 이미지·텍스트·오디오에서 길이 수만 스텝을 수백 층으로 학습한 논문.

## 문제

Transformer 의 self-attention 은 각 층이 전역 수용 영역을 가져 임의 거리의 의존성을 일정한 층 수 안에서 모델링할 수 있지만, 시간과 메모리가 시퀀스 길이에 대해 제곱으로 늘어난다. 그래서 이미지·오디오·원시 바이트 텍스트처럼 수만 스텝이 넘는 시퀀스를 자기회귀로 직접 모델링하기 어렵다. CNN 기반 모델(WaveNet 등)은 깊이를 늘리거나 dilated convolution 으로 수용 영역을 넓혀야 한다. 또 층이 수백 개인 깊은 Transformer 는 학습이 불안정하고, 긴 시퀀스에서는 층당 어텐션 행렬의 활성화 메모리가 학습을 가로막는다.

저자들은 먼저 CIFAR-10 에서 완전 어텐션으로 학습한 128층 네트워크의 어텐션 패턴을 시각화했다(그림 2). 앞쪽 층은 합성곱과 비슷한 국소 패턴을, 19–20층은 행·열 어텐션으로 나뉜 패턴을 보였고, 64–128층의 전형적인 층은 특정 입력에서만 드물게 활성화되는 높은 희소성을 보였다. 대부분의 층이 희소한 패턴을 학습한다는 관찰이 출발점이다.

## 방법

**인수분해 self-attention**: 완전 어텐션은 위치 i 가 이전 모든 위치 j ≤ i 를 보게 한다. 이 논문은 이를 p 개의 어텐션 헤드로 나누고, 각 헤드가 크기가 대략 n 의 p제곱근에 비례하는 부분 집합만 보게 한다. 대신 임의의 입력 위치에서 출력 위치까지 길이 p+1 이하의 경로가 존재하도록 조건을 건다. 이렇게 하면 신호가 상수 단계 안에 전역으로 전파되면서 총 비용이 O(n·n^(1/p)) 로 줄어든다. 실험은 p = 2 인 두 패턴을 쓴다.

- **strided 어텐션**: 한 헤드는 직전 l 개 위치를, 다른 헤드는 l 칸 간격의 위치를 본다(l 은 √n 근처). 이미지처럼 데이터가 stride 에 맞는 구조를 가질 때 적합하다.
- **fixed 어텐션**: 한 헤드는 같은 블록(길이 l) 안을 보고, 다른 헤드는 각 블록 끝의 c 개 "요약" 위치를 본다. 텍스트처럼 주기 구조가 없는 데이터에 쓴다. l ∈ {128, 256} 에서 c ∈ {8, 16, 32} 가 잘 동작했지만 strided 대비 연산이 c 배 늘어난다.

이 패턴을 층마다 번갈아 쓰거나(interleave), 한 헤드가 두 패턴의 합집합을 보게 하거나(merged), 여러 헤드에 나눠 병렬 계산하는 세 방식으로 아키텍처에 넣었다.

**깊은 네트워크 학습**: pre-activation 잔차 블록과 LayerNorm, GELU 를 쓰고, 출력 쪽 가중치 초기화를 1/√(2N) 로 스케일해 층 수 N 이 바뀌어도 잔차 블록 규모가 일정하게 유지되게 했다. 이미지에는 행·열·채널 위치 임베딩을, 텍스트·오디오에는 인수분해 어텐션의 2차원 위치 임베딩을 더했다.

**메모리와 커널**: 역전파 때 어텐션·FFN 블록을 다시 계산하는 [활성화 재계산](../concepts/activation-checkpointing.md)으로 메모리를 줄였다(드롭아웃은 잔차 합에만 적용). Q·K·V 에서 블록을 잘라 계산하는 블록 희소 어텐션 GPU 커널을 구현했다. softmax 를 한 커널로 융합하고 레지스터로 입력 재적재를 없앴으며, 어텐션 행렬의 위쪽 삼각형은 아예 계산하지 않아 연산 수를 절반으로 줄였다. 가중치는 FP32 로 두고 활성화·그래디언트는 FP16 으로 계산하는 [혼합 정밀도 학습](../concepts/mixed-precision-training.md)과 동적 loss scaling 을 쓰고, 샘플링 때는 쿼리·키 곱의 오버플로를 막기 위해 FP32 로 캐스팅했다.

## 핵심 기여

- 완전 연결성을 유지하면서 비용을 O(n√n) 으로 줄이는 인수분해 [희소 어텐션](../concepts/sparse-attention.md) 패턴(strided·fixed)을 제시했다.
- 수백 층 Transformer 를 학습하기 위한 잔차 구조·초기화, 어텐션 가중치 재계산, 융합 블록 희소 커널을 함께 설계했다.
- 같은 아키텍처로 이미지·텍스트·원시 오디오를 모델링해 길이 수만, 원리상 100만 이상의 시퀀스에 self-attention 을 적용할 수 있음을 보였다.

## 결과

학습은 기본적으로 V100 8장, Adam(5000 반복 선형 warmup, 그래디언트 클리핑 1.0, weight decay 0.01, 코사인 감쇠)으로 했다. 지표는 bits per byte(이미지는 bits per dim)다.

- **CIFAR-10**(길이 3072, strided, 128층, 2헤드, d = 256, 59M): 2.80 bits/dim 으로 이전 최고치 2.85(PixelSNAIL)를 넘었다.
- **Enwik8**(문맥 12,288, fixed, 30층, 8헤드, d = 512, 95M): 0.99 bits/byte. 비슷한 크기의 Transformer-XL 88M(1.03)을 넘었고, 파라미터가 두 배 이상인 Transformer-XL 277M 의 0.99 와 같았다. 평가 시 최소 문맥 길이를 6,144 에서 12,160 으로 늘리면 0.9952 → 0.9908 로 단조 개선되어 장거리 의존성을 실제로 쓴다는 근거가 됐다.
- **밀집 대비 비교**(표 2): Enwik8 에서 밀집 어텐션 1.00(반복당 1.31초), fixed 0.99(0.55초), strided 1.13(0.35초). CIFAR-10 에서 밀집 2.82(0.54초), fixed 2.85(0.47초), strided 2.80(0.38초). 희소 패턴이 더 빠르면서 같거나 낮은 손실로 수렴했다.
- **ImageNet 64×64**(strided, 48층, 16헤드, d = 512, 152M, V100 64장으로 7일): 3.44 bits/dim 으로 이전 3.52 를 넘었다. 다중 스케일 구조 없이 픽셀에서 바로 장거리 구조를 학습했다.
- **클래식 음악 원시 오디오**(μ-law, 12kHz, 16GB V100 한 장에 모델 병렬 없이 맞춘 최대 모델): 길이 65,536 에서 152M·1.97, 262,144 에서 25M·2.17, 1,048,576 에서 3M·2.99 bits/byte.
- 재계산만으로도 길이 16,384 에서 수백 층의 밀집 어텐션 네트워크를 학습할 수 있었다.

## 한계와 시사점

패턴이 미리 정해져 있어, 그림 2 에서 관찰된 전역 패턴이나 데이터 의존적 희소성은 그대로 표현할 수 없다. strided 패턴은 주기 구조가 없는 텍스트에서 실패했고(Enwik8 1.13), fixed 패턴은 요약 위치 수 c 만큼 연산이 늘어난다. 오디오에서는 시퀀스 길이를 4배 늘릴 때 모델 용량을 약 8배 줄여야 했고, 길이가 길어질수록 샘플 품질이 빠르게 떨어졌다. 오디오 데이터 처리 세부를 알 수 없어 다른 연구와 직접 비교하지 못했다. 밀집과의 비교도 두 데이터셋에 한정된다.

시스템 관점에서는 고정 블록 희소 패턴과 이를 위한 융합 커널, 재계산, 혼합 정밀도를 묶어 "긴 문맥 어텐션 = 패턴 + 커널" 공동 설계를 보여 준 초기 사례다. 이후의 학습 기반 인덱서로 블록을 고르는 [MiniMax Sparse Attention](../inference/minimax-sparse-attention.md) 같은 블록 희소 어텐션, 그리고 커널 내적으로 비용 자체를 선형화하는 [선형 어텐션](../concepts/linear-attention.md)·[Linear Transformer](../inference/linear-transformer.md) 와 대비해 읽으면 장문맥 어텐션 설계 공간이 잘 보인다.

## 관련 항목

- [희소 어텐션 (Sparse Attention)](../concepts/sparse-attention.md)
- [활성화 재계산 (Activation Checkpointing)](../concepts/activation-checkpointing.md)
- [혼합 정밀도 학습 (Mixed-Precision Training)](../concepts/mixed-precision-training.md)
- [커널 융합 (Kernel Fusion)](../concepts/kernel-fusion.md)
- [선형 어텐션 (Linear Attention)](../concepts/linear-attention.md)
- [Transformers are RNNs: Fast Autoregressive Transformers with Linear Attention](../inference/linear-transformer.md)
- [MiniMax Sparse Attention](../inference/minimax-sparse-attention.md)

## 참고문헌

- Rewon Child, Scott Gray, Alec Radford, Ilya Sutskever (2019). *Generating Long Sequences with Sparse Transformers*. arXiv preprint. arXiv:1904.10509 — https://arxiv.org/abs/1904.10509
