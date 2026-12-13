---
type: Research Paper
title: "DeepSeek-R1: Incentivizing Reasoning Capability in LLMs via Reinforcement Learning"
description: 사람이 주석한 추론 궤적 없이 LLM 의 추론 능력을 키우기 위해, DeepSeek-V3-Base 에 규칙 기반 정답 보상과 GRPO 로 대규모 강화학습을 적용하고(R1-Zero) cold-start SFT·리젝션 샘플링·선호 보상을 더한 다단계 파이프라인(R1)과 전용 RL 인프라를 제시한 논문이다.
tags: [ai-infra, reinforcement-learning, grpo, reasoning, chain-of-thought, rl-infrastructure, distillation, mixture-of-experts]
authors: [DeepSeek-AI]
year: 2025
venue: Nature 2025
venue_tier: top-tier
must_read: true
arxiv: "2501.12948"
resource: https://arxiv.org/abs/2501.12948
source_pdf: sources/pdf/deepseek-r1.pdf
source_sha256: b191b0a365a64b4ab2791d117069ed17a2933d03554a662ced58b37df52018f4
generated_by: Claude Code (scheduled inbox ingest)
timestamp: "2026-12-11"
---

# ⭐ DeepSeek-R1: Incentivizing Reasoning Capability in LLMs via Reinforcement Learning

> ⭐ **필독 (MUST-READ)** · 탑티어 학회 게재: **Nature 2025**

> 📄 원문: [PDF](../sources/pdf/deepseek-r1.pdf) · [arXiv:2501.12948](https://arxiv.org/abs/2501.12948) · 게재처: Nature 2025 · Claude 자동 작성 노트 — 수치·주장은 원문으로 확인

> 게재처 근거: 사용자 확인 — Nature 게재. 첨부 PDF 는 arXiv 판(“arXiv:2501.12948v2 [cs.CL] 4 Jan 2026”)이라 PDF 에는 게재 표기가 없다.

**한 줄 요약:** 사람이 주석한 추론 궤적 없이 LLM 의 추론 능력을 키우기 위해, DeepSeek-V3-Base 에 규칙 기반 정답 보상과 GRPO 로 대규모 강화학습을 적용하고(R1-Zero) cold-start SFT·리젝션 샘플링·선호 보상을 더한 다단계 파이프라인(R1)과 전용 RL 인프라를 제시한 논문이다.

## 문제

LLM 의 추론 능력은 사전학습 규모를 키우거나, 연쇄 사고(CoT) 프롬프팅, 혹은 사람이 작성한 다단계 추론 궤적으로 후학습(SFT)하는 방식으로 끌어올려 왔다. 저자들은 이 방식이 사람이 주석한 추론 궤적에 의존하기 때문에 확장성이 떨어지고 인지적 편향이 들어가며, 모델이 사람의 사고 과정을 따라 하도록 묶여 있어 **성능이 사람 예시에 의해 상한**된다고 지적한다. 핵심 질문은 사람의 추론 시연 없이, 정답 여부만 알려 주는 [강화학습](../concepts/llm-reinforcement-learning.md)만으로 추론 능력을 스스로 발달시킬 수 있느냐다.

## 방법

**DeepSeek-R1-Zero — SFT 없는 순수 RL.** DeepSeek-V3-Base 에 SFT 단계를 건너뛰고 바로 GRPO(Group Relative Policy Optimization)를 적용한다. GRPO 는 질문마다 이전 정책에서 출력 G 개를 샘플링하고, 그룹 보상의 평균·표준편차로 정규화한 값을 advantage 로 써서 PPO 식 클리핑 목적함수와 참조 정책에 대한 KL 페널티를 최적화한다. PPO 와 달리 별도의 가치(critic) 모델이 필요 없다. 보상은 **규칙 기반**으로만 준다: 정확도 보상(수학은 지정 형식의 최종 답을 규칙으로 검증, 코드는 컴파일러와 테스트 케이스로 채점)과 형식 보상(추론을 `<think>` 태그 안에 쓰도록)을 같은 가중치로 더한다. 대규모 RL 에서 신경망 보상 모델은 reward hacking 에 취약하고 재학습 비용이 크다는 이유로 추론 과제에는 쓰지 않는다. 프롬프트 템플릿은 "추론 후 답" 구조만 강제하고 내용상의 편향은 넣지 않는다.

학습 설정: 학습률 3e-6, KL 계수 0.001, 롤아웃 온도 1, 질문당 16개 출력, 최대 길이는 8.2k 스텝 전 32,768 토큰·이후 65,536 토큰, 총 10,400 스텝(1.6 에폭). 스텝당 질문 32개로 배치 512, 400 스텝마다 참조 모델을 최신 정책으로 교체한다. 롤아웃 한 번에 8,192개 출력을 만들어 16개 미니배치로 나눠 내부 에폭 1회만 학습한다.

**DeepSeek-R1 — 다단계 파이프라인.** R1-Zero 의 낮은 가독성과 영어·중국어 언어 혼합, 추론 외 영역의 약점을 보완하려고 네 단계를 거친다. (1) 대화형 사고 과정을 담은 수천 건의 cold-start 장문 CoT 데이터로 SFT(Dev1). (2) 규칙 보상에 CoT 내 목표 언어 단어 비율인 **언어 일관성 보상**을 더한 1차 RL(Dev2, GRPO 클립 비율 ε=10). (3) 리젝션 샘플링으로 만든 추론 데이터와 비추론 데이터를 합친 2차 SFT(Dev3). (4) 추론 데이터에는 규칙 보상, 일반 데이터에는 helpful 보상 모델(선호 쌍 66,000개)과 safety 보상 모델(프롬프트 106,000개)을 쓰는 2차 RL — 온도 0.7, 1,700 스텝이며 선호 기반 보상은 마지막 400 스텝에만 넣는다.

**RL 인프라(부록 B.1).** 프레임워크는 네 모듈로 분리된다. ① Rollout: 프롬프트를 여러 [vLLM](../tools/vllm.md) 워커에 고르게 나눠 응답을 샘플링하며, DeepSeek-V3 MoE 를 위해 노드 간 [전문가 병렬](../concepts/expert-parallelism.md)과 핫스팟 전문가 중복 배치로 부하를 맞추고, MTP(Multi-Token Prediction) 모듈로 자기 [추측 디코딩](../concepts/speculative-decoding.md)을 해 가장 긴 샘플의 완료 시간을 줄인다. ② Inference: 보상 모델·참조 모델 순전파. ③ Rule-based Reward: 코드 실행기·답 비교기·형식 검사기를 통합 인터페이스로 묶고, 비동기 스케줄링으로 Rollout·Inference 와 겹쳐 지연을 숨긴다. ④ Training: 전역 배치를 길이순 정렬해 [데이터 병렬](../concepts/data-parallelism.md) 그룹에 나누고, 프로세스 안에서 Best-Fit 으로 고정 길이 청크에 패킹한 뒤 프로세스 간 청크 수를 맞춰 패딩 낭비와 부하 불균형을 줄이며, DualPipe 로 [파이프라인 병렬](../concepts/pipeline-parallelism.md)을 한다. 규칙 보상 모듈을 뺀 각 모듈이 끝나면 모델을 VRAM 에서 시스템 메모리나 디스크로 내려 다음 단계에 VRAM 을 비워 준다.

**증류.** R1 이 생성한 800,000개 샘플로 Qwen·Llama 베이스 모델을 SFT 만으로 미세조정한다(RL 단계 없음).

## 핵심 기여

- 사람의 추론 궤적 없이 결과 기반 규칙 보상 RL 만으로 긴 CoT, 자기 검증, 반성, 대안 탐색 같은 추론 행동이 창발함을 대규모로 보였다. 학습 중 "wait" 사용이 급증하는 "aha moment" 를 관찰했다.
- R1-Zero 의 가독성·언어 혼합 문제를 cold-start SFT, 언어 일관성 보상, 리젝션 샘플링, 선호 보상 RL 로 해결하는 다단계 파이프라인을 제시했다.
- 롤아웃·추론·규칙 보상·학습을 분리하고 서빙 엔진, 전문가 병렬, 추측 디코딩, 비동기 보상 계산, 길이 기반 패킹, VRAM 오프로딩을 결합한 RL 인프라를 공개했다.
- 대형 추론 모델의 출력을 증류하면 소형 모델이 같은 크기에서 직접 RL 한 모델보다 낫다는 점과, PRM·MCTS 실패 경험을 공유했다.

## 결과

- **R1-Zero**: AIME 2024 평균 pass@1 이 학습 중 15.6% 에서 77.9% 로 올랐고, self-consistency(cons@16)로 86.7% 에 달했다. 응답 길이는 학습 내내 증가했으며 최대 길이를 늘린 8.2k 스텝에서 성능과 길이가 함께 크게 뛰었다.
- **단계별(Table 3)**: AIME 2024 pass@1 은 R1-Zero 77.9 → Dev1 59.0(cold-start 데이터가 적어 하락) → Dev2 74.0 → Dev3 78.1 → R1 79.8. AlpacaEval 2.0 은 24.7(R1-Zero) → 87.6(R1), ArenaHard 는 53.6 → 92.3 이며, 마지막 RL 단계에서 Dev3 대비 AlpacaEval 2.0 이 25%, ArenaHard 가 17% 개선됐다.
- **다른 모델과 비교(Table 8, R1 은 활성 37B·전체 671B MoE)**: AIME 2024 79.8(OpenAI o1-1217 79.2), MATH-500 97.3(96.4), LiveCodeBench 65.9(63.4), Codeforces 레이팅 2029(2061), GPQA Diamond 71.5(75.7), SWE Verified 49.2(48.9), Aider-Polyglot 53.3(61.7).
- **GRPO vs PPO(부록, DeepSeek-Coder-V2-Lite 16B MoE·활성 2.4B, MATH)**: GAE λ=0.95 인 PPO 는 GRPO 보다 상당히 낮았고, λ=1.0 으로 조정하면 GRPO 에 근접했다. 저자들은 하이퍼파라미터 탐색 비용과 가치 모델의 메모리·연산 부담 때문에 GRPO 가 더 실용적이라고 본다.
- **학습 비용(H800 대여가 GPU 시간당 $2 가정)**: R1-Zero 는 64×8 H800 으로 약 198시간(101K GPU 시간), R1 은 같은 GPU 로 약 80시간(41K GPU 시간), SFT 데이터 생성 5K GPU 시간으로 총 147K H800 GPU 시간·$294K 이다. 사전 실험은 A100 에서 30B 모델로 했다.
- **증류(Table 15)**: R1-Distill-Qwen-1.5B 가 AIME 2024 pass@1 28.9 로 GPT-4o-0513(9.3)·Claude-3.5-Sonnet-1022(16.0)를 넘었고, R1-Distill-Qwen-32B 는 72.6, R1-Distill-Llama-70B 는 70.0 이었다. 같은 Qwen2.5-32B 베이스에 10K 스텝 넘게 RL 만 한 Qwen2.5-32B-Zero 는 47.0 으로 증류 모델(72.6)보다 크게 낮았다.

## 한계와 시사점

- **역량 한계**: 구조화 출력과 도구 사용(검색 엔진·계산기)이 미흡하고, 쉬운 질문에도 과도하게 추론하는 토큰 비효율이 남아 있다. 중국어·영어 외 질의에서 언어 혼합이 생기고, few-shot 프롬프트에서 성능이 떨어져 zero-shot 사용을 권한다. 소프트웨어 엔지니어링 과제는 평가 시간이 길어 대규모 RL 을 적용하지 못해 DeepSeek-V3 대비 개선이 크지 않다.
- **보상 신뢰성**: 순수 RL 은 신뢰할 만한 검증기에 달려 있다. helpful 보상 모델로 오래 학습하면 보상 점수는 오르는데 CodeForces 성능은 떨어지는 reward hacking 이 관찰됐고, 그래서 선호 보상은 마지막 수백 스텝에만 쓴다. 글쓰기처럼 검증기를 만들기 어려운 과제로 순수 RL 을 확장하는 것은 열린 문제다.
- **베이스 모델 용량**: 7B dense·16B MoE 에서는 응답이 길어질수록 반복에 빠져 AIME 개선이 없었고, 32B dense·230B MoE·671B MoE 에서야 순수 RL 의 효과가 나타났다.
- **실패한 시도**: 과정 보상 모델(PRM)은 단계 정의·단계 정오 판정이 어렵고 reward hacking 을 낳으며, MCTS 는 토큰 공간이 너무 넓고 세밀한 가치 모델 학습이 어려워 자기 탐색으로 반복 개선하는 데 실패했다.
- **인프라 시사점**: 최대 32K~64K 토큰의 긴 롤아웃이 RL 스텝을 지배하므로, 추론 RL 학습은 사실상 **추론 서빙 시스템을 학습 루프 안에 넣는 문제**가 된다. 서빙 엔진·추측 디코딩·전문가 병렬로 롤아웃 꼬리 지연을 줄이고, CPU 쪽 보상 계산을 비동기로 겹치며, 단계마다 모델을 VRAM 에서 내리고 올리는 설계는 이후 대규모 LLM RL 시스템의 기본 구성 요소를 보여 준다.

## 관련 항목

- [vLLM](../tools/vllm.md)
- [전문가 병렬 (Expert Parallelism)](../concepts/expert-parallelism.md)
- [추측 디코딩 (Speculative Decoding)](../concepts/speculative-decoding.md)
- [파이프라인 병렬 (Pipeline Parallelism)](../concepts/pipeline-parallelism.md)
- [데이터 병렬 (Data Parallelism)](../concepts/data-parallelism.md)
- [AI 인프라 지도 (Overview)](../concepts/ai-infra-overview.md)
- [LLM 강화학습 (Reinforcement Learning for LLMs)](../concepts/llm-reinforcement-learning.md)

## 참고문헌

- DeepSeek-AI (2025). *DeepSeek-R1: Incentivizing Reasoning Capability in LLMs via Reinforcement Learning*. Nature. arXiv:2501.12948 — https://arxiv.org/abs/2501.12948

## 관련 논문

- [DeepSeek-V3.2: Pushing the Frontier of Open Large Language Models](deepseek-v3-2.md) — 장문맥 효율과 오픈 모델의 추론·에이전트 성능 격차를 줄이기 위해, 경량 인덱서가 top-k 토큰을 고르는 DeepSeek Sparse Attention(DSA)을 계속 학습으로 도입하고, Keep Routing 등 MoE RL 안정화 장치로 사전학습 비용의 10% 를 넘는 RL 을 돌리며 대규모 합성 에이전트 과제로 후학습한 모델 보고서다.
- [Generative Curation Yields Bigger and Better Data for Pretraining LLMs](generative-curation.md) — 규칙 기반 추출기·필터 체인이 웹 데이터를 잘못 버리거나 망가뜨리는 문제를, LLM 이 자연어 명세(spec)대로 원시 HTML 을 걸러 학습 텍스트로 바꾸는 Generative Curation 과 이를 FastText·소형 트랜스포머·ModernBERT·Rust 추출기 캐스케이드로 증류해 웹 규모로 돌리는 방식으로 해결하고, 17.1T 토큰 Atlantic-CC 를 공개한 연구.
