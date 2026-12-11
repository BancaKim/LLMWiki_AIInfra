---
type: Research Paper
title: "DSpark: Confidence-Scheduled Speculative Decoding with Semi-Autoregressive Generation"
description: 병렬 초안 모델의 접미부 수용률 감쇠와 고부하 시 검증 낭비를, 병렬 백본에 경량 순차 헤드를 붙인 반자기회귀 초안과 보정된 신뢰도·엔진 처리량 프로파일로 요청별 검증 길이를 정하는 하드웨어 인지 스케줄러로 해결해 DeepSeek-V4 서빙에 배치한 추측 디코딩 프레임워크.
tags: [ai-infra, speculative-decoding, semi-autoregressive, draft-model, verification-scheduling, llm-serving, deepseek-v4]
authors: [Xin Cheng, Xingkai Yu, Chenze Shao, Jiashi Li, Yunfan Xiong, Yi Qian, Jiaqi Zhu, Shirong Ma, Xiaokang Zhang, Jiasheng Ye, Qinyu Chen, Chengqi Deng, Jiping Yu, Damai Dai, Zhengyan Zhang, Yixuan Wei, Yixuan Tan, Wenkai Yang, Runxin Xu, Yu Wu]
year: 2026
venue: arXiv preprint
must_read: false
arxiv: "2607.05147"
resource: https://arxiv.org/abs/2607.05147
source_pdf: sources/pdf/dspark.pdf
source_sha256: 522036b0cc16ad4678bd7c278dd0a0ab4da31170af7b97c2041067cc09a8289a
generated_by: Claude Code (scheduled inbox ingest)
timestamp: "2026-12-11"
---

# DSpark: Confidence-Scheduled Speculative Decoding with Semi-Autoregressive Generation

> 📄 원문: [PDF](../sources/pdf/dspark.pdf) · [arXiv:2607.05147](https://arxiv.org/abs/2607.05147) · 게재처: arXiv preprint · Claude 자동 작성 노트 — 수치·주장은 원문으로 확인

> 게재처 근거: “arXiv:2607.05147v1 [cs.AI] 6 Jul 2026”

**한 줄 요약:** 병렬 초안 모델의 접미부 수용률 감쇠와 고부하 시 검증 낭비를, 병렬 백본에 경량 순차 헤드를 붙인 반자기회귀 초안과 보정된 신뢰도·엔진 처리량 프로파일로 요청별 검증 길이를 정하는 하드웨어 인지 스케줄러로 해결해 DeepSeek-V4 서빙에 배치한 추측 디코딩 프레임워크.

## 문제

[추측 디코딩](../concepts/speculative-decoding.md)의 토큰당 지연은 L = (T_draft + T_verify)/τ 로, 초안을 빨리 만들거나(T_draft), 초안을 더 잘 만들거나(τ), 검증을 더 똑똑하게 하는(T_verify) 세 가지 지렛대가 있다. 자기회귀 초안 모델(EAGLE 계열, MTP 등)은 위치마다 앞서 뽑힌 토큰에 조건을 걸어 품질이 좋지만 초안 비용이 블록 크기 γ 에 비례해 얕고 짧은 블록만 쓸 수 있다. DFlash 같은 **병렬 초안 모델**은 블록 전체를 한 번의 순전파로 만들어 큰 블록이 가능하지만, 저자들은 두 가지 병목을 지적한다.

1. **품질 — 접미부 감쇠(suffix decay)**: 병렬 초안은 각 위치를 독립적으로 예측하므로 블록 안 토큰 간 의존성을 모델링하지 못한다. "of course"/"no problem" 처럼 여러 그럴듯한 이어짐이 있으면 "of problem" 같은 혼합(multi-modal collision)이 생기고, 뒤쪽 위치의 수용률이 빠르게 떨어진다.
2. **시스템 — 검증 낭비**: 긴 블록을 무조건 다 검증하면 거절될 가능성이 높은 토큰이 대상 모델의 배치 용량을 차지한다. 적절한 검증 길이는 데이터(코드처럼 구조적인 요청은 수용률이 높고 자유 대화는 낮음)와 시스템 부하(부하가 낮으면 추가 검증이 거의 공짜, 높으면 다른 요청의 자리를 빼앗음) 두 축에 따라 달라진다.

## 방법

DSpark 는 DeepSeek-AI 와 Peking University 가 제안한 추측 디코딩 프레임워크로, 두 장치를 결합한다.

**반자기회귀(semi-autoregressive) 초안 생성.** 무거운 계산은 병렬 백본(이 논문에서는 DFlash)이 한 번의 순전파로 처리해 은닉 상태 h_k 와 기본 로짓 U_k 를 만든다. DFlash 대비 작은 수정으로 앵커 토큰 자체를 첫 예측 위치로 써서 γ 개 입력(앵커 + γ−1 마스크)으로 γ 개 로짓을 만든다. 그 위에 **가벼운 순차 헤드**가 블록 안에서 앞서 샘플링된 토큰에 의존하는 전이 편향 B_k 를 더해 자기회귀 분해 p_k(v|x_0, x_<k) ∝ exp(U_k(v) + B_k(…)) 를 만든다. 기본 구현인 **Markov 헤드**는 직전 토큰만 보는 1차 전이를 V×V 행렬 대신 저랭크 분해 W_1W_2(기본 r=256)로 근사하고, **RNN 헤드**는 게이트된 순환 상태로 블록 내 전체 접두부 이력을 누적한다. 순차 부분은 T_sequential ≪ T_parallel 이 되도록 아주 가볍게 유지하며, 토큰별 확률이 정확한 softmax 로 계산되므로 거절 샘플링의 무손실성이 유지된다.

**신뢰도 기반 검증 스케줄링.**
- **신뢰도 헤드**: 위치마다 "앞선 토큰이 모두 수용되었을 때 이 토큰이 살아남을 조건부 확률" c_k 를 선형 투영+시그모이드로 예측한다. 감독 신호는 초안·대상 분포의 총변동 거리로 계산한 해석적 수용률 c*_k = 1 − ½‖p^d − p^t‖₁ 이다.
- **순차 온도 스케일링(STS)**: 스케줄러는 순위뿐 아니라 누적 수용 확률의 절대값이 필요하므로, 검증 세트에서 위치별로 누적곱의 ECE 를 최소화하는 온도를 왼쪽부터 차례로 찾아 보정한다. 순서를 보존하는 변환이다.
- **하드웨어 인지 접두부 스케줄러**: 요청 r 의 위치 j 생존 확률 a_{r,j} = ∏c 를 계산하고, 엔진 초기화 때 한 번 측정해 둔 배치 크기별 처리 속도 곡선 SPS(B) 를 써서 기대 처리량 Θ = τ·SPS(B) 를 최대화하는 요청별 검증 길이를 고른다. a_{r,j} 가 j 에 대해 단조 감소하므로 전 요청의 후보를 생존 확률 순으로 정렬해 탐욕적으로 추가하면 되고, 처리량이 떨어지는 순간 멈추는 조기 종료가 미래 토큰 정보 누출을 막아 무손실성을 보장한다(부록에 조기 종료 없는 전역 탐색이 선택 편향을 일으키는 반례 제시).

학습은 대상 모델과 임베딩·LM 헤드를 고정하고 백본·순차 헤드·신뢰도 헤드만 갱신하며, 위치 가중치 w_k = exp(−(k−1)/γ) 를 준 교차엔트로피·총변동 거리·신뢰도 BCE 손실을 0.1/0.9/1.0 가중치로 합친다.

**실서비스 적용(DeepSeek-V4).** 초안 백본은 MoE 레이어 3개(mHC, 슬라이딩 윈도 어텐션 128)이고 최대 블록 γ=5, Markov 헤드를 쓴다. 학습 프레임워크(HAI-LLM)에서는 전체 어휘 로짓 대신 LM 헤드 직전 은닉 상태만 주고받아 토큰당 통신을 O(d) 로 줄이고, 앵커 단위 블록을 토큰 수준 어텐션 인덱스로 촘촘히 패킹한다. 추론에서는 실제 SPS 곡선이 계단형이고 CUDA graph 재생·Zero-Overhead Scheduling 과 충돌하는 문제를 풀기 위해, 두 스텝 전 신뢰도 출력으로 다음 배치 용량 K 를 정하는 **비동기 스케줄러**로 바꿨다. 판단이 과거 정보에만 의존하므로 조기 종료 없이 전역 탐색을 해도 무손실성이 유지된다. 가변 길이 검증 접두부는 모든 토큰을 평탄화해 독립 원소로 처리하고 시퀀스 내 의존성은 희소 어텐션의 마커 텐서로 전달해, DeepSeek-V4 에서는 index-attention·compress 커널만 수정했다.

## 핵심 기여

- 병렬 백본 + 경량 순차 헤드의 반자기회귀 초안 구조로 병렬 초안의 초기 위치 강점과 자기회귀 초안의 접미부 일관성을 결합.
- 검증 길이 선택을 시스템 전체 처리량 최대화 문제로 정식화하고, 보정된 생존 확률과 엔진 처리량 프로파일을 쓰는 무손실 탐욕 스케줄러를 제시.
- 위치별 조건부 수용률 분석으로 "병렬 초안이 자기회귀 초안보다 수용 길이가 길 수 있는 이유"(첫 위치의 용량 우위)를 실증.
- DeepSeek-V4 실서비스 배치와 체크포인트·학습 저장소(DeepSpec) 공개.

## 결과

**오프라인(스케줄러 끔, 고정 블록 7, 온도 1.0, 체인 초안, 비사고 모드)**: Open-PerfectBlend 130만 샘플 프롬프트에 대상 모델이 재생성한 응답으로 모든 초안 모델을 같은 조건에서 다시 학습했다(Eagle3 1 레이어, DFlash·DSpark 5 레이어). Qwen3-4B/8B/14B 에서 매크로 평균 수용 길이가 Eagle3 대비 30.9%/26.7%/30.0%, DFlash 대비 16.3%/18.4%/18.3% 높았고 Gemma4-12B 에서도 일관되게 우세했다. 예컨대 Qwen3-8B GSM8K 에서 τ 는 Eagle3 5.30, DFlash 5.33, DSpark 6.17 이다.

**분석(Qwen3-4B)**: 첫 위치 조건부 수용률은 DFlash 가 Eagle3 보다 높지만(Math 0.88 vs 0.81, Chat 0.72 vs 0.53) 뒤로 갈수록 떨어지고(Code 0.87→0.78, Chat 0.72→0.63), DSpark 는 Math 에서 0.93 으로 시작해 블록 전체에서 높게 유지된다. 2 레이어 DSpark 가 5 레이어 DFlash 보다 모든 도메인에서 좋았다. γ=7 에서 DFlash 대비 수용 길이 향상은 Math 16%·Code 15%·Chat 18%, γ=15 에서는 30%·26%·22% 로 커졌다. 배치 128 에서 초안 길이 4→16 확장 시 한 라운드 지연 증가는 DFlash 대비 0.2~1.3% 였다. 신뢰도 헤드의 ROC-AUC 는 0.81~0.90 이고 STS 로 ECE 를 3~8% 에서 약 1% 로 낮췄다.

**실서비스(DeepSeek-V4 preview, 실사용 트래픽, MTP-1 기준선과 비교)**: V4-Flash 에서 같은 총 처리량 기준 사용자당 생성 속도가 60~85% 빨랐고, 80 tok/s/user SLA 에서 총 처리량 51% 증가, 120 tok/s/user SLA 에서는 명목상 661% 증가했다. V4-Pro 에서는 57~78% 빠른 생성 속도, 35 tok/s/user SLA 에서 52%, 50 tok/s/user 에서 명목상 406% 증가했다. 저자들은 엄격한 SLA 지점의 큰 배율을 곱셈적 속도 향상이 아니라 기준선이 거의 버티지 못하는 영역에서도 쓸 만한 처리량을 유지한다는 증거로 해석하라고 강조한다. 동시 요청이 적을 때(V4-Flash 200 미만, V4-Pro 150 미만) 스케줄러는 요청당 검증 예산을 MTP-1 의 고정 2 토큰에서 약 4~6 토큰으로 늘리고, 부하가 커지면 부드럽게 줄였다.

## 한계와 시사점

스케줄러가 검증 낭비는 줄이지만 병렬 백본이 γ 토큰 블록을 만드는 초안 쪽 고정 비용은 남아, 수용률이 본질적으로 낮은 어려운 질의에서는 이 비용을 회수할 수 없다. 저자들은 난이도 인지 조기 종료를 후속 과제로 든다. 스케줄러의 이론적 최적성은 처리량 목적 함수가 단봉(unimodal)이라는 가정에 기대며, 엔진 처리량이 주로 배치 크기에만 좌우된다는 단순화 가정(문맥 길이 영향이 작고, [프리필·디코드 분리](../concepts/prefill-and-decode.md) 배치에서 부하가 균형 잡혀 있다는 전제)을 둔다. 실서비스 수치는 DeepSeek 내부 엔진·트래픽에서 측정되어 외부 재현이 어렵다.

시사점은 추측 디코딩을 초안 모델 설계 문제만이 아니라 **서빙 스케줄링 문제**로 다뤄야 한다는 것이다. 메모리 병목인 저부하 구간([루프라인 모델](../concepts/roofline-model.md))에서는 검증 토큰을 늘리고, 연산이 포화되는 고부하 구간에서는 배치 용량을 다른 요청에 돌리는 부하 적응형 정책이 [서빙 지표](../concepts/llm-serving-metrics.md)의 처리량–상호작용성 파레토 경계를 바깥으로 밀어낸다. 이는 [연속 배칭](../concepts/continuous-batching.md) 엔진의 반복 단위 배치 구성과 맞물려 동작한다.

## 관련 항목

- [추측 디코딩 (Speculative Decoding)](../concepts/speculative-decoding.md)
- [LLM 서빙 지표 (Serving Metrics)](../concepts/llm-serving-metrics.md)
- [연속 배칭 (Continuous Batching)](../concepts/continuous-batching.md)
- [프리필과 디코드 (Prefill and Decode)](../concepts/prefill-and-decode.md)
- [루프라인 모델 (Roofline Model)](../concepts/roofline-model.md)
- [KV 캐시 (KV Cache)](../concepts/kv-cache.md)

## 참고문헌

- Xin Cheng, Xingkai Yu, Chenze Shao, Jiashi Li, Yunfan Xiong, Yi Qian et al. (2026). *DSpark: Confidence-Scheduled Speculative Decoding with Semi-Autoregressive Generation*. arXiv preprint. arXiv:2607.05147 — https://arxiv.org/abs/2607.05147
