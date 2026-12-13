---
type: Research Paper
title: "GLM-5: from Vibe Coding to Agentic Engineering"
description: 장기 에이전트 작업용 744B MoE 모델의 학습·추론 비용과 에이전트 RL 의 GPU 유휴 문제를, dense MLA 모델의 DSA 희소 어텐션 연속 학습과 학습·추론을 분리한 비동기 에이전트 RL 인프라(slime·TITO·DP-aware 라우팅)로 해결한 기술 보고서.
tags: [ai-infra, mixture-of-experts, sparse-attention, asynchronous-rl, agentic-rl, rl-infrastructure, multi-token-prediction, training-memory-optimization]
authors: [GLM-5 Team]
year: 2026
venue: arXiv preprint
must_read: false
arxiv: "2602.15763"
resource: https://arxiv.org/abs/2602.15763
source_pdf: sources/pdf/glm-5.pdf
source_sha256: e20742ff36e08dc361de6973f7f72ad38e107edf8fd92d2a777a8428fc9b8f0e
generated_by: Claude Code (scheduled inbox ingest)
timestamp: "2026-12-11"
---

# GLM-5: from Vibe Coding to Agentic Engineering

> 📄 원문: [PDF](../sources/pdf/glm-5.pdf) · [arXiv:2602.15763](https://arxiv.org/abs/2602.15763) · 게재처: arXiv preprint · Claude 자동 작성 노트 — 수치·주장은 원문으로 확인

> 게재처 근거: “arXiv:2602.15763v2  [cs.LG]  24 Feb 2026”

**한 줄 요약:** 장기 에이전트 작업용 744B MoE 모델의 학습·추론 비용과 에이전트 RL 의 GPU 유휴 문제를, dense MLA 모델의 DSA 희소 어텐션 연속 학습과 학습·추론을 분리한 비동기 에이전트 RL 인프라(slime·TITO·DP-aware 라우팅)로 해결한 기술 보고서.

## 문제

GLM-4.5 는 에이전트·추론·코딩(ARC) 능력을 하나의 MoE 모델에 묶었지만, LLM 이 수 시간씩 코드를 쓰는 자율 에이전트로 쓰이면서 두 가지가 병목이 됐다. 첫째는 **계산 비용**이다. 128K~200K 문맥에서 dense O(L²) 어텐션은 학습·추론 모두 비싸다. 둘째는 **에이전트 RL 의 시스템 효율**이다. 장기(long-horizon) 에이전트 롤아웃은 길이가 극단적으로 불균형해, 동기식 RL 에서는 가장 느린 궤적 하나가 배치 완료·트레이너 갱신을 붙잡아 GPU 가 오래 논다. 저자들은 이를 "vibe coding(사람이 프롬프트로 코드를 시키는 것)에서 agentic engineering(에이전트가 스스로 계획·구현·반복하는 것)으로" 넘어가는 데 필요한 조건으로 본다. 여기에 더해 모델을 첫날부터 중국 국산 가속기 7종에서 서빙해야 한다는 배포 제약이 있다.

## 방법

**아키텍처.** GLM-5 는 전문가 256개(라우팅 8, 공유 1)의 [MoE](../concepts/mixture-of-experts.md)로, 총 744B·활성 40B 파라미터다(GLM-4.5 는 355B/32B). 논문은 [전문가 병렬](../concepts/expert-parallelism.md) 통신 오버헤드를 줄이려고 층 수를 80으로 줄였다고 적는다. 어텐션은 GQA 대신 [MLA](../concepts/multi-latent-attention.md)를 쓰는데, Muon 옵티마이저와 함께 쓰면 576차원 잠재 KV 의 MLA 가 GQA-8 에 못 미쳐서, 헤드별로 up-projection 행렬을 쪼개 직교화하는 **Muon Split** 으로 격차를 메웠다. 또 MLA 의 디코딩 연산(576차원 내적)을 줄이려고 헤드 차원을 192→256 으로 늘리고 헤드 수를 1/3 줄인 **MLA-256** 을 써서, 학습 연산·파라미터는 그대로 두고 디코딩 연산을 줄였다. MTP 층 3개를 파라미터 공유로 학습해 초안 모델 메모리는 DeepSeek-V3 수준으로 두면서 [추측 디코딩](../concepts/speculative-decoding.md) 수용률을 높였다.

**DSA 로의 연속 사전학습.** 중간학습이 끝난 MLA 기반 모델에 DeepSeek Sparse Attention([희소 어텐션](../concepts/sparse-attention.md))을 붙인다. 인덱서만 학습하는 warm-up 1000 스텝(스텝당 202,752 토큰 시퀀스 14개)과 20B 토큰의 희소 적응 단계로 구성되며, DeepSeek-V3.2 의 943.7B 토큰보다 훨씬 적은 예산이다. 9B 모델에서 SWA 인터리브·검색 기반 SWA 패턴·GDN·SimpleGDN 같은 대안([하이브리드 어텐션](../concepts/hybrid-attention.md), [선형 어텐션](../concepts/linear-attention.md))도 비교했다.

**사전학습 인프라.** 사전학습은 총 28.5T 토큰, 중간학습에서 문맥을 32K(1T)→128K(500B)→200K(50B 토큰)로 늘린다. 메모리 측면에서는 (1) MTP 모듈을 interleaved [파이프라인 병렬](../concepts/pipeline-parallelism.md) 단계에 나눠 배치해 마지막 단계의 메모리 쏠림을 해소, (2) ZeRO2 식으로 그래디언트를 DP 랭크에 샤딩하고 전체 누적 버퍼는 두 단계분만 더블 버퍼링, (3) Muon 분산 옵티마이저의 all-gather 를 자기 샤드로 한정, (4) 파이프라인 warm-up 동안 활성값을 층 단위로 호스트 메모리에 오프로딩, (5) 출력 projection·loss 를 시퀀스 청크로 나눠 계산한다. 병렬화 측면에서는 지연 가중치 그래디언트 계산, 워크로드 인식 시퀀스 재정렬과 가변 크기 context-parallel 그룹, 노드 내·간 계층적 all-to-all 을 쓴다. SFT 단계에는 INT4 QAT 를 적용하고 학습·추론이 비트 단위로 동일한 양자화 커널을 만들었다.

**후학습과 RL 인프라.** SFT 후 Reasoning RL → Agentic RL → General RL 을 순차로 돌리고, 마지막에 이전 단계 체크포인트를 교사로 쓰는 on-policy cross-stage distillation 으로 망각을 막는다. Reasoning RL 은 GRPO+IcePop(KL 제거)이며, DSA 인덱서의 top-k(k=2048) 선택이 학습·추론 사이에서 어긋나면 RL 이 붕괴하므로 비결정적 CUDA/TileLang top-k 대신 결정적 `torch.topk` 를 쓰고 인덱서 파라미터를 얼린다. RL 프레임워크는 slime 으로, HTTP 기반 롤아웃 서버, FP8 롤아웃, MTP, [프리필-디코드 분리](../concepts/prefill-and-decode.md), EP64·DP64(8노드) DP-attention 으로 꼬리 지연을 줄이고 heartbeat 기반 장애 감지로 불량 서버를 라우터에서 제거한다.

Agentic RL 은 [비동기 RL 학습](../concepts/asynchronous-rl-training.md)으로 설계됐다. 학습·추론 엔진을 서로 다른 GPU 에 두고, 추론 엔진이 궤적을 계속 생성하다 임계치에 이르면 트레이너로 넘기며, K 번 갱신마다 가중치를 롤아웃 엔진에 밀어 넣고 옵티마이저를 리셋한다. 중앙 Multi-Task Rollout Orchestrator 가 태스크별 마이크로서비스를 등록·스케줄링한다. 안정화 장치로는 재토큰화 불일치를 없애는 Token-in-Token-out(TITO) 게이트웨이, 과거 정책 체크포인트 없이 롤아웃 log-prob 을 행동 정책으로 쓰는 양측 토큰 마스킹 중요도 샘플링, 너무 오래된 정책 버전의 궤적과 샌드박스 붕괴 샘플 제거가 있다. 같은 롤아웃의 요청을 일관 해싱으로 같은 DP 랭크에 보내는 DP-aware 라우팅으로 [KV 캐시](../concepts/kv-cache.md) 재사용을 유지한다.

**국산 칩 서빙.** Ascend Atlas 를 사례로, 어텐션·MLP 는 W8A8, MoE 전문가는 W4A8 로 [양자화](../concepts/quantization.md)해 모델을 Atlas 800T A3 한 대에 올리고, Lightning Indexer·Sparse Flash Attention·MLAPO(소형 연산 13개 융합) [커널 융합](../concepts/kernel-fusion.md)과 vLLM-Ascend·SGLang 의 비동기 스케줄링·프리픽스 캐시·DP+EP·MTP 를 적용했다.

## 핵심 기여

- dense MLA 모델을 20B 토큰 수준의 짧은 연속 학습으로 DSA 희소 어텐션 모델로 바꾸는 레시피와, 장문맥 효율 어텐션 대안들의 정량 비교.
- Muon Split·MLA-256·공유 파라미터 MTP 등 하드웨어 루프라인과 디코딩 비용을 의식한 아키텍처 조정.
- 파이프라인·ZeRO2·옵티마이저·활성값 오프로딩을 묶은 대형 MoE 학습 메모리 최적화.
- 학습·추론 분리, TITO, 결정적 top-k, DP-aware 라우팅 등 비동기 에이전트 RL 을 실제로 안정화하는 시스템 설계와 1만 개 이상의 검증 가능한 SWE 환경.
- 7개 국산 칩 플랫폼에 대한 풀스택 적응.

## 결과

- **DSA 전환**: 128K 장문맥 벤치마크에서 DSA 모델이 MLA 와 비슷했다(MV-NIAH 97.0 vs 95.5, SQuAD 86.0 vs 79.7, HotpotQA 63.0 vs 66.3). 논문은 DSA 가 긴 시퀀스에서 어텐션 연산을 약 1.5–2배 줄인다고 적는다. GLM-4.7-Flash 소규모 실험에서 150B 토큰 joint 학습 후 RULER@128K 손실은 0.35점이었다.
- **대안 비교(GLM-9B, 190B 토큰·64K 연속 학습)**: 고정 SWA 인터리브는 RULER@128K 에서 −30.35, 검색 기반 SWA 패턴은 −5.69, SimpleGDN 은 −8.25 로 정보 손실이 남았다.
- **MTP**: 4 스텝 추측 시 수용 길이가 DeepSeek-V3.2 의 2.55 대비 2.76 (비공개 프롬프트 세트).
- **에이전트 추론**: BrowseComp 에서 keep-recent-k(k=5)가 55.3%→62.0%, 계층적 문맥 관리로 75.9.
- **벤치마크**: SWE-bench Verified 77.8, Terminal-Bench 2.0 56.2(검증판 60.7), HLE w/ tools 50.4, Vending-Bench 2 $4,432. ARC 8개 벤치마크 평균으로 GLM-4.7 대비 약 20% 향상이며 Artificial Analysis Intelligence Index v4.0 에서 50점을 기록했다.
- **서빙**: Ascend 단일 국산 노드에서 해외 듀얼 GPU 클러스터와 비슷한 성능, 장문맥 시나리오에서 배포 비용 50% 절감(구체 GPU·워크로드는 명시되지 않음).
- 오케스트레이터는 1k 이상의 동시 롤아웃을 지원한다.

## 한계와 시사점

비동기 RL 인프라의 GPU 활용률·처리량 향상은 정성적으로만 서술되고 동기식 대비 수치가 없다. 국산 칩 결과도 비교 대상 하드웨어와 측정 조건이 불명확하다. 레이어 수(본문 80, 표 10 의 dense 3+MoE 75)처럼 서술 간 불일치도 있다. 에이전트 평가에서는 CC-Bench-V2 의 ISR·연쇄 태스크에서 Claude Opus 4.5 와의 격차가 남아 있고, SWE-rebench 에서는 42.1% 로 독점 모델보다 낮다.

인프라 관점의 시사점은 세 가지다. 첫째, 희소 어텐션은 처음부터 학습하지 않고 dense 체크포인트에서 짧은 연속 학습으로 도입할 수 있다. 둘째, RL 에서는 top-k 연산의 결정성처럼 커널 수준 세부가 학습-추론 일관성을 통해 학습 안정성을 직접 좌우한다(MoE 라우팅 재생과 같은 문제). 셋째, 장기 에이전트 RL 은 처리량보다 꼬리 지연이 목표가 되므로 PD 분리·MTP·FP8·KV 친화 라우팅 같은 서빙 기법이 RL 인프라의 핵심 부품이 된다. 이는 [MiniMax-M4](../systems/minimax-m4.md) 같은 하드웨어 제약형 모델 설계, [DeepSeek-R1](deepseek-r1.md) 류의 대규모 RL 과 같은 흐름에 놓인다.

## 관련 항목

- [전문가 혼합 (Mixture-of-Experts)](../concepts/mixture-of-experts.md)
- [희소 어텐션 (Sparse Attention)](../concepts/sparse-attention.md)
- [LLM 강화학습 (Reinforcement Learning for LLMs)](../concepts/llm-reinforcement-learning.md)
- [추측 디코딩 (Speculative Decoding)](../concepts/speculative-decoding.md)
- [프리필과 디코드 (Prefill and Decode)](../concepts/prefill-and-decode.md)
- [파이프라인 병렬 (Pipeline Parallelism)](../concepts/pipeline-parallelism.md)
- [양자화 (Quantization)](../concepts/quantization.md)
- [MiniMax-M4: Scaling Model Intelligence Under Compute Constraints](../systems/minimax-m4.md)
- [비동기 강화학습 학습 (Asynchronous RL Training)](../concepts/asynchronous-rl-training.md)
- [멀티 잠재 어텐션 (Multi-head Latent Attention)](../concepts/multi-latent-attention.md)

## 참고문헌

- GLM-5 Team (2026). *GLM-5: from Vibe Coding to Agentic Engineering*. arXiv preprint. arXiv:2602.15763 — https://arxiv.org/abs/2602.15763

## 관련 논문

- [Generative Curation Yields Bigger and Better Data for Pretraining LLMs](generative-curation.md) — 규칙 기반 추출기·필터 체인이 웹 데이터를 잘못 버리거나 망가뜨리는 문제를, LLM 이 자연어 명세(spec)대로 원시 HTML 을 걸러 학습 텍스트로 바꾸는 Generative Curation 과 이를 FastText·소형 트랜스포머·ModernBERT·Rust 추출기 캐스케이드로 증류해 웹 규모로 돌리는 방식으로 해결하고, 17.1T 토큰 Atlantic-CC 를 공개한 연구.
