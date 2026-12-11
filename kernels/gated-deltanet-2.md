---
type: Research Paper
title: "Gated DeltaNet-2: Decoupling Erase and Write in Linear Attention"
description: 선형 어텐션의 델타 규칙에서 하나의 스칼라 게이트가 지우기와 쓰기를 함께 결정하던 제약을, 키 쪽 채널별 지우기 게이트와 값 쪽 채널별 쓰기 게이트로 분리하고 청크 단위 WY 알고리즘·게이트 인지 역전파 Triton 커널로 효율적 학습을 유지해 장문 검색 성능을 높인 순환 어텐션 레이어.
tags: [ai-infra, linear-attention, delta-rule, recurrent-model, chunkwise-algorithm, triton-kernels, long-context, hybrid-architecture]
authors: [Ali Hatamizadeh, Yejin Choi, Jan Kautz]
year: 2026
venue: NeurIPS 2026
venue_tier: top-tier
must_read: true
arxiv: "2605.22791"
resource: https://arxiv.org/abs/2605.22791
source_pdf: sources/pdf/gated-deltanet-2.pdf
source_sha256: ab7a5947c6de4f5b8c2ae90914c91ee1d20ec0aafc65fe17d892f69f44c113b9
generated_by: Claude Code (scheduled inbox ingest)
timestamp: "2026-12-11"
---

# ⭐ Gated DeltaNet-2: Decoupling Erase and Write in Linear Attention

> ⭐ **필독 (MUST-READ)** · 탑티어 학회 게재: **NeurIPS 2026**

> 📄 원문: [PDF](../sources/pdf/gated-deltanet-2.pdf) · [arXiv:2605.22791](https://arxiv.org/abs/2605.22791) · 게재처: NeurIPS 2026 · Claude 자동 작성 노트 — 수치·주장은 원문으로 확인

> 게재처 근거: “40th Conference on Neural Information Processing Systems (NeurIPS 2026).”

**한 줄 요약:** 선형 어텐션의 델타 규칙에서 하나의 스칼라 게이트가 지우기와 쓰기를 함께 결정하던 제약을, 키 쪽 채널별 지우기 게이트와 값 쪽 채널별 쓰기 게이트로 분리하고 청크 단위 WY 알고리즘·게이트 인지 역전파 Triton 커널로 효율적 학습을 유지해 장문 검색 성능을 높인 순환 어텐션 레이어.

## 문제

소프트맥스 어텐션은 문맥 길이에 비례해 커지는 [KV 캐시](../concepts/kv-cache.md)와 제곱 비용 때문에 긴 문맥 학습과 고처리량 추론의 걸림돌이 된다. [선형 어텐션](../concepts/linear-attention.md)(순환 어텐션)은 이를 고정 크기 행렬 상태 S_t 로 대체해 시퀀스 혼합을 선형 시간, 디코딩을 상수 메모리로 만든다. 문제는 이 상태가 압축된 키-값 메모리라서 긴 문맥에서 많은 연관(association)이 같은 유한 공간을 나눠 쓰고, 정확한 검색이 어려워진다는 점이다. 그래서 무엇을 잊을지뿐 아니라 **기존 연관을 망가뜨리지 않고 메모리를 어떻게 편집할지**가 핵심이 된다.

계보를 보면 Mamba-2 는 데이터 의존 스칼라 감쇠로 전역 망각을, DeltaNet 은 새 값을 쓰기 전에 현재 키로 읽은 값을 빼는 델타 규칙으로 표적 덮어쓰기를, Gated DeltaNet 은 둘을 결합했고, Kimi Delta Attention(KDA)은 감쇠를 키 차원별(channel-wise)로 세분화했다. 그러나 KDA 에서도 능동 편집은 **스칼라 게이트 β_t 하나**가 맡아, 키 쪽에서 옛 내용을 얼마나 지울지와 값 쪽에서 새 내용을 얼마나 쓸지를 동시에 결정한다. 지우기와 쓰기는 상태의 서로 다른 축(행과 열)에 작용하므로 이 묶임은 델타 규칙의 필연이 아니라 모델링 제약이라는 것이 저자들(NVIDIA)의 문제의식이다.

## 방법

**Gated Delta Rule-2.** 스칼라 β_t 를 키 축의 채널별 지우기(erase) 게이트 b_t ∈ [0,1]^{d_k} 와 값 축의 채널별 쓰기(write) 게이트 w_t ∈ [0,1]^{d_v} 로 분리한다. e_t = b_t ⊙ k_t, z_t = w_t ⊙ v_t 로 두고, 채널별 감쇠 D_t = Diag(α_t) 를 먼저 적용한 뒤

S_t = (I − k_t (b_t ⊙ k_t)^T) D_t S_{t−1} + k_t (w_t ⊙ v_t)^T

로 갱신한다. 지우기 행렬의 왼쪽 인자는 k_t 로 유지돼 델타 규칙의 쓰기 방향을 보존하고, 오른쪽 인자 b_t ⊙ k_t 가 읽기·지우기 방향을 채널 선택적으로, w_t 가 기록할 값 채널을 선택적으로 만든다. b_t = w_t = β_t·1 이면 KDA 로, 감쇠까지 스칼라로 묶으면 Gated DeltaNet 으로 정확히 환원된다. 두 게이트는 토큰 표현에서 독립된 선형 투영+시그모이드로 만들고, 상태 추적을 위한 음의 고유값 변형은 지우기 게이트만 [0,2] 로 확장해 지원한다. 이 갱신은 "감쇠된 메모리에 가깝게 유지하면서 게이트된 쓰기 목표 쪽으로 연관 편집을 한 걸음 하는" 국소 온라인 문제의 해(fast-weight 관점)로도 해석된다.

**청크 단위 병렬 학습.** 청크 안의 누적 채널별 감쇠를 감쇠 정규화 상태로 흡수하면 갱신이 비대칭 rank-1 지우기 인자를 가진 순수 델타 재귀가 되고, KDA 와 같은 모양의 **compact WY 표현**을 얻는다. 엄격 하삼각 행렬 T 와 A = (I+T)^{−1}(청크 안 전진 대입)로 지우기 쪽 보조 행렬 Y 와 쓰기 쪽 보조 행렬 U 를 만들고, 청크 간 상태 재귀와 출력은 KDA 와 동일한 행렬 형태다. 차이는 Y·U 를 만드는 방식뿐이라 나머지 계산은 고정 크기 청크(C=64)의 삼각 풀이와 밀집 행렬곱이며, 이를 융합된 [Triton](../tools/triton.md) 커널로 구현했다([커널 융합](../concepts/kernel-fusion.md)).

**게이트 인지 역전파.** 스칼라 게이트에서는 β 를 dA 누적 바깥으로 빼낼 수 있지만, 여기서는 값 채널·키 채널에 서로 다른 대각 게이트가 붙어 그 지름길이 깨진다. 그래서 dA 를 (W⊙V), (γ⊙B⊙K) 와 함께 누적하는 게이트 인지 WY 역전파 커널을 새로 두고, 나머지 역전파 커널은 KDA 와 같은 구조를 재사용한다.

**수치·구현 세부(부록).** 누적 로그 감쇠는 경로 길이에 따라 커지므로 커널 진입 전 fp32 로 계산하고, 상태와 행렬곱 누산기는 fp32, 출력은 모델 dtype 으로 되돌린다([혼합 정밀도](../concepts/mixed-precision-training.md)). 정밀도에 가장 민감한 WY 삼각 풀이에는 명시적 정밀도 플래그를 둔다. Hopper GPU 에서는 8-warp 스케줄이 Triton WGMMA 레이아웃 단언을 일으켜 융합 WY 역전파 커널의 warp 탐색을 2·4 로 제한했다. 짧은 시퀀스 자기회귀 디코딩용 순환 커널과 가변 길이 패킹도 제공한다.

블록은 짧은 합성곱·SiLU·L2 정규화를 거친 q·k·v 와 감쇠·지우기·쓰기 게이트 분기, RMSNorm 과 SiLU 출력 게이트로 구성된다. 순환 전용 모델과, 순환 믹서 뒤에 슬라이딩 윈도 어텐션(SWA)을 넣은 하이브리드 모델 두 형태로 평가한다.

## 핵심 기여

- 델타 규칙의 스칼라 갱신 강도를 키 쪽 지우기 게이트와 값 쪽 쓰기 게이트로 분리한 Gated Delta Rule-2 — Gated DeltaNet 과 KDA 를 특수한 경우로 포함.
- 채널별 감쇠를 비대칭 지우기 인자에 흡수한 청크 단위 WY 알고리즘과 게이트 인지 역전파로 효율적 병렬 학습 경로를 유지.
- 같은 순환 상태 크기·파라미터·학습 레시피 아래에서 Mamba-2·Gated DeltaNet·KDA·Mamba-3 와의 체계적 비교, 그리고 31.6B 규모 하이브리드 MoE 로의 확장 검증.

## 결과

주 실험은 1.3B 파라미터, FineWeb-Edu 100B 토큰, 4K 학습 길이(하이브리드는 2K SWA)이며, 순환 상태 크기를 층당 262,144 로 맞췄다.

- **언어 모델링·상식 추론**: 순환 전용에서 평균 정확도 53.11 로 KDA(52.28)·Gated DeltaNet(52.07)·Mamba-3 MIMO(52.39)보다 높고 WikiText ppl 15.90 으로 가장 낮다. 하이브리드에서도 평균 53.97 로 최고다(Transformer 50.86, KDA 52.68).
- **합성 검색(RULER NIAH)**: 순환 전용 S-NIAH-1 8K 에서 97.8(KDA 70.6), MK-NIAH-1 1K/2K/4K 에서 72.6/51.4/37.8(KDA 54.0/44.2/28.0). 하이브리드 MK-NIAH-1 은 93.0/84.6/48.0.
- **실제 검색 과제(입력 2K 절단)**: 평균 29.88(순환, KDA 28.67), 42.28(하이브리드, Transformer 38.07).
- **대규모 하이브리드**: 전역 어텐션 층이 있는 31.6B 총/3.2B 활성 파라미터 latent-MoE 모델을 300B 토큰으로 학습했을 때 10개 벤치마크 중 9개와 모든 범주 평균에서 1위, 전체 평균 62.67 로 KDA 대비 1.42점, Mamba-2 대비 2.53점 높았다.
- **절제 실험**: 두 게이트 중 하나를 스칼라로 만들면 모두 성능이 떨어지며 지우기 게이트가 이득의 대부분을 설명한다. 델타 보정을 덧셈 메모리로 바꾼 대조군 대비 S-NIAH-2/3·MK-NIAH-1 이 7.6/17.7/6.9점 높다. 같은 파라미터의 "공유 벡터 게이트(b_t = w_t)" 대조군보다 모든 지표가 좋아 용량 증가로는 설명되지 않는다. RWKV-7·FG²-GDN+ 와의 3-시드 비교에서도 모든 집계 지표에서 앞섰다.
- **효율**: H100 1장 학습 처리량은 시퀀스가 길어져도 38.0 → 36.1 Kt/s 로 완만히 줄어든 반면 Transformer 는 급격히 떨어졌다. Blackwell SM100 에서의 모델링된 디코딩 지연(8K 프리픽스, 배치 1~16)은 KDA 대비 4.3~6.5% 증가, 처리량은 KDA 의 93.9~95.9% 수준이다.

## 한계와 시사점

주요 비교는 1.3B·100B 토큰 규모에서 이뤄졌고, 더 큰 전역 어텐션 하이브리드나 더 긴 문맥에서 이득이 커질 것이라는 주장은 저자 스스로 실험으로 확립된 결론이 아닌 기제적 기대라고 밝힌다. 순환 전용 모델은 NQ·DROP 처럼 국소 근거 집계가 필요한 과제에서 여전히 뒤처지고, MK-NIAH-1 4K 같은 다중 키 검색의 절대 정확도도 아직 낮다. 상태 추적(순열 합성)에서 확장된 지우기 범위로 큰 향상을 보였지만 S_5 정확도는 모든 모델에서 낮다. 두 게이트는 KDA 대비 작은 상수 비용을 더하며, 디코딩 지연 수치는 실측이 아닌 커널 수준 모델링 추정이다.

인프라 관점에서 이 논문은 [KV 캐시](../concepts/kv-cache.md)가 없는 고정 상태 레이어가 **같은 메모리 예산 안에서 편집 규칙만으로** 검색 능력을 끌어올릴 수 있음을 보여 준다. 동시에 새 순환 연산자를 실용화하려면 수식만이 아니라 WY 형태의 청크 알고리즘, 정밀도 민감 구간의 fp32 처리, GPU 세대별 커널 스케줄 제약까지 함께 설계해야 한다는 점에서 [GPU 메모리 계층](../concepts/gpu-memory-hierarchy.md)과 텐서 코어 친화적 커널 설계의 사례이기도 하다.

## 관련 항목

- [KV 캐시 (KV Cache)](../concepts/kv-cache.md)
- [Triton (GPU 프로그래밍 언어)](../tools/triton.md)
- [커널 융합 (Kernel Fusion)](../concepts/kernel-fusion.md)
- [GPU 메모리 계층 (GPU Memory Hierarchy)](../concepts/gpu-memory-hierarchy.md)
- [혼합 정밀도 학습 (Mixed-Precision Training)](../concepts/mixed-precision-training.md)
- [프리필과 디코드 (Prefill and Decode)](../concepts/prefill-and-decode.md)
- [선형 어텐션 (Linear Attention)](../concepts/linear-attention.md)

## 참고문헌

- Ali Hatamizadeh, Yejin Choi, Jan Kautz (2026). *Gated DeltaNet-2: Decoupling Erase and Write in Linear Attention*. NeurIPS 2026. arXiv:2605.22791 — https://arxiv.org/abs/2605.22791
