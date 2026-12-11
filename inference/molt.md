---
type: Research Paper
title: Mixture-of-Loops Transformer
description: 루프 Transformer 의 루프 간 피드백을 잔차 상태 대신 KV 메모리로 바꾸고(Mixture-of-Loops Attention), loop forcing 학습과 단일 통과 MoL 디코딩·U-MoLT 인코더–디코더 분리로 비루프 모델 수준의 디코딩 지연과 KV 저장량을 유지하면서 품질을 높인 모델 구조.
tags: [ai-infra, looped-transformer, kv-cache, model-architecture, decoding-efficiency, encoder-decoder, pretraining]
authors: [Lianghui Zhu, Shijie Wang, Xinggang Wang, Jinze Bai, Bo Wang, Xiang Bai]
year: 2026
venue: arXiv preprint
must_read: false
arxiv: "2611.34923"
resource: https://arxiv.org/abs/2611.34923
source_pdf: sources/pdf/molt.pdf
source_sha256: f9e4c2511760fff533c1db92aa51a955c36c21b3b9a4d4ca3a1d2e2000ca230b
generated_by: Claude Code (scheduled inbox ingest)
timestamp: "2026-12-11"
---

# Mixture-of-Loops Transformer

> 📄 원문: [PDF](../sources/pdf/molt.pdf) · [arXiv:2611.34923](https://arxiv.org/abs/2611.34923) · 게재처: arXiv preprint · Claude 자동 작성 노트 — 수치·주장은 원문으로 확인

**한 줄 요약:** 루프 Transformer 의 루프 간 피드백을 잔차 상태 대신 KV 메모리로 바꾸고(Mixture-of-Loops Attention), loop forcing 학습과 단일 통과 MoL 디코딩·U-MoLT 인코더–디코더 분리로 비루프 모델 수준의 디코딩 지연과 KV 저장량을 유지하면서 품질을 높인 모델 구조.

## 문제

Looped Transformer 는 같은 층 묶음을 여러 번(loop) 반복 적용해 파라미터를 늘리지 않고 표현력을 높인다. 그러나 표준 방식인 **loop residual**, 즉 한 루프의 최종 출력을 다음 루프의 입력으로 넘기는 방식에는 두 가지 병목이 있다. 첫째, 모든 계산을 하나의 잔차 스트림에 반복해서 눌러 담기 때문에 층·루프를 거치며 정보가 희석된다. 둘째, 각 토큰이 자기 자신의 이전 루프 출력에 의존하므로 추론 시 토큰마다 N 개 루프를 순서대로 돌려야 한다. N-루프 모델은 디코드 스텝마다 공유 스택을 N 번 통과하고 [KV 캐시](../concepts/kv-cache.md)도 N 배를 보관하게 되어, 같은 크기의 비루프 모델보다 지연과 메모리 비용이 크다. 저자들은 "루프 사이에 무엇을 넘겨야 하는가"라는 질문으로 이 표현력–효율 상충을 다시 설계한다.

## 방법

**Mixture-of-Loops Attention (MoLA).** 답은 잔차 상태 대신 이미 계산된 키·값(KV)을 메모리로 넘기는 것이다. MoLA 는 토큰 축의 sequence KV 와 같은 토큰의 다른 층·루프에서 온 depth KV 를 하나의 softmax 분포로 함께 읽는다(MoDA 의 joint sequence–depth 정규화를 따름). 별도의 게이트 없이 쿼리가 어느 출처를 얼마나 읽을지 정한다.

**MoLT-R (loop residual).** 잔차 스트림을 루프 간에 그대로 유지하면서, MoLA 로 현재 루프의 앞선 층과 이전 루프 전체 층의 local KV(같은 토큰 위치)를 직접 읽는다. 파라미터를 추가하지 않고 표현력을 극대화하지만, 루프를 순차 실행해야 한다.

**MoLT-KV (loop KV).** 각 루프를 토큰 임베딩에서 다시 시작(embedding restart)하고, 이전 루프의 정규화된 출력에서 투영한 memory KV 를 **엄격히 이전 위치(j < t)** 에서만 읽으며, 현재 루프의 local KV 를 함께 읽는다. 같은 위치의 루프 간 의존이 사라지므로 루프 간 피드백이 토큰 축의 삼각(triangular) 재귀가 된다.

**Loop forcing.** 모든 루프에 같은 다음 토큰 예측 손실을 가중합으로 걸고, 각 피드백 루프를 순차 디코딩한 프리픽스가 아니라 이전 루프의 strict-prefix memory KV 로부터 토큰 축 병렬로 학습한다(teacher forcing 과 유사). T 번의 순차 단계가 N 번의 병렬 패스로 바뀐다.

**MoL 디코딩과 MoL-Hybrid.** 학습 후에는 새 토큰마다 이전 루프들을 건너뛰고 공유 스택을 **한 번만** 통과하면서 캐시된 프리픽스 memory KV 와 현재 루프 local KV 를 읽고, 자신의 출력으로 새 memory KV 를 덧붙인다. 이렇게 하면 학습 루프 수를 넘어서는 재귀 계산이 프리픽스 위에서 이어진다. 프롬프트를 순차로 처리하는 비용을 피하기 위해 MoL-Hybrid 는 1- 또는 2-루프 병렬 프리필로 프롬프트 memory KV 를 초기화한 뒤 MoL 디코딩으로 넘어간다([프리필과 디코드](../concepts/prefill-and-decode.md)).

**U-MoLT.** YOCO 와 DeepSeek-V4.1-Flash 의 Causal Encoder-Decoder 에서 착안해, loop KV 로 피드백 메모리를 만드는 MoLT Encoder(L_E 층)와 인코더 정규화 출력에서 층별로 투영한 decoder KV 만 읽는 causal cross-only MoLT Decoder(L_D 층)로 나눈다. 디코더가 피드백 경로 밖에 있으므로 추론 시 중간 루프와 마지막이 아닌 프롬프트 위치의 디코더 통과를 생략해도 예측이 바뀌지 않는다. L-층 스택·N 루프 기준으로 MoLT-R 은 프리필 NL·디코드 NL 블록·KV N 배, MoLT-KV 는 MoL-Hybrid 에서 디코드 L 블록·KV 1배, U-MoLT 는 프리필 kL_E(k∈{1,2})·디코드 L 블록·KV 1배로 정리된다(Table 9).

## 핵심 기여

- 루프 간 피드백 인터페이스를 잔차 상태에서 KV 메모리로 바꾼 MoLT 계열(MoLT-R, MoLT-KV, U-MoLT)과 MoLA 를 제안했다.
- Loop forcing 학습과 MoL 디코딩으로, 저자들이 아는 한 처음으로 학습 루프 수를 넘어 토큰당 한 번 통과하는 루프 모델 디코딩을 가능하게 했다. 고정 2-루프 대비 디코딩 통과 수를 절반으로 줄이고, S 크기 MoLT-KV·U-MoLT 에서 4,096 토큰 프롬프트·64 디코딩 스텝 기준 지연을 32–50% 줄였다.
- U-MoLT 로 메모리 구성과 예측 출력을 분리해, 비루프 L-층 모델과 프리필 깊이·디코딩 통과 수·영속 KV 저장량을 맞추면서 품질을 높였다.

## 결과

- **S 크기 구성 요소 실험(~113M, FineWeb 3B 토큰, Table 2):** 잔차 2-루프는 단일 루프 대비 CE 를 3.318 → 3.299 로 낮추지만 업데이트 시간이 494 → 942 ms 로 늘어난다. MoLT-R 최고 3.284, MoLT-KV 최고 3.286, U-MoLT(dense, cross-loop, 독립 decoder KV 투영)가 3.273 으로 가장 낮았다(파라미터 +1.771M, 학습 FLOPs +0.72%).
- **400B 토큰 사전학습(OLMo3 레시피):** 700M dense 에서 10개 과제 평균 정확도가 OLMo3 56.6% → MoLT-R 59.2%, U-MoLT 59.1%, 10개 도메인 평균 PPL 은 15.64 → 14.84/14.86 이다. 1.5B dense 는 61.2% → 62.6%(PPL 13.86 → 13.15), 3B MoE(활성 660M)는 60.1% → 62.2%(PPL 13.99 → 13.24)다. 700M 에서 U-MoLT 는 OLMo3 의 400B 토큰 최종 검증 CE 에 232.8B 토큰에서 도달해 1.7× 토큰 효율을 보였다.
- **추론 지연(S 크기, H20 GPU 1장, BF16, 배치 1, 4,096 토큰 프리필 + 64 디코드 스텝, Table 7):** 비루프 OLMo3 1.0006 s, 루프 OLMo3 고정 2-루프 1.9743 s, U-MoLT 고정 2-루프 1.4675 s 에 비해 U-MoLT MoL-Hybrid-2 는 0.9966 s, MoLT-KV MoL-Hybrid-1 은 0.9895 s 였다. 순수 MoL 디코딩은 프롬프트를 순차 처리해 MoLT-KV 에서 73.8402 s 가 걸렸다. 128 토큰 프롬프트·895 스텝 연속 생성에서 MoL-Hybrid 의 CE 변화는 고정 2-루프 대비 −0.0005 ~ +0.0014 였다(Table 6).
- **기존 모델 적응(Qwen3.5-0.8B-Base, 100B 토큰 연속 사전학습):** U-MoLT-CT1 이 11개 도메인 모두에서 CE 를 낮춰 평균 2.496 → 2.480 이 되었고, 기준선 최종 CE 에 1.28–1.51×(평균 1.4×) 적은 입력 토큰으로 도달했다. 추가 파라미터는 3.15M(0.42%)이다.

## 한계와 시사점

계산 자원 제약으로 규모가 700M·1.5B dense 와 3B MoE 에 머물러, 더 큰 모델과 학습 예산에서 루프 재사용의 이득이 어떻게 변하는지는 열린 문제다. 루프 학습은 여전히 논리적 학습 FLOPs 를 늘리며(2-루프에서 업데이트 시간 거의 2배), 추론 지연은 S 크기 모델의 배치 1 측정이라 대규모 배치 서빙 환경의 처리량은 보여 주지 않는다. MoL-Hybrid 는 빈 캐시 순차 처리와의 정확한 동치성을 병렬 프리필과 맞바꾸며, MoLT-R 과 cross-loop 변형은 단일 통과 디코딩을 지원하지 않는다. GDN 같은 하이브리드 백본에서는 cross-only 디코더가 짧은 범위의 위치 간 의존을 남긴다.

시스템 관점에서 이 논문은 [루프 Transformer](../concepts/looped-transformer.md)의 추론 비용 문제를 KV 캐시 설계 문제로 바꿔 놓았다는 점이 흥미롭다. 루프 간 정보를 KV 로만 주고받게 하면 디코드 스텝당 통과 수와 영속 KV 를 비루프 모델 수준으로 맞출 수 있어, 서빙 엔진이 루프 모델을 일반 모델과 거의 같은 방식으로 다룰 수 있다. 다만 MoLA 처럼 depth KV 를 함께 읽는 어텐션은 전용 [커널 융합](../concepts/kernel-fusion.md)이 있어야 이 이점이 실제 지연으로 이어진다.

## 관련 항목

- [KV 캐시 (KV Cache)](../concepts/kv-cache.md)
- [프리필과 디코드 (Prefill and Decode)](../concepts/prefill-and-decode.md)
- [커널 융합 (Kernel Fusion)](../concepts/kernel-fusion.md)
- [루프 Transformer (Looped Transformer)](../concepts/looped-transformer.md)

## 참고문헌

- Lianghui Zhu, Shijie Wang, Xinggang Wang, Jinze Bai, Bo Wang, Xiang Bai (2026). *Mixture-of-Loops Transformer*. arXiv preprint. arXiv:2611.34923 — https://arxiv.org/abs/2611.34923
