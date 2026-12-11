---
type: Research Paper
title: "On the Design of Qwen3.8-Next Architecture: Evaluation, Efficiency, and Training Stability"
description: 125B-A6B MoE 인 Qwen3.8-Flash-Next 를 GDN 하이브리드 어텐션·압축 인덱서 희소 어텐션(QSA)·게이트 잔차(GR)·n-gram 임베딩과 Muon 옵티마이저로 설계하고, 손실·단계별 비용·하이퍼파라미터·학습 안정성을 함께 평가해 이전 397B-A17B 플래그십 수준의 품질을 약 1/9 학습 FLOPs 로 얻은 아키텍처 보고서.
tags: [ai-infra, hybrid-attention, gated-deltanet, sparse-attention, muon-optimizer, training-stability, hyperparameter-scaling, ngram-embedding]
authors: [Zihan Qiu, Zekun Wang, Xiao Li, Yanpeng Li, Yang Xu, Yixuan Wang, Huaqing Zhang, Rui Men, Bo Zheng, Dayiheng Liu, Bochao Mao, Chengruidong Zhang, Fan Zhou, Hao Luo, Haofeng Huang, Haoran Lian, Haoyan Huang, Hongqing Chen, Jianwei Zhang, Jing Xu]
year: 2026
venue: arXiv preprint
must_read: false
arxiv: "2608.30320"
resource: https://arxiv.org/abs/2608.30320
source_pdf: sources/pdf/qwen3-8-next.pdf
source_sha256: 17db868acaa0b86caaf89cd9516e0a92f79d7e161431e5e274b70a3123d60ef7
generated_by: Claude Code (scheduled inbox ingest)
timestamp: "2026-12-11"
---

# On the Design of Qwen3.8-Next Architecture: Evaluation, Efficiency, and Training Stability

> 📄 원문: [PDF](../sources/pdf/qwen3-8-next.pdf) · [arXiv:2608.30320](https://arxiv.org/abs/2608.30320) · 게재처: arXiv preprint · Claude 자동 작성 노트 — 수치·주장은 원문으로 확인

> 게재처 근거: “arXiv:2608.30320v1 [cs.CL] 31 Aug 2026”

**한 줄 요약:** 125B-A6B MoE 인 Qwen3.8-Flash-Next 를 GDN 하이브리드 어텐션·압축 인덱서 희소 어텐션(QSA)·게이트 잔차(GR)·n-gram 임베딩과 Muon 옵티마이저로 설계하고, 손실·단계별 비용·하이퍼파라미터·학습 안정성을 함께 평가해 이전 397B-A17B 플래그십 수준의 품질을 약 1/9 학습 FLOPs 로 얻은 아키텍처 보고서.

## 문제

Qwen 팀의 목표는 이전 세대 플래그십(397B-A17B)의 품질을 훨씬 적은 연산 예산으로 유지하는 것이다. 아키텍처 변경 하나는 세 가지에 동시에 영향을 준다. 다운스트림 성능, 학습·서빙 비용, 그리고 최적 하이퍼파라미터와 대규모 학습 안정성이다. 손실과 벤치마크가 늘 함께 움직이지는 않고, 사전학습 지표로는 드러나지 않다가 사후학습 뒤에 나타나는 문제도 있다. 그래서 이 보고서는 모든 후보 변경을 (1) 손실과 다운스트림 벤치마크, (2) 학습·prefill·decode 단계별 비용, (3) 최적 하이퍼파라미터와 학습 안정성이라는 세 축으로 함께 평가해 Qwen3.8-Flash-Next 를 설계한다.

## 방법

Qwen3.8-Flash-Next 는 총 125B·토큰당 활성 6B 파라미터의 희소 MoE 이며, 가속기 밖에 두는 n-gram 임베딩 파라미터 51B 가 따로 있다. 네 가지 구성요소가 각각 다른 병목을 맡는다.

- **[하이브리드 어텐션](../concepts/hybrid-attention.md)**: 네 레이어마다 Gated DeltaNet(GDN) 3개와 전역 어텐션 1개를 둔다. GDN 은 감쇠 게이트 α_t 와 쓰기 게이트 β_t 를 쓰는 gated delta rule 로 접두부를 고정 크기 상태에 압축하고, 원 논문의 SiLU 대신 시그모이드 출력 게이트를 쓴다. 전역 어텐션 레이어에는 RoPE 를 유지한다. NoPE 변형은 사전학습에서는 차이가 없었지만 사후학습 뒤 끝없이 생성하는 비율이 크게 높았다. GDN 커널은 TileLang 기반 FlashQLA 로 구현했다.
- **Qwen Sparse Attention(QSA)**: 지속 사전학습(CPT) 단계에서 전역 어텐션 레이어를 [희소 어텐션](../concepts/sparse-attention.md)으로 바꾼다. MQA 형태의 경량 인덱서(쿼리 헤드 4, 키 헤드 1)가 키를 r 토큰 블록으로 평균 풀링해 압축하고, ReLU 점수로 top-K_B 블록을 고른다. 인덱서 비용은 O(n²)에서 O(n²/r)로 준다. 학습은 두 단계다. Stage 1 은 인덱서만 dense 어텐션 분포에 KL 로 증류한다(1,000 스텝, 약 2B 토큰). Stage 2 는 백본과 인덱서를 함께 희소 학습한다(8,000 스텝, 약 200B 토큰, 256K 길이). 설정은 K = 2048, r = 4 이며, MTP 모듈은 추측 디코딩 단계들 사이에서 top-k 인덱스를 재사용한다.
- **Gated Residual(GR)**: 잔차 스트림을 n_r = 4 개 브랜치로 넓히고(Hyper-Connections·mHC 계열), 브랜치별 RMSNorm 뒤 원소별 시그모이드 게이트로 읽는다. 쓰기는 브랜치당 스칼라 하나로 하고, 브랜치 간 혼합 행렬 H_res 는 없앴다. 이 게이트는 GatedNorm 과 같은 형태다.
- **N-gram 임베딩 레이어**: 레이어 2 에 단일 n-gram 임베딩(멀티헤드 해싱)을 둔다. 테이블은 호스트 메모리에서 프리페치하므로 토큰당 FLOPs 증가가 거의 없다.

최적화는 Muon 을 쓴다. Newton–Schulz 8 스텝에 Polar Express 계수를 적용하고, qkv·SwiGLU fc1·GDN 입력처럼 합쳐 저장된 파라미터는 연산자 단위로 쪼갠 뒤 직교화한다. 임베딩·출력 헤드·MoE 라우터·GR 저랭크 투영은 AdamW 로 둔다. [Megatron-LM](../tools/megatron-lm.md)의 TP/DP 샤딩과 Muon 의 행렬 단위 연산이 충돌하는 문제는 Canzona(NS FLOPs 기반 정적 분할 + 비동기 재구성)로 풀었다. 잘게 쪼개진 커널들로 생기는 실행 오버헤드는 옵티마이저 스텝 전체를 CUDA graph 로 캡처해 없앴다. 하이퍼파라미터 스케일링 법칙도 새 아키텍처·옵티마이저에 맞춰 다시 맞췄다.

## 핵심 기여

- 손실·벤치마크, 단계별 비용, 하이퍼파라미터·안정성을 한 설계 문제로 묶어 평가하는 절차. 손실과 벤치마크가 어긋난 사례(n-gram 어휘 확장, 데이터 의존 잔차, 희소 쓰기, NoPE)를 명시적으로 기록했다.
- 블록 압축 인덱서로 인덱서 비용 자체를 줄인 QSA. 레이어 간 인덱스 공유(IndexShare)보다 하이브리드 구조에 잘 맞는다.
- 읽기 쪽에 표현력을 집중하고 H_res 를 없앤 GR. 잔차 상태는 FP8 로 저장할 수 있다.
- Muon 과 GR 이 최적 학습률·배치 크기를 위로 옮기고, 배치 크기 warmup 이 불필요하며, 스트레스 테스트에서 안정성 여유를 크게 늘린다는 실증.

## 결과

- **최종 모델(표 11)**: 14개 사전학습 벤치마크에서 Qwen3.7-Plus-Base(397B-A17B)를 8개에서 앞서고(예: MMLU-Pro 73.23 vs 70.90, SuperGPQA 51.36 vs 48.42), 나머지는 최대 2.6점 뒤진다(MultiPL-E 79.09 vs 81.68). 활성 파라미터 약 1/3, 학습 토큰 1/3, 학습 FLOPs 약 1/9 수준이다. Qwen3.8-27B-Base 보다는 14개 모두 높다.
- **GDN 하이브리드(표 1, 28 레이어 25B-A3B)**: 9개 벤치마크 평균이 full attention 49.87, SWA 하이브리드 51.15, GDN 하이브리드 53.81 이다. FlashQLA 는 FLA Triton 커널 대비 순전파 2–3×, 역전파 약 2× 빠르다.
- **QSA(표 2–4, 그림 6)**: 단문맥 평균 75.9 → 76.8. MRCR 512K 30.66 → 40.53, 1M 20.71 → 26.44, RULER 512K–1M 90.08 → 93.00. MTP 평균 수락 길이는 4.06 → 4.07 로 사실상 같다. 1M 문맥 커널 수준에서 FlashInfer paged GQA 대비 prefill 7.6×(16K 청크, BS=1), decode 4.9×(BS=4, MTP 3단계) 빠르다.
- **GR(표 5, 25B-A3B, 560B 토큰)**: 평균 정확도는 pre-norm 50.91, mHC(static) 52.49, mHC(dynamic) 54.47, GR 54.66 이고 손실은 각각 1.617, 1.596, 1.594, 1.590 이다. 데이터 의존성은 손실을 0.002 만 줄였지만 벤치마크는 1.98점 올렸다. 28 레이어에서 GR 손실(1.762)은 Full Attention Residual 과 같다.
- **하이퍼파라미터**: 20 레이어 10.8B-A0.89B MoE·4T 토큰에서 새 예측 배치 25.2M 의 손실은 1.5702 로, 이전 레시피(12.6M) 1.5774 보다 낮다. 6.3M 부터 늘리는 배치 warmup 은 더 낫지 않았고 옵티마이저 스텝이 18.8% 더 들었다. 48 레이어 156B-A7B·419B 토큰에서는 예측 최적점의 평균 정확도가 60.55 로, 이전 레시피 56.41 보다 높다.
- **안정성(28 레이어 25B-A3B, 고정 학습률)**: 최적 학습률의 2× 에서 AdamW 기준선은 1만 스텝당 4.3회, Muon 은 0.2회 스파이크가 났다. 4× 에서는 AdamW 가 1만 스텝당 183회 스파이크를 내고 19,932 스텝 중 213 스텝에서 클리핑 임계값을 넘었다. Muon 두 실행은 임계값을 한 번도 넘지 않았고 Muon+GR 은 손실 스파이크가 0회였다. 실제 학습률로 돌린 첫 276B 토큰에서는 Muon 기준선 대비 GR 이 손실을 0.026, 전체 레시피가 추가로 0.032 낮췄다.

## 한계와 시사점

- 사후학습 뒤에야 드러나는 문제가 있다. 상위 2개 브랜치만 읽는 희소 쓰기는 사전학습 지표가 거의 같았지만 사후학습 뒤 품질이 떨어졌고, NoPE 는 끝없는 생성 문제를 냈다. 저자들은 사후학습 순위를 예측하는 값싼 중간 규모 프로브가 없다는 것을 가장 큰 병목으로 꼽는다.
- n-gram 어휘를 20V 에서 200V 로 늘리면 손실은 1.553 에서 1.526 으로 단조 감소했지만 다운스트림 정확도는 포화되었다. 고정 예산에서는 MoE 전문가와 맞바꾸는 이득이 분명하지 않았다.
- 비교 대상은 대부분 자사 이전 세대(Qwen3.5/3.7)이고, 벤치마크는 실행당 1회 평가라 상위 설정 간 작은 차이는 잡음 범위일 수 있다고 저자들이 밝힌다.
- 시사점: 디코드는 메모리 트래픽이 지배하므로 GDN 고정 상태, H_res 제거, FP8 잔차처럼 읽는 바이트를 줄이는 선택이 일관되게 쓰였다. [KV 캐시](../concepts/kv-cache.md)와 [프리필과 디코드](../concepts/prefill-and-decode.md)를 단계별로 따로 계산하는 비용 회계가 설계를 이끈 사례다. GR 의 게이트가 활성화 이상치를 억제해 qk-clip 같은 명시적 클리핑 없이 학습을 안정화한다는 결과는 [혼합 정밀도 학습](../concepts/mixed-precision-training.md)과 저정밀 잔차 저장에도 유리하다.

## 관련 항목

- [Megatron-LM](../tools/megatron-lm.md)
- [추측 디코딩 (Speculative Decoding)](../concepts/speculative-decoding.md)
- [프리필과 디코드 (Prefill and Decode)](../concepts/prefill-and-decode.md)
- [KV 캐시 (KV Cache)](../concepts/kv-cache.md)
- [혼합 정밀도 학습 (Mixed-Precision Training)](../concepts/mixed-precision-training.md)
- [샤딩 데이터 병렬 — ZeRO·FSDP (Sharded Data Parallelism)](../concepts/sharded-data-parallelism.md)
- [텐서 병렬 (Tensor Parallelism)](../concepts/tensor-parallelism.md)
- [희소 어텐션 (Sparse Attention)](../concepts/sparse-attention.md)
- [하이브리드 어텐션 (Hybrid Attention)](../concepts/hybrid-attention.md)

## 참고문헌

- Zihan Qiu, Zekun Wang, Xiao Li, Yanpeng Li, Yang Xu, Yixuan Wang et al. (2026). *On the Design of Qwen3.8-Next Architecture: Evaluation, Efficiency, and Training Stability*. arXiv preprint. arXiv:2608.30320 — https://arxiv.org/abs/2608.30320

## 관련 논문

- [Outrageously Large Neural Networks: The Sparsely-Gated Mixture-of-Experts Layer](sparsely-gated-moe.md) — 모델 용량을 늘리면 연산이 비례해 늘어나는 문제를, 게이팅 네트워크가 예제마다 수천 개 FFN 전문가 중 소수만 고르는 Sparsely-Gated MoE 층과 noisy top-k 게이팅·부하 균형 손실·데이터/전문가 병렬 혼합 학습으로 해결해 최대 1370억 파라미터 MoE 로 언어 모델링·번역 성능을 낮은 연산으로 끌어올린 논문.
- [mHC: Manifold-Constrained Hyper-Connections](mhc.md) — Hyper-Connections 의 넓힌 잔차 스트림이 대규모 학습에서 항등 사상을 잃어 신호가 폭발하는 문제를, 잔차 혼합 행렬을 Sinkhorn-Knopp 로 이중 확률 다양체에 사영해 해결하고 커널 융합·선택적 재계산·DualPipe 통신 중첩으로 n=4 에서 추가 학습 시간을 6.7% 로 억제한 논문이다.
