---
type: Research Paper
title: "DFlash: Block Diffusion for Flash Speculative Decoding"
description: 자기회귀 초안 생성의 순차 비용 때문에 막혀 있던 추측 디코딩 속도를, 대상 모델 은닉 특징을 모든 초안 레이어의 KV 에 주입한 경량 블록 확산 초안 모델로 한 번의 순전파에 토큰 블록을 만들어 끌어올린 기법.
tags: [ai-infra, speculative-decoding, diffusion-language-model, block-diffusion, draft-model, llm-inference, decoding-latency]
authors: [Jian Chen, Yesheng Liang, Zhijian Liu]
year: 2026
venue: ICML 2026
venue_tier: top-tier
must_read: true
arxiv: "2602.06036"
resource: https://arxiv.org/abs/2602.06036
source_pdf: sources/pdf/dflash.pdf
source_sha256: ffa514e6ce180eb1f7a39c49372f3b8170b99f8bc142d4a4daa0f087bf2ceb91
generated_by: Claude Code (scheduled inbox ingest)
timestamp: "2026-12-11"
---

# ⭐ DFlash: Block Diffusion for Flash Speculative Decoding

> ⭐ **필독 (MUST-READ)** · 탑티어 학회 게재: **ICML 2026**

> 📄 원문: [PDF](../sources/pdf/dflash.pdf) · [arXiv:2602.06036](https://arxiv.org/abs/2602.06036) · 게재처: ICML 2026 · Claude 자동 작성 노트 — 수치·주장은 원문으로 확인

> 게재처 근거: “Proceedings of the 43rd International Conference on Machine Learning, Seoul, South Korea. PMLR 306, 2026. Copyright 2026 by the author(s).”

**한 줄 요약:** 자기회귀 초안 생성의 순차 비용 때문에 막혀 있던 추측 디코딩 속도를, 대상 모델 은닉 특징을 모든 초안 레이어의 KV 에 주입한 경량 블록 확산 초안 모델로 한 번의 순전파에 토큰 블록을 만들어 끌어올린 기법.

## 문제

자기회귀 LLM 은 토큰을 하나씩 순차 생성하므로 디코딩이 느리고 메모리 병목이며 GPU 를 충분히 쓰지 못한다. 긴 Chain-of-Thought 추론 모델이 등장하면서 이 병목은 더 심해졌다. [추측 디코딩](../concepts/speculative-decoding.md)은 가벼운 초안 모델이 여러 토큰을 제안하고 대상 모델이 병렬로 검증해 출력 분포를 바꾸지 않고 속도를 높이지만, EAGLE-3 같은 최신 기법도 초안 자체는 **자기회귀 방식**으로 만든다. 초안 비용이 추측 길이 γ 에 비례해 늘어나므로 초안 모델을 매우 얕게(EAGLE-3 은 트랜스포머 레이어 1개) 만들어야 하고, 그 결과 수용 길이가 금방 포화돼 실제 속도 향상은 약 2~3배에 머문다고 저자들은 지적한다.

[확산 언어 모델](../concepts/diffusion-language-model.md)(dLLM)은 블록 안의 마스크 토큰을 한 번에 복원할 수 있어 병렬 생성이 가능하지만, 공개된 dLLM 은 대체로 자기회귀 모델보다 품질이 낮고 좋은 품질을 얻으려면 디노이징 단계를 많이 밟아야 해 실제 속도 이점이 줄어든다. 확산 모델을 초안으로 쓰려던 기존 시도도 한계가 있었다. DiffuSpec·SpecDiff-2 는 7B 규모의 거대한 dLLM 초안을 써서 메모리·지연 부담이 크고 실제 속도 향상이 3~4배 정도이며, PARD 는 작은 자기회귀 모델이 병렬 생성을 흉내 내게 했지만 모델 용량이 부족해 약 3배가 상한이었다. 논문이 던지는 질문은 "가볍고도 정확한 확산 초안 모델을 만들 수 있는가"이다.

## 방법

DFlash 는 **경량 블록 확산(block diffusion) 모델을 초안 모델로 쓰는 추측 디코딩 프레임워크**다. 핵심 아이디어는 "대상 모델이 가장 잘 안다" — 큰 자기회귀 모델의 은닉 표현에는 여러 미래 토큰에 관한 정보가 이미 담겨 있으므로, 초안 모델이 처음부터 추론하게 하지 말고 대상 모델의 특징을 조건으로 받아 미래 토큰 블록을 병렬로 예측하게 한다. 초안 모델은 일종의 "확산 어댑터"가 된다.

- **비용 모델**: 토큰당 평균 지연은 L = (T_draft + T_verify)/τ 이다(τ 는 사이클당 기대 수용 토큰 수). 자기회귀 초안은 T_draft = γ·t_step 으로 γ 에 선형 비례하지만, 확산 초안은 γ 개 토큰을 한 번의 순전파로 만들어 T_draft = t_parallel 이 되고 블록 크기에 거의 둔감하다. 그래서 같은 지연 예산으로 더 깊은 초안 모델을 쓸 수 있다. 논문 그림 3 에서 5-레이어 DFlash 가 16 토큰을 만드는 비용이 1-레이어 EAGLE-3 가 8 토큰을 만드는 비용보다 낮다.
- **대상 문맥 특징**: 프리필 시 대상 모델의 얕은 층부터 깊은 층까지 고르게 고른 몇 개 레이어의 은닉 상태를 이어 붙이고 경량 투영층으로 융합해 압축된 *target context feature* 를 만든다.
- **KV 주입**: EAGLE-3 처럼 이 특징을 초안 입력 임베딩에 섞으면 초안 레이어가 깊어질수록 정보가 희석된다. DFlash 는 융합 특징을 **모든 초안 레이어의 Key·Value 투영에 직접 주입**하고 초안 모델의 [KV 캐시](../concepts/kv-cache.md)에 저장해 반복마다 재사용한다. 그래서 초안 레이어 수를 늘릴수록 수용 길이가 계속 늘어난다.
- **병렬 블록 초안**: 직전 검증에서 대상 모델이 낸 확정 토큰(보너스 토큰)을 블록 첫 위치에 두고 나머지 마스크 위치를 블록 내부 양방향 어텐션으로 한 번에 예측한다.

학습은 고정된(frozen) 대상 모델의 출력과 블록 단위 확산 예측을 맞추는 방향으로 표준 블록 확산 학습을 수정했다. (1) 응답에서 **앵커 토큰을 무작위로 뽑아** 블록 첫 위치로 쓰고 나머지 block_size−1 개를 마스킹해, 추론 시 항상 확정 토큰에 조건을 거는 상황과 맞춘다. (2) 여러 마스크 블록을 한 시퀀스로 이어 붙이고 블록 간 정보 누출을 막는 희소 어텐션 마스크로 Flex Attention 을 써 한 번의 순전파·역전파로 학습한다. (3) 시퀀스당 마스크 블록 수를 고정해 긴 문맥 학습 비용을 묶어 둔다. (4) 앞쪽 위치의 오류가 뒤 토큰을 모두 무효화하므로 위치 k 의 손실에 w_k = exp(−(k−1)/γ) 가중치를 준다. (5) 토큰 임베딩과 LM 헤드는 대상 모델과 공유하고 고정해 초안 트랜스포머 레이어만 학습한다.

## 핵심 기여

- 추측 디코딩이 확산 모델에 자연스러운 활용처라는 관점: 확산 모델을 단독 생성기가 아니라 **초안 단계에만** 써서 병렬성은 살리고 품질 저하는 대상 모델 검증으로 막는다.
- 대상 모델 은닉 특징을 모든 초안 레이어의 KV 에 주입하는 조건화 방식으로, 초안 깊이에 따라 수용 길이가 확장되게 했다.
- 앵커 기반 무작위 블록 구성, 위치별 손실 감쇠, 임베딩·헤드 공유 등 추측 디코딩에 맞춘 학습 레시피.
- Transformers·[SGLang](../tools/sglang.md)·[vLLM](../tools/vllm.md) 환경에서 여러 모델에 대한 실측 평가.

## 결과

실험은 별도 표기가 없으면 NVIDIA H200 GPU 에서 수행했다. 초안 모델은 5 레이어(Qwen3-Coder 는 8 레이어), 블록 크기 16(LLaMA-3.1 은 10)이며 약 80만 샘플(Nemotron Post-Training V2 와 CodeAlpaca 프롬프트에 대상 모델이 생성한 응답)로 학습했다.

- **Transformers 백엔드, Qwen3 사고 모드 끔(최대 2048 토큰)**: 온도 0 에서 DFlash 는 평균 4.9배 속도 향상으로 EAGLE-3(트리 크기 16) 대비 2.4배 개선, 온도 1 에서 평균 4.1배로 EAGLE-3 대비 2.2배 개선. Qwen3-8B 기준 MATH-500 에서 6.08배(τ 7.87), 그림 1 기준 최대 6.1배. 트리 크기 60 의 EAGLE-3 보다도 빠르다.
- **추론(thinking) 모드**: Qwen3 4B/8B 에서 대략 4.5배(온도 0)와 3.9배(온도 1) 속도 향상.
- **SGLang(B200 1장, FlashAttention-4 백엔드, Spec-v2 스케줄링 오버랩)**: 동시성 1~32 전 구간에서 향상을 유지했고 Qwen3-8B Math500 동시성 1 에서 5.1배(230→1175 tok/s), 동시성 32 에서는 2.8배였다. 동시성이 커질수록 배율은 줄어든다.
- **LLaMA-3.1-8B-Instruct(SGLang, Flashinfer, B200, Spec-v1)**: EAGLE-3 와 같은 학습 데이터로 학습했을 때 GSM8K 동시성 1 에서 2.4배(EAGLE-3 1.6~1.9배), 동시성 32 에서 1.6배로 EAGLE-3(1.0배/0.6배)보다 높았다.
- **긴 문맥**: Qwen3.5-27B 초안을 LongAlign-10K 1.6K 샘플로 3 에폭 미세조정하면 LongBench 에서 4K 이상 문맥의 수용 길이 저하를 회복했다.
- **절제 실험**: 5 레이어가 3·8 레이어보다 평균 속도가 가장 좋았고(8 레이어는 수용 길이는 길지만 초안 지연이 큼), 대상 특징을 5개 층에서 뽑으면 3개보다 낫다. 블록 16 으로 학습한 모델은 추론 시 블록 8 로도 잘 일반화하지만 반대는 아니다. KV 주입은 입력 융합보다 수용 길이와 속도가 모두 높고, 대상 특징 없이 학습한 5-레이어 확산 초안은 약 2~3배에 그친다.
- 부록에서는 Qwen3.5·GPT-OSS 등으로 확장했고 SGLang 에서 네이티브 MTP 보다 높은 속도를 보고한다. vLLM 의 Qwen3.5-9B 에서는 동시성 1 에서 3.0~4.6배, 32 에서 1.3~2.1배였다.

## 한계와 시사점

속도 향상은 동시성이 커질수록 줄어든다. 큰 블록은 연산 병목인 대배치 상황에서 검증 비용을 키우므로 블록 크기를 부하에 맞게 바꾸는 적응형 스케줄링이 필요하지만 이는 후속 과제로 남겼다. 초안 모델은 대상 모델마다 따로 학습해야 하고, 긴 문맥에서는 추가 미세조정이 필요하다. 오프라인 학습 시 캐시할 대상 은닉 상태 저장량이 추출 층 수에 비례해 늘어난다. 공개 구현이 없다는 이유로 다른 dLLM 기반 추측 디코딩 기법과 직접 비교하지 않았다는 점도 해석 시 감안해야 한다.

시스템 관점의 시사점은 두 가지다. 첫째, 초안 비용이 블록 크기에 둔감해지면 "초안은 아주 얕아야 한다"는 제약이 풀려 초안 품질과 비용의 파레토 경계가 이동한다. 둘째, 확산 언어 모델이 자기회귀 모델과 품질로 경쟁하기보다 **전문화된 경량 초안기**로 쓰일 수 있다는 새 활용 방향을 제시한다. 서빙 엔진에서는 [프리필과 디코드](../concepts/prefill-and-decode.md) 단계의 은닉 상태를 초안 모델과 공유하는 통합이 필요하며, 실제로 SGLang·vLLM 통합 결과가 함께 보고되었다.

## 관련 항목

- [추측 디코딩 (Speculative Decoding)](../concepts/speculative-decoding.md)
- [KV 캐시 (KV Cache)](../concepts/kv-cache.md)
- [SGLang](../tools/sglang.md)
- [vLLM](../tools/vllm.md)
- [프리필과 디코드 (Prefill and Decode)](../concepts/prefill-and-decode.md)
- [LLM 서빙 지표 (Serving Metrics)](../concepts/llm-serving-metrics.md)
- [확산 언어 모델 (Diffusion Language Model)](../concepts/diffusion-language-model.md)

## 참고문헌

- Jian Chen, Yesheng Liang, Zhijian Liu (2026). *DFlash: Block Diffusion for Flash Speculative Decoding*. ICML 2026. arXiv:2602.06036 — https://arxiv.org/abs/2602.06036
