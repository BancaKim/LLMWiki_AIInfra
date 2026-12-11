---
type: Research Paper
title: "DeepSeek-V4.1-Flash: Pushing the Limits of KV Cache Compression"
description: 장기 에이전트 워크로드의 KV 캐시 저장·프리필 비용을 줄이기 위해 Causal Encoder-Decoder, 층 간 KV·인덱스를 재사용하는 CSA2, FP4 KV 캐시, SWA Bounded Replay 를 결합해 전역 KV 를 토큰당 890 바이트(V4-Flash 의 약 1/4), persistent KV 를 약 1/8 로 줄인 1M 컨텍스트 멀티모달 MoE 모델.
tags: [ai-infra, kv-cache, sparse-attention, kv-cache-compression, mixture-of-experts, long-context, fp4]
authors: [DeepSeek-AI]
year: 2026
venue: arXiv preprint
must_read: false
arxiv: "2609.19969"
resource: https://arxiv.org/abs/2609.19969
source_pdf: sources/pdf/deepseek-v4-1-flash.pdf
source_sha256: 0cfdda19c8e1691b5226dd0d4949e2397051268e8a823c2fb61db94ea20c4ac0
generated_by: Claude Code (scheduled inbox ingest)
timestamp: "2026-12-11"
---

# DeepSeek-V4.1-Flash: Pushing the Limits of KV Cache Compression

> 📄 원문: [PDF](../sources/pdf/deepseek-v4-1-flash.pdf) · [arXiv:2609.19969](https://arxiv.org/abs/2609.19969) · 게재처: arXiv preprint · Claude 자동 작성 노트 — 수치·주장은 원문으로 확인

**한 줄 요약:** 장기 에이전트 워크로드의 KV 캐시 저장·프리필 비용을 줄이기 위해 Causal Encoder-Decoder, 층 간 KV·인덱스를 재사용하는 CSA2, FP4 KV 캐시, SWA Bounded Replay 를 결합해 전역 KV 를 토큰당 890 바이트(V4-Flash 의 약 1/4), persistent KV 를 약 1/8 로 줄인 1M 컨텍스트 멀티모달 MoE 모델.

## 문제

장기(long-horizon) 에이전트가 널리 쓰이면서 LLM 워크로드는 점점 입력 위주가 되고 있다. 도구 호출마다 긴 프롬프트가 다시 들어오므로 [프리필](../concepts/prefill-and-decode.md) 비용이 크고, 거대한 [KV 캐시](../concepts/kv-cache.md)는 HBM·SSD 용량과 전송 대역폭을 압박한다. 이전 세대 DeepSeek-V4 는 전체 컨텍스트를 보는 전역 어텐션 분기(main KV + indexer K)와 지역 Sliding-Window Attention(SWA)을 결합했는데, 시퀀스가 길어지면 전역 KV 가 HBM 에 상주하는 **런타임 KV** 를 지배하고, 프리픽스 재사용을 위해 SSD·호스트 메모리에 남겨 두는 **persistent KV** 는 저장 용량에 묶인다. 특히 V4 배포에서는 SWA KV 가 persistent 캐시 용량의 절반 가까이를 차지했고, 이를 저장하지 않는 대안(Zero SWA Caching)은 정확한 복원을 위해 L × n_win 토큰(L: 층 수, n_win: 윈도 크기)을 다시 계산해야 해 운영에서 감당하기 어려웠다. 이 보고서는 연산·저장·대역폭 수요가 배포 비용을 더 낮추는 데 주된 병목이라고 보고, KV 캐시를 모델 구조·캐시 정밀도·배포 전략 세 층위에서 함께 줄이는 것을 목표로 한다.

## 방법

**모델 개요.** DeepSeek-V4.1-Flash 는 552B 백본 파라미터와 196B Engram 파라미터를 가진 멀티모달 MoE 모델로, 최대 100만 토큰 컨텍스트를 지원한다. 언어 백본 40층은 20층 causal encoder 와 20층 decoder 로 나뉘며, 토큰당 활성 파라미터는 프리필 8B, 디코드 16B 다.

**Causal Encoder-Decoder (CED).** YOCO 에서 착안해, 디코더(상위 L/2 층)의 전역 KV 를 각 층의 hidden state 가 아니라 L/2 번째 층(인코더 마지막 층)의 hidden state 에서 층별 투영 가중치로 바로 만든다. 따라서 프리필에서는 하위 절반만 계산하면 상위 층의 전역 KV 를 얻을 수 있고, N ≫ n_win 일 때 프리필 복잡도가 O(NL) 에서 약 O(NL/2) 로 줄어든다. SWA 는 층마다 기존대로 계산해 지역 KV 의 계산 깊이를 유지한다.

**Compressed Sparse Attention 2 (CSA2).** KV 비용을 엔트리 크기·시퀀스·레이어의 세 곱셈 축에서 동시에 줄인다. 각 CSA2 층은 정적으로 세 모드 중 하나다. Full 모드는 자체 main KV 를 만들고 indexer 로 Top-K 를 고른다. Reindex 모드는 앞 층의 main KV 와 indexer K 를 재사용하되 자신의 indexer Q 로 다시 점수를 매겨 새 Top-K 를 고른다. Reuse 모드는 main KV 와 Top-K 인덱스를 모두 재사용해 바로 [희소 어텐션](../concepts/sparse-attention.md)을 수행한다. 모든 모드는 자신의 query 와 SWA KV 는 직접 계산한다. CSA 대비 압축기의 겹침·절대 위치 임베딩을 없애고 indexer K 를 main KV 에서 투영해 구현을 단순화했고, V4 의 CSA–HCA 혼합 대신 순수 CSA2 를 쓴다. 구성은 인코더 18층이 압축비 m=2 로 (Full 1 + Reuse 5) 6층 그룹 3개, 디코더 20층이 m=1 로 4층 그룹 5개이며, attention top-k 는 512 다.

**Hierarchical Sparse Indexer.** 디코더 첫 Full 층이 전체 위치를 점수화하면서 블록별 최대 점수로 후보 풀(최대 2,048 블록 × 8 위치 = 16,384 위치)을 만들고, 이후 Reindex 층은 이 풀 안에서만 Top-512 를 고른다. 후속 indexer 의 질의당 비용이 컨텍스트 길이와 무관하게 상한을 갖게 되며, 사후 학습 단계에서 학습과 추론에 동일하게 적용된다.

**FP4 main KV 캐시.** 양자화 인지 학습(QAT)을 main KV 로 확장해 16채널마다 E4M3 스케일 하나를 두는 E2M1 형식(NVFP4 에서 2차 전역 스케일을 생략)으로 RoPE 이후 값을 저장한다. 정밀도에 민감한 SWA KV 는 FP8 로 유지한다. V4 의 FP8 main KV 대비 HBM 과 SSD 저장량이 거의 절반이 된다([양자화](../concepts/quantization.md)).

**배포 측 최적화.** (1) SWA KV 를 persistent 캐시에서 빼고 각 머신 호스트 DRAM 의 10% 로 만든 분산 메모리 풀(분 단위 TTL)에 두며, 전역 KV 는 SSD persistent 캐시에 최소 72시간 보장 수명으로 둔다. (2) **SWA Bounded Replay** 는 L × n_win 대신 최근 n_win 토큰만 재생하고 SWA 를 재생 구간으로 잘라 근사 상태를 복원한다. 인코더 경로는 전역 KV 만 맞으면 프리픽스 캐시를 쓸 수 있게 하고, 디코더 경로는 매 프리필에서 디코더 SWA KV 를 n_win 토큰만으로 만들어 프리필 연산을 거의 절반으로 줄인다. 사후 학습에서 같은 재생을 시뮬레이션해 적응시킨다. 이 밖에 잔차 혼합 계수를 한 블록 밀어 커널 하나로 융합한 Single-Pass mHC(Mega-mHC 커널이 활성화 메모리 트래픽을 절반으로), Engram 조건부 메모리, DSpark [추측 디코딩](../concepts/speculative-decoding.md), Encoder–Prefill–Decode 분리, 그리고 Reuse 모드 층을 프리필 15개·디코드 11개 커널로 끝내는 [커널 융합](../concepts/kernel-fusion.md)을 쓴다. 학습 측에서는 CSA2 의 층 간 공유가 [파이프라인 병렬](../concepts/pipeline-parallelism.md) 단계 경계를 넘을 수 있어 shadow indexer·파이프라인 페이로드 확장·마이크로배치 단위 공유 상태 관리를 도입했다.

## 핵심 기여

- 전역 KV(항상 HBM) 크기를 토큰당 890 바이트로 줄였다. 같은 시퀀스 길이에서 DeepSeek-V4-Flash(3,514 바이트)의 약 1/4, DeepSeek-V1(389,120 바이트)의 약 1/437 이다.
- SWA KV 제거(용량 거의 절반)와 전역 KV 1/4 압축이 곱해져 persistent KV(SSD·호스트 메모리)를 V4-Flash 의 약 1/8 로 줄였다.
- CED 로 프리필 활성 파라미터를 디코드(16B)의 절반인 8B 로 낮춰 입력 위주 에이전트 워크로드의 비용 효율을 높였다.
- 컨텍스트를 4K 에서 1M 로 256배 늘려도 단일 토큰 디코드 FLOPs 는 약 1/4 만 증가한다(BF16·FP8·FP4 를 각각 1·0.5·0.25 로 가중한 추정).
- 사후 학습은 SFT → RL → 온폴리시 증류라는 표준 레시피를 그대로 두고, 대규모 과제 합성·환경 구축 파이프라인과 샌드박스 플랫폼(DSec)에 투자했다.

## 결과

- **베이스 모델(Table 1, 동일 내부 평가 프레임워크):** 활성 8B/16B·백본 552B 인 V4.1-Flash-Base 가 활성 49B·백본 1.6T 인 V4-Pro-Base 와 대체로 비슷하다. MMLU-Pro 74.1(V4-Pro 73.5, V4-Flash 68.3), HumanEval 79.4(76.8, 69.5)이며, LongBench-V2 는 45.2 로 V4-Flash(44.7)보다 높지만 V4-Pro(51.5)에는 못 미친다.
- **사후 학습 모델(Table 3, Max 추론 노력):** Codeforces 레이팅 3471(V4-Flash 3289, V4-Pro 3348), DeepSWE v1.1 74.2%(V4-Flash 54.4%, Opus-5 74.0%), Terminal-Bench 2.1 90.6%(Opus-5 89.1%)다. 반면 Terminal-Bench 4.0 은 31.2% 로 Opus-5(51.8%)와 격차가 크다.
- **추론 노력 제어:** 노력값을 25 에서 100 으로 올리면 8개 추론 벤치 평균 Pass@1 이 67.1% → 76.3%, DeepSWE v1.1 이 66.0% → 74.2% 로 오르며 출력 토큰은 약 2.5배 늘어난다. 공개 API 의 low/high/max 는 각각 50/75/100 에 대응한다.
- **스캐폴드 이식성(Table 4):** DeepSWE v1.1 에서 Claude Code 69.8, mini-SWE 74.2 등 여러 하니스에서 성능이 유지된다.
- **인프라:** DSec 은 sub-NUMA 분할로 노드당 동시 컨테이너 수를 약 1,000 에서 2,500 이상으로 늘렸다.

## 한계와 시사점

저자들은 CSA2 의 선택 오류와 SWA Bounded Replay 의 근사 복원이 시험하지 않은 경계 조건에서 성능을 떨어뜨릴 수 있다고 인정한다. Bounded Replay 로 만든 상태는 수학적으로 정확한 상태와 같지 않으며, 품질 영향이 "무시할 만하다"는 주장에 대한 정량 수치는 본문에 따로 제시되지 않는다. 또한 과학 지식이 필요한 에이전트 과제(Terminal-Bench 4.0 등)에서는 대형 폐쇄 모델과 격차가 남는다. 대부분의 비교가 자사 내부 평가 프레임워크에서 이뤄졌다는 점도 감안해야 한다.

인프라 관점의 시사점은 [KV 캐시 압축](../concepts/kv-cache-compression.md)을 단일 기법이 아니라 아키텍처(층 간 공유·인코더 투영)·정밀도(FP4)·배포(저장 계층 배치와 재계산) 공동 설계 문제로 본다는 점이다. 특히 전역 KV(롱테일 재사용)와 SWA KV(분 단위 재사용)의 접근 패턴 차이에 맞춰 저장 계층과 수명을 따로 정하고, 저렴한 근사 재계산으로 캐시 미스를 "치명적 실패"에서 "완만한 저하"로 바꾸는 저장–계산 트레이드오프는 다른 서빙 시스템의 계층형 KV 관리에도 적용할 만하다.

## 관련 항목

- [KV 캐시 (KV Cache)](../concepts/kv-cache.md)
- [프리필과 디코드 (Prefill and Decode)](../concepts/prefill-and-decode.md)
- [양자화 (Quantization)](../concepts/quantization.md)
- [추측 디코딩 (Speculative Decoding)](../concepts/speculative-decoding.md)
- [커널 융합 (Kernel Fusion)](../concepts/kernel-fusion.md)
- [파이프라인 병렬 (Pipeline Parallelism)](../concepts/pipeline-parallelism.md)
- [희소 어텐션 (Sparse Attention)](../concepts/sparse-attention.md)
- [KV 캐시 압축 (KV Cache Compression)](../concepts/kv-cache-compression.md)

## 참고문헌

- DeepSeek-AI (2026). *DeepSeek-V4.1-Flash: Pushing the Limits of KV Cache Compression*. arXiv preprint. arXiv:2609.19969 — https://arxiv.org/abs/2609.19969

## 관련 논문

- [DeepSeek-V3.2: Pushing the Frontier of Open Large Language Models](../training/deepseek-v3-2.md) — 장문맥 효율과 오픈 모델의 추론·에이전트 성능 격차를 줄이기 위해, 경량 인덱서가 top-k 토큰을 고르는 DeepSeek Sparse Attention(DSA)을 계속 학습으로 도입하고, Keep Routing 등 MoE RL 안정화 장치로 사전학습 비용의 10% 를 넘는 RL 을 돌리며 대규모 합성 에이전트 과제로 후학습한 모델 보고서다.
