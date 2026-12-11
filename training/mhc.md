---
type: Research Paper
title: "mHC: Manifold-Constrained Hyper-Connections"
description: Hyper-Connections 의 넓힌 잔차 스트림이 대규모 학습에서 항등 사상을 잃어 신호가 폭발하는 문제를, 잔차 혼합 행렬을 Sinkhorn-Knopp 로 이중 확률 다양체에 사영해 해결하고 커널 융합·선택적 재계산·DualPipe 통신 중첩으로 n=4 에서 추가 학습 시간을 6.7% 로 억제한 논문이다.
tags: [ai-infra, residual-connection, hyper-connections, training-stability, kernel-fusion, activation-recomputation, pipeline-parallelism, mixture-of-experts]
authors: [Zhenda Xie, Yixuan Wei, Huanqi Cao, Chenggang Zhao, Chengqi Deng, Jiashi Li, Damai Dai, Huazuo Gao, Jiang Chang, Kuai Yu, Liang Zhao, Shangyan Zhou, Zhean Xu, Zhengyan Zhang, Wangding Zeng, Shengding Hu, Yuqing Wang, Jingyang Yuan, Lean Wang, Wenfeng Liang]
year: 2025
venue: arXiv preprint
must_read: false
arxiv: "2512.24880"
resource: https://arxiv.org/abs/2512.24880
source_pdf: sources/pdf/mhc.pdf
source_sha256: d849f4709ed29bfb2751f51e24dc836403f31271d1764dddfba0768d326a75d9
generated_by: Claude Code (scheduled inbox ingest)
timestamp: "2026-12-11"
---

# mHC: Manifold-Constrained Hyper-Connections

> 📄 원문: [PDF](../sources/pdf/mhc.pdf) · [arXiv:2512.24880](https://arxiv.org/abs/2512.24880) · 게재처: arXiv preprint · Claude 자동 작성 노트 — 수치·주장은 원문으로 확인

> 게재처 근거: “arXiv:2512.24880v2 [cs.CL] 5 Jan 2026”

**한 줄 요약:** Hyper-Connections 의 넓힌 잔차 스트림이 대규모 학습에서 항등 사상을 잃어 신호가 폭발하는 문제를, 잔차 혼합 행렬을 Sinkhorn-Knopp 로 이중 확률 다양체에 사영해 해결하고 커널 융합·선택적 재계산·DualPipe 통신 중첩으로 n=4 에서 추가 학습 시간을 6.7% 로 억제한 논문이다.

## 문제

ResNet 이후 잔차 연결 x_{l+1} = x_l + F(x_l) 은 형태가 거의 바뀌지 않았고, 그 안정성은 얕은 층의 신호가 깊은 층으로 그대로 전달되는 **항등 사상(identity mapping)** 성질에서 나온다. Hyper-Connections(HC)는 잔차 스트림 폭을 n 배(예: n=4)로 넓히고 학습 가능한 세 사상을 도입했다. 스트림 안을 섞는 H_res(n×n), nC 차원 스트림을 C 차원 층 입력으로 모으는 H_pre, 층 출력을 스트림에 되돌리는 H_post 다([하이퍼 커넥션](../concepts/hyper-connections.md)). n 이 C 보다 훨씬 작아 층당 FLOPs 는 거의 늘지 않는다. 사전 실험(표 1)에서 이득의 대부분은 H_res 에서 나왔다(기준 대비 절대 손실 격차: H_res 만 −0.022, 세 사상 모두 −0.027).

그러나 규모를 키우면 두 문제가 드러난다. (1) **수치 불안정**: 여러 층에 걸친 합성 사상 ∏H_res 가 제약이 없어 항등 사상에서 벗어나고, 순전파 신호와 역전파 그래디언트가 폭발·소멸한다. 27B 모델에서 HC 는 약 12k 스텝 부근에서 손실이 급등했고 이는 그래디언트 노름 불안정과 강하게 상관됐으며, 합성 사상의 Amax Gain Magnitude(행 절대합·열 절대합의 최대값)는 최대 3000 에 달했다. (2) **시스템 오버헤드**: pre-norm Transformer 기준 토큰당 잔차 유지 I/O 가 표준 잔차의 읽기 2C·쓰기 C 에서 HC 는 읽기 (5n+1)C+n²+2n, 쓰기 (3n+1)C+n²+2n 으로 n 에 거의 비례해 늘어난다(이른바 memory wall, [GPU 메모리 계층](../concepts/gpu-memory-hierarchy.md)). 세 사상의 중간 활성화도 역전파용으로 저장해야 해 GPU 메모리가 크게 늘고, [파이프라인 병렬](../concepts/pipeline-parallelism.md)에서는 단계 간 통신량이 n 배가 되어 버블이 커진다.

## 방법

**다양체 제약.** mHC 는 H_res 를 **이중 확률 행렬**(성분이 음이 아니고 행·열 합이 모두 1)의 다양체, 즉 Birkhoff polytope 위로 사영한다. 이 선택은 세 가지 성질을 준다. 스펙트럴 노름이 1 이하라 비팽창적이고, 이중 확률 행렬끼리의 곱도 이중 확률이라 임의 깊이의 합성 사상이 안정적이며, 순열 행렬들의 볼록 결합으로 해석돼 특징 평균을 보존하면서 스트림 간 정보를 섞는다. n=1 이면 스칼라 1 로 퇴화해 원래 항등 사상이 된다. H_pre·H_post 에도 비음수 제약을 걸어 양·음 계수 조합에 의한 신호 상쇄를 막는다.

**매개화.** 입력 은닉 행렬을 1×nC 벡터로 펼쳐 RMSNorm 한 뒤 선형 사영(동적)과 편향(정적)으로 사상 후보를 만들고, H_pre = σ(·), H_post = 2σ(·), H_res = Sinkhorn-Knopp(·) 로 최종 사상을 얻는다. Sinkhorn-Knopp 는 지수 함수로 양수화한 뒤 행·열 정규화를 번갈아 반복하며, 실험에서는 t_max = 20 회로 근사한다.

**인프라 설계(n=4).** ① [커널 융합](../concepts/kernel-fusion.md): 고차원 nC 벡터에 대한 RMSNorm 이 지연이 커서 노름 나눗셈을 행렬곱 뒤로 재배치한다(수학적으로 동치). 계수 계산은 전용 커널 세 개로 묶는다 — 입력에 대한 두 번의 스캔을 행렬곱 유닛으로 합친 커널(역전파의 두 행렬곱도 한 커널), 작은 계수 연산들을 합친 커널, Sinkhorn 반복 전체를 한 커널에서 돌리고 역전파 때 중간값을 온칩에서 재계산하는 커스텀 backward 커널이다. [혼합 정밀도](../concepts/mixed-precision-training.md)로 사영 가중치는 tfloat32, 입력은 bfloat16, 계수는 float32 를 쓴다. 사상 적용은 F_pre 커널과, H_post·H_res 적용을 잔차 병합과 합친 F_post,res 커널로 나눠 이 커널의 읽기를 (3n+1)C 에서 (n+1)C 로, 쓰기를 3nC 에서 nC 로 줄인다. 대부분의 커널은 TileLang 으로 구현했다. ② [재계산](../concepts/activation-checkpointing.md): 순전파 뒤 mHC 커널의 중간 활성화를 버리고, 역전파에서 무거운 층 함수 F 없이 mHC 커널만 다시 실행한다. L_r 개 연속 층 블록마다 첫 층 입력(nC)만 저장하면 되며, 상주 메모리 nC×⌈L/L_r⌉ 과 일시 메모리 (n+2)C×L_r 의 합을 최소화하는 L_r* ≈ √(nL/(n+2)) 를 도출했다. 재계산 블록은 파이프라인 단계 경계를 넘을 수 없고 최적값이 대개 단계당 층 수와 비슷해서, 재계산 경계를 파이프라인 단계와 맞춘다. ③ DualPipe 확장: n-스트림 잔차로 늘어난 단계 간 통신 지연과 경계의 재계산 비용을 숨기기 위해, MLP 층의 F_post,res 커널을 별도 고우선순위 연산 스트림에서 실행해 통신 스트림을 막지 않게 하고, 어텐션 층에서는 오래 도는 persistent 커널을 쓰지 않아 선점이 가능하게 한다. 각 단계의 초기 활성화가 로컬에 캐시돼 있으므로 재계산은 파이프라인 통신 의존성과 분리된다.

## 핵심 기여

- HC 불안정의 원인을 합성 잔차 사상의 항등성 붕괴로 규명하고, 이를 정량화하는 Amax Gain Magnitude 지표와 잔차 스트림 확장의 토큰당 메모리 I/O 분석을 제시.
- H_res 를 Sinkhorn-Knopp 로 이중 확률 다양체에 사영해 항등 사상의 보존 성질을 되살리는 일반 프레임워크 mHC.
- 잔차 스트림 확장의 메모리 I/O·활성화 메모리·파이프라인 통신 오버헤드를 커널 융합·선택적 재계산·DualPipe 중첩으로 흡수해, n=4 에서 추가 학습 시간 6.7% 로 대규모 학습에 적용.

## 결과

실험은 DeepSeek-V3 에서 영감을 받은 MoE 모델(MLA, 시퀀스 길이 4096)의 언어 모델 사전학습이며, HC·mHC 의 n 은 4 다. 주 실험인 27B 모델(총 27.0B, 활성 4.14B, 30층, 라우팅 전문가 72개)은 배치 1280, 50,000 스텝, 262B 토큰으로 학습했다.

**안정성.** mHC 는 HC 의 손실 급등 없이 기준선 대비 최종 학습 손실을 0.021 낮췄고, 그래디언트 노름도 기준선과 비슷한 안정된 형태를 유지했다. 27B 모델에서 합성 사상의 최대 이득은 약 1.6 으로, HC 의 약 3000 대비 세 자릿수 줄었다. Sinkhorn 20회 근사 때문에 단일 층의 backward gradient gain 은 1 에서 약간 벗어난다.

**다운스트림(27B, 기준선/HC/mHC).** BBH 43.8/48.9/51.0, DROP 47.0/51.6/53.9, GSM8K 46.7/53.2/53.8, HellaSwag 73.7/74.3/74.7, MMLU 59.0/63.0/63.4, PIQA 78.5/79.9/80.5, TriviaQA 54.3/56.3/57.6 으로 대부분 mHC 가 가장 높고, MATH 는 HC 26.4 가 mHC 26.0 보다 높다. HC 대비 BBH 2.1%, DROP 2.3% 개선이다.

**스케일링.** 3B·9B·27B 의 compute-optimal 설정에서 기준선 대비 이점이 큰 연산 예산에서도 소폭만 줄며 유지됐고, 1.05T 토큰으로 학습한 3B 모델의 토큰 스케일링 곡선에서도 이점이 지속됐다.

**오버헤드.** 저자들의 사내 대규모 학습에서 n=4 일 때 추가 시간 오버헤드는 6.7% 다.

## 한계와 시사점

이중 확률 제약은 Sinkhorn 반복 횟수로 정확도와 비용을 맞바꾸는 근사이며, 실험은 n=4 한 가지 확장률과 27B 이하 MoE 모델의 사전학습 손실·베이스 모델 벤치마크에 한정된다. 6.7% 오버헤드는 TileLang 커스텀 커널, 선택적 재계산, DualPipe 스케줄 수정을 모두 갖춘 상태의 값이어서 일반 학습 프레임워크에서도 같은 비용이 나온다는 보장은 없고, 사내 대규모 학습 결과는 세부 수치 없이 언급만 된다. 저자들은 다른 기하 제약(다양체)으로 가소성과 안정성의 균형을 탐색하는 것을 향후 과제로 든다.

인프라 관점의 교훈은 FLOPs 가 거의 늘지 않는 구조 변경이라도 잔차 스트림처럼 모든 층을 관통하는 텐서를 넓히면 메모리 대역폭·활성화 메모리·파이프라인 통신이 n 배로 커져 실제 병목이 된다는 점이다. 구조 설계(제약으로 안정성 확보)와 시스템 설계(융합·재계산·통신 중첩)를 함께 해야 "잔차 스트림 폭"을 모델 FLOPs·데이터 규모와 나란한 새 스케일링 축으로 쓸 수 있다. 잔차 경로에 게이트를 다는 [Qwen3.8-Next](qwen3-8-next.md) 의 게이트 잔차와 함께, 거시 구조(macro-design)가 대규모 학습 안정성을 조절하는 수단이 되고 있음을 보여 준다.

## 관련 항목

- [커널 융합 (Kernel Fusion)](../concepts/kernel-fusion.md)
- [활성화 재계산 (Activation Checkpointing)](../concepts/activation-checkpointing.md)
- [파이프라인 병렬 (Pipeline Parallelism)](../concepts/pipeline-parallelism.md)
- [혼합 정밀도 학습 (Mixed-Precision Training)](../concepts/mixed-precision-training.md)
- [GPU 메모리 계층 (GPU Memory Hierarchy)](../concepts/gpu-memory-hierarchy.md)
- [전문가 혼합 (Mixture-of-Experts)](../concepts/mixture-of-experts.md)
- [On the Design of Qwen3.8-Next Architecture: Evaluation, Efficiency, and Training Stability](qwen3-8-next.md)
- [하이퍼 커넥션 (Hyper-Connections)](../concepts/hyper-connections.md)

## 참고문헌

- Zhenda Xie, Yixuan Wei, Huanqi Cao, Chenggang Zhao, Chengqi Deng, Jiashi Li et al. (2025). *mHC: Manifold-Constrained Hyper-Connections*. arXiv preprint. arXiv:2512.24880 — https://arxiv.org/abs/2512.24880
