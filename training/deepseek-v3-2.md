---
type: Research Paper
title: "DeepSeek-V3.2: Pushing the Frontier of Open Large Language Models"
description: 장문맥 효율과 오픈 모델의 추론·에이전트 성능 격차를 줄이기 위해, 경량 인덱서가 top-k 토큰을 고르는 DeepSeek Sparse Attention(DSA)을 계속 학습으로 도입하고, Keep Routing 등 MoE RL 안정화 장치로 사전학습 비용의 10% 를 넘는 RL 을 돌리며 대규모 합성 에이전트 과제로 후학습한 모델 보고서다.
tags: [ai-infra, sparse-attention, mixture-of-experts, reinforcement-learning, long-context, agentic-ai, rl-stability, continued-pretraining]
authors: [DeepSeek-AI]
year: 2025
venue: arXiv preprint
must_read: false
arxiv: "2512.02556"
resource: https://arxiv.org/abs/2512.02556
source_pdf: sources/pdf/deepseek-v3-2.pdf
source_sha256: 2bec0671778769c159ec389412727d1f3d4889fe1c71564b61edaa24705bd17b
generated_by: Claude Code (scheduled inbox ingest)
timestamp: "2026-12-11"
---

# DeepSeek-V3.2: Pushing the Frontier of Open Large Language Models

> 📄 원문: [PDF](../sources/pdf/deepseek-v3-2.pdf) · [arXiv:2512.02556](https://arxiv.org/abs/2512.02556) · 게재처: arXiv preprint · Claude 자동 작성 노트 — 수치·주장은 원문으로 확인

> 게재처 근거: “arXiv:2512.02556v1 [cs.CL] 2 Dec 2025”

**한 줄 요약:** 장문맥 효율과 오픈 모델의 추론·에이전트 성능 격차를 줄이기 위해, 경량 인덱서가 top-k 토큰을 고르는 DeepSeek Sparse Attention(DSA)을 계속 학습으로 도입하고, Keep Routing 등 MoE RL 안정화 장치로 사전학습 비용의 10% 를 넘는 RL 을 돌리며 대규모 합성 에이전트 과제로 후학습한 모델 보고서다.

## 문제

저자들은 최근 몇 달 사이 폐쇄형 모델과 오픈 모델의 성능 격차가 좁혀지기는커녕 벌어지고 있다고 보고, 오픈 모델이 복잡한 과제에서 뒤처지는 원인을 세 가지로 진단한다. (1) 구조 측면에서 바닐라 어텐션에 의존해 긴 시퀀스의 효율이 크게 떨어지고, 이것이 배포와 후학습(긴 롤아웃을 만드는 RL) 모두의 장애물이 된다. (2) 후학습 단계에 투입하는 연산량이 부족해 어려운 과제 성능이 제한된다. (3) 에이전트 상황에서 일반화와 지시 따르기 능력이 폐쇄형 모델에 뒤진다. DeepSeek-V3.2 는 이 세 가지를 각각 효율적인 희소 어텐션, 안정적으로 확장 가능한 RL 프로토콜, 대규모 에이전트 과제 합성 파이프라인으로 해결하려는 기술 보고서다.

## 방법

**DeepSeek Sparse Attention(DSA).** V3.2 의 구조는 DeepSeek-V3.2-Exp 와 같고, 직전 버전 DeepSeek-V3.1-Terminus 대비 유일한 구조 변경은 계속 학습(continued training)으로 도입한 DSA 다. DSA 는 두 부분으로 이뤄진다. **lightning indexer** 는 쿼리 토큰 h_t 와 앞선 토큰 h_s 사이의 인덱스 점수를 I_{t,s} = Σ_j w_{t,j}·ReLU(q_{t,j}·k_s) 로 계산한다. 인덱서 헤드 수가 적고 FP8 로 구현할 수 있으며, 처리량을 위해 활성화 함수로 ReLU 를 쓴다. 이어 **fine-grained token selection** 이 쿼리마다 인덱스 점수 top-k 에 해당하는 KV 엔트리만 꺼내 그 위에서만 어텐션을 계산한다([희소 어텐션](../concepts/sparse-attention.md)). V3.1-Terminus 에서 이어 학습하려고 DSA 를 MLA 위에 얹었는데, 커널 수준에서 KV 엔트리를 여러 쿼리가 공유해야 효율이 나오므로 MLA 의 **MQA 모드**(잠재 벡터 하나를 쿼리 토큰의 모든 헤드가 공유)로 구현했다([MLA](../concepts/multi-latent-attention.md)). V3.1-Terminus 는 학습·프리필에 MHA 모드, 디코딩에 MQA 모드를 썼다.

**계속 사전학습(2단계).** 컨텍스트를 128K 로 확장한 V3.1-Terminus 체크포인트에서 시작하며, 데이터 분포는 V3.1-Terminus 의 128K 확장 데이터와 같다. (a) Dense warm-up: dense 어텐션을 유지하고 인덱서 외 모든 파라미터를 고정한다. 메인 어텐션 점수를 전체 헤드에 대해 더한 뒤 시퀀스 축으로 L1 정규화한 분포를 목표로, 인덱서 출력과의 KL 손실을 최소화한다. 학습률 1e-3, 1000 스텝, 스텝당 128K 토큰 시퀀스 16개로 총 2.1B 토큰이다. (b) Sparse training: top-k 선택을 켜고 모든 파라미터를 학습하되, 인덱서 KL 은 선택된 토큰 집합 위에서만 계산한다. 인덱서 입력을 계산 그래프에서 분리(detach)해 인덱서는 KL 손실로만, 메인 모델은 언어 모델링 손실로만 갱신한다. 학습률 7.3e-6, 쿼리당 2048 개 KV 토큰 선택, 15000 스텝, 스텝당 128K 시퀀스 480개로 총 943.7B 토큰이다. 후학습도 같은 방식의 희소 어텐션을 쓴다.

**RL 확장 레시피.** 후학습은 V3.2-Exp 와 같은 파이프라인이다. 수학·프로그래밍·일반 논리 추론·일반 에이전트·에이전트 코딩·에이전트 검색 6개 도메인 전문가 모델을 각각 대규모 RL 로 학습해 그 데이터로 증류하고(specialist distillation), 추론·에이전트·사람 정렬을 하나의 RL 단계로 합친 mixed RL 을 수행한다. 알고리즘은 GRPO 이고([LLM 강화학습](../concepts/llm-reinforcement-learning.md)), 추론·에이전트 과제에는 규칙 기반 결과 보상·길이 페널티·언어 일관성 보상을, 일반 과제에는 프롬프트별 루브릭을 쓰는 생성형 보상 모델을 쓴다. RL 연산 예산은 사전학습 비용의 10% 를 넘는다. 대규모 RL 을 안정화하는 장치는 네 가지다. ① **Unbiased KL Estimate**: K3 추정기를 현재·이전 정책의 importance ratio 로 보정해 KL 그래디언트를 비편향으로 만들고, π_θ ≪ π_ref 인 토큰에 무한정 큰 가중치가 실리는 문제를 없앤다. ② **Off-Policy Sequence Masking**: 큰 롤아웃 배치를 여러 미니배치로 나눠 갱신하며 생기는 off-policy 성과, 추론 프레임워크와 학습 프레임워크의 구현 차이를 함께 다루기 위해, 추론 엔진이 반환한 샘플링 확률과 현재 정책 사이 KL 이 임계값 δ 를 넘는 **음의 advantage 시퀀스**만 손실에서 가린다. ③ **Keep Routing**: 같은 입력이라도 추론·학습 프레임워크에서 전문가 라우팅이 달라지면 활성 파라미터 부분공간이 급변해 최적화가 불안정해지므로, 샘플링 때의 라우팅 경로를 저장해 학습에서도 강제한다([MoE](../concepts/mixture-of-experts.md)). DeepSeek-V3-0324 부터 쓰였고 MoE RL 안정성에 결정적이었다고 한다. ④ **Keep Sampling Mask**: top-p/top-k 절단 마스크를 저장해 π_θ 에도 적용, 두 정책의 행동 공간을 일치시킨다.

**도구 사용 속 사고.** [DeepSeek-R1](deepseek-r1.md) 처럼 두 번째 메시지가 오면 추론 내용을 버리는 방식은 도구 호출마다 문제를 다시 추론하게 해 토큰을 낭비한다. V3.2 는 새 **사용자 메시지**가 들어올 때만 과거 추론을 지우고, 도구 출력만 추가될 때는 추론을 유지하며, 추론을 지우더라도 도구 호출·결과 이력은 남긴다. cold start 는 추론 데이터와 비추론 에이전트 데이터를 시스템 프롬프트로 결합해 만든다. 에이전트 RL 과제는 코드 에이전트 24,667개(실제 환경·추출 프롬프트), 검색 에이전트 50,275개(실제 환경·합성 프롬프트), 일반 에이전트 4,417개(합성 환경·합성 프롬프트), 코드 인터프리터 5,908개다. 일반 에이전트는 환경 합성 에이전트가 bash·검색 도구로 데이터베이스를 채우고, 과제별 도구와 "풀기는 어렵지만 검증은 쉬운" 과제·검증 함수를 반복 생성한 뒤, V3.2 로 RL 을 돌려 pass@100 이 0 이 아닌 것만 남겨 1,827개 환경을 얻었다. 코드 에이전트 환경은 GitHub issue–PR 쌍에서 자동 구축하며, gold patch 적용 시 F2P 테스트가 1개 이상이고 P2F 가 0 일 때만 성공으로 친다.

**Speciale 변형.** 추론 데이터만으로 길이 페널티를 줄여 RL 하고 DeepSeekMath-V2 의 데이터·보상을 더한 고연산 실험 모델이다.

## 핵심 기여

- 인덱서 warm-up → 희소 학습의 2단계 계속 학습으로 기존 dense 체크포인트를 성능 저하 없이 희소 어텐션 모델로 전환하는 실용 레시피. 메인 모델의 핵심 어텐션 복잡도를 O(L²)에서 O(Lk)로 낮춘다.
- MoE 정책 RL 에서 학습·추론 엔진 불일치를 다루는 구체적 안정화 장치(Keep Routing, Keep Sampling Mask, off-policy 시퀀스 마스킹, 비편향 KL).
- 사전학습 비용의 10% 를 넘는 후학습 연산 투입과, 1,800개 이상 환경·85,000개 이상 복잡 프롬프트를 만든 에이전트 과제 합성 파이프라인.
- 도구 호출 시나리오용 사고(thinking) 컨텍스트 관리 규칙.

## 결과

**효율.** 인덱서는 여전히 O(L²)이지만 V3.1-Terminus 의 MLA 보다 연산이 훨씬 적다. H800 GPU 에 배포한 실제 서비스를 벤치마크해 GPU 시간당 2 USD 로 환산한 백만 토큰당 비용(그림 3)을 보면, V3.1-Terminus 는 토큰 위치가 뒤로 갈수록 프리필·디코딩 비용이 가파르게 늘지만 V3.2 는 완만하게 늘어 128K 까지의 장문맥에서 큰 차이가 난다. 짧은 시퀀스 프리필은 DSA 를 흉내 내는 masked MHA 모드로 처리해 효율을 높였다. 품질 동등성 측면에서, 2025년 9월 표준 벤치마크에서 V3.2-Exp 는 V3.1-Terminus 대비 단문·장문 모두 실질적 저하가 없었고, ChatbotArena Elo(2025-11-10 평가)도 거의 같았으며, AA-LCR 에서는 추론 모드로 4점 높았다.

**벤치마크(온도 1.0, 컨텍스트 128K).** V3.2-Thinking 은 AIME 2025 93.1, HMMT Feb 2025 92.5, LiveCodeBench 83.3, Codeforces 2386, SWE-Verified 73.1, Terminal Bench 2.0 46.4(Claude Code 프레임워크), τ²-bench 80.3, MCP-Universe 45.9, Tool-Decathlon 35.2 를 기록했다. 같은 표에서 GPT-5-High 의 AIME 는 94.6, Gemini-3.0-Pro 는 95.0 이다. Speciale 은 AIME 96.0, HMMT Feb 99.2, Codeforces 2701 이며, IMO 2025 35/42, CMO 2025 102/126, IOI 2025 492/600, ICPC WF 2025 10/12 로 모두 금메달 수준이다(ICPC WF 2위, IOI 10위). 다만 AIME 평균 출력 토큰은 Speciale 23k, V3.2-Thinking 16k, Gemini-3.0-Pro 15k 로 토큰 효율이 떨어진다.

**합성 에이전트 과제.** 일반 합성 과제 50개 표본에서 V3.2-Exp 의 pass@1 은 12%, GPT-5-Thinking 은 62% 로 충분히 어렵다. V3.2-SFT 에 합성 데이터만으로 non-thinking RL 을 하면 τ²-bench·MCP-Mark·MCP-Universe 가 크게 오르지만, 코드·검색 환경만으로 RL 한 V3.2-Exp 는 이들 벤치마크에서 오르지 않았다.

**검색 에이전트 컨텍스트 관리.** BrowseComp 테스트 케이스의 약 20% 이상이 128K 를 넘는다. 컨텍스트 사용량이 80% 를 넘을 때 Summary·Discard-75%·Discard-all 전략을 적용하면, 컨텍스트 관리 없는 51.4 에서 Discard-all 이 67.6 까지 오르며, N 개 궤적 중 스텝이 가장 적은 것을 고르는 병렬 확장 기준선과 비슷한 점수를 훨씬 적은 스텝으로 얻는다.

## 한계와 시사점

저자들은 총 학습 FLOPs 가 적어 세계 지식의 폭이 선두 폐쇄형 모델보다 부족하고, 같은 품질을 내려면 더 긴 생성 궤적이 필요하며, 복잡한 과제 해결 능력도 여전히 뒤진다고 인정한다. MCP 벤치마크에서는 중복 자기 검증으로 궤적이 128K 를 넘어 성능이 깎였고, Roo Code·Terminus 처럼 도구 상호작용을 사용자 메시지로 흉내 내는 프레임워크는 사고 유지 규칙의 이점을 받지 못한다. DSA 의 효율은 서비스 비용 곡선으로만 제시되고 커널 수준의 처리량·지연 분해는 없다. 인프라 관점의 시사점은 두 가지다. 첫째, 경량 인덱서 + top-k 희소 어텐션을 기존 MLA 모델에 계속 학습으로 접붙여 장문맥 프리필·디코딩 비용을 낮출 수 있다는 점은 [DeepSeek-V4.1-Flash](../inference/deepseek-v4-1-flash.md) 의 KV 압축이나 [MiniMax Sparse Attention](../inference/minimax-sparse-attention.md) 같은 인덱서 기반 설계와 이어진다. 둘째, 대규모 MoE RL 에서는 알고리즘 자체보다 롤아웃 엔진과 학습 엔진 사이의 라우팅·샘플링 마스크·확률 불일치를 맞추는 시스템 수준의 정합성이 안정성을 좌우한다. 장문맥 효율이 긴 롤아웃 RL 과 에이전트 추론에 쓸 연산 예산의 기반이 된다는 점에서, 어텐션 효율과 후학습 확장이 한 축으로 묶여 있음을 보여 준다.

## 관련 항목

- [희소 어텐션 (Sparse Attention)](../concepts/sparse-attention.md)
- [전문가 혼합 (Mixture-of-Experts)](../concepts/mixture-of-experts.md)
- [LLM 강화학습 (Reinforcement Learning for LLMs)](../concepts/llm-reinforcement-learning.md)
- [KV 캐시 압축 (KV Cache Compression)](../concepts/kv-cache-compression.md)
- [DeepSeek-R1: Incentivizing Reasoning Capability in LLMs via Reinforcement Learning](deepseek-r1.md)
- [DeepSeek-V4.1-Flash: Pushing the Limits of KV Cache Compression](../inference/deepseek-v4-1-flash.md)
- [MiniMax Sparse Attention](../inference/minimax-sparse-attention.md)
- [멀티 잠재 어텐션 (Multi-head Latent Attention)](../concepts/multi-latent-attention.md)

## 참고문헌

- DeepSeek-AI (2025). *DeepSeek-V3.2: Pushing the Frontier of Open Large Language Models*. arXiv preprint. arXiv:2512.02556 — https://arxiv.org/abs/2512.02556

## 관련 논문

- [Generative Curation Yields Bigger and Better Data for Pretraining LLMs](generative-curation.md) — 규칙 기반 추출기·필터 체인이 웹 데이터를 잘못 버리거나 망가뜨리는 문제를, LLM 이 자연어 명세(spec)대로 원시 HTML 을 걸러 학습 텍스트로 바꾸는 Generative Curation 과 이를 FastText·소형 트랜스포머·ModernBERT·Rust 추출기 캐스케이드로 증류해 웹 규모로 돌리는 방식으로 해결하고, 17.1T 토큰 Atlantic-CC 를 공개한 연구.
