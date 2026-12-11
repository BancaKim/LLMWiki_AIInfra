---
type: Research Paper
title: "MiniMax-M4: Scaling Model Intelligence Under Compute Constraints"
description: HBM·연산이 제한된 이종 가속기에서 2.74T MoE 모델을 학습·서빙하기 위해, 하드웨어에 맞춘 희소 어텐션 MSA2·SSD 기반 KV 저장(MFlashKV)·전력 인지 추론 최적화·RL 인프라(Forge)를 모델과 함께 공동 설계한 기술 보고서.
tags: [ai-infra, sparse-attention, mixture-of-experts, model-system-co-design, kv-cache-offloading, reinforcement-learning, fp4-quantization, power-aware-inference]
authors: [MiniMax]
year: 2026
venue: arXiv preprint
must_read: false
arxiv: "2612.11484"
resource: https://arxiv.org/abs/2612.11484
source_pdf: sources/pdf/minimax-m4.pdf
source_sha256: ec96430d49e661458e9883b6287f57541d7a7ec2656026756a588f3d2ab67a7f
generated_by: Claude Code (scheduled inbox ingest)
timestamp: "2026-12-11"
---

# MiniMax-M4: Scaling Model Intelligence Under Compute Constraints

> 📄 원문: [PDF](../sources/pdf/minimax-m4.pdf) · [arXiv:2612.11484](https://arxiv.org/abs/2612.11484) · 게재처: arXiv preprint · Claude 자동 작성 노트 — 수치·주장은 원문으로 확인

> 게재처 근거: “arXiv:2612.11484v1  [cs.AI]  7 Dec 2026”

**한 줄 요약:** HBM·연산이 제한된 이종 가속기에서 2.74T MoE 모델을 학습·서빙하기 위해, 하드웨어에 맞춘 희소 어텐션 MSA2·SSD 기반 KV 저장(MFlashKV)·전력 인지 추론 최적화·RL 인프라(Forge)를 모델과 함께 공동 설계한 기술 보고서.

## 문제

장기 실행(long-horizon) 에이전트 시대에 모델 크기와 강화학습(RL) 연산을 함께 키우는 것이 지능 향상의 핵심이 되었지만, 그만큼 연산 자원이 병목이 된다. 저자들은 추론이 모델 개발 전체 연산에서 차지하는 비중도 커지고 있다고 지적하며, "열린 모델의 지능 한계를 밀어 올리면서 학습·추론 양쪽에서 연산 단위당 얻는 지능을 최대화"하는 이중 목표를 세운다. 이를 위해 이종(heterogeneous) 가속기 풀 — 특히 중국산 가속기(Ascend 950DT, Zhenwu M890) — 을 학습·서빙에 모두 쓰려 하는데, 상당수 가속기는 HBM 용량이 작다. 에이전트 워크로드에서는 요청마다 궤적이 길어지며 [KV 캐시](../concepts/kv-cache.md)가 계속 불어나 HBM 에 들어가는 동시 요청 수가 줄고, 큰 모델은 가중치가 HBM 을 더 차지해 서빙 처리량과 RL 롤아웃 모두가 제약된다.

## 방법

**모델 구조.** M4 는 총 2.74T 파라미터, 토큰당 활성 66B, 1M 토큰 컨텍스트의 네이티브 멀티모달 MoE 다. 68개 레이어(앞 4개는 dense), hidden 7,168, MoE 레이어마다 routed expert 384개 중 top-4 + shared expert 1개(expert FFN 중간 차원 5,120)로 구성된다. 시각 토큰에는 block-wise expert-choice 라우팅을 써 expert 핫스팟을 막는다.

**MSA2 (MiniMax Sparse Attention 2).** 모든 어텐션 레이어가 Index Branch(블록 단위 점수 → top-k 블록 선택)와 Main Branch(선택된 토큰에 대한 정확한 softmax 어텐션)의 2-분기 구조를 쓴다. 네 가지 변경이 핵심이다. (1) 128개 query head 가 KV head 1개를 공유하는 shared-KV MQA(head dim 256, RoPE 는 64차원, value 는 회전 없는 192차원)로 MSA 대비 토큰당 KV 를 4× 줄이고 산술 집약도를 한 자릿수 이상 높인다. (2) 블록 크기 16, k=128 로 2,048 토큰 예산을 유지하면서 선택 단위를 8× 세분화한다. (3) index head 16개·4× key 압축 indexer. (4) 레이어 n 의 블록 선택을 레이어 n−2 에서 미리 계산하는 indexer lookahead 로 인덱스 계산과 KV 프리페치를 크리티컬 패스 밖으로 뺀다. 저자들은 [루프라인](../concepts/roofline-model.md) 식으로 Q/KV 비율 128, head dim 256(지수 연산 대비 MMA 작업량), Q-outer 역전파 순회, K·V 단일 텐서 공유(원자적 그래디언트 누적 트래픽을 d_k/(d_k+d_v) 로 축소)를 정당화한다. 16토큰 × 256차원 8-bit KV 블록은 SSD 4 KiB 페이지와 정확히 맞아 읽기 증폭이 없다.

**저정밀도.** 1M 컨텍스트 mid-training 단계부터 SFT·RL 까지 QAT 를 적용해 학습·롤아웃·배포가 같은 [양자화](../concepts/quantization.md) 방식을 공유한다: routed expert 는 블록 스케일 FP4, 어텐션 projection·shared expert 는 FP8, 희소 어텐션 qkv 는 FP8 E4M3. 옵티마이저는 Muon 이며 작은 특이값을 키우는 자체 10단계 Newton–Schulz 스케줄을 쓴다.

**학습 인프라.** ViT 를 LLM 백본과 분리하고, 백본은 interleaved combined-1F1B [파이프라인](../concepts/pipeline-parallelism.md) + [전문가 병렬](../concepts/expert-parallelism.md) + 컨텍스트 병렬로 학습한다. 활성화 오프로딩 대신 선택적 재계산을 쓰는데, 호스트–디바이스 전송이 RDMA 기반 MoE dispatch/combine 과 대역폭을 다투기 때문이다. UltraEP 중복 expert 는 비동기 가중치 동기화와 DMA copy engine 기반 그래디언트 축약으로 재설계했고, ViT 는 3단계 부하 균형, 희소 어텐션은 MagiSparse CP 프레임워크와 KL backward 프리페치로 통신을 겹친다. 장애 대응은 LLM 에이전트 + 전 랭크 의존성 그래프 분석기(MGraph)로 원인을 찾고 비동기 체크포인트로 손실을 줄인다.

**추론 인프라.** 슈퍼노드에서는 speculative online softmax, indexer 전용 디바이스 배치, TP GEMM 의 RMSNorm·RoPE·FP8 양자화·KV 쓰기 [융합](../concepts/kernel-fusion.md)을 쓴다. MFlashKV 는 전체 KV 이력을 로컬/원격 SSD 에 두고, lookahead 선택 결과로 GPU 주도 비동기 I/O 를 미리 발행한다. 비슈퍼노드에서는 Attention–FFN 분리(AFD, EP16 FFN 그룹, INT8 combine)로 expert 배치를 키운다. 전력 한계(power wall) 아래에서는 커널의 주파수 외부효과를 고려한 power-aware 튜닝을 하고, 소배치 저지연 디코딩은 8-way TP 영구 메가커널 엔진 Fast MegaEngine(68레이어 한 스텝 = 커널 136개 체인, indexer 전용 GPU 1개)으로 처리한다.

**사후 학습.** 24K 로 사전학습 후 mid-training 에서 192K → 1M 으로 확장하고, 28개 도메인 전문 RL expert 를 여러 클러스터에서 병렬로 학습(scale-out)한 뒤 multi-teacher on-policy distillation(MOPD)으로 하나로 합친다(scale-in). RL 시스템 Forge 는 롤아웃·트레이너 동일 풀 공존, 예측 기반 [P/D](../concepts/prefill-and-decode.md) 역할 hot-switch, Fast MegaEngine 롱테일 처리, Tree-MSA(접두사 공유 트리 학습), 롤아웃 기반 EPLB, [추측 디코딩](../concepts/speculative-decoding.md) 초안 모델(DSpark) 공동 학습을 묶는다.

## 핵심 기여

- 하드웨어 산술 특성(MMA 형태, SFU 지수 처리량, 원자 연산 트래픽, SSD 페이지 크기)에 맞춰 설계한 희소 어텐션 MSA2 와 그 학습·추론 커널.
- MSA2 lookahead 를 이용해 KV 캐시를 SSD 로 내리면서도 지연을 숨기는 MFlashKV.
- 전력 한계에서 연산자 간 주파수 결합을 고려하는 power-aware 커널·파이프라인 최적화라는 관점.
- 28개 expert 의 scale-out-then-scale-in RL 과 이를 받치는 Forge(예측 스케줄링, delta 기반 expert hot-switch, 세밀한 온라인 장애 허용).

## 결과

- **연산 배분**: mid-training 과 RL 은 각각 사전학습 연산의 20%, 21% 이며, 학습 내내 loss spike 가 없었다고 보고한다.
- **커널**: 인덱서 계산과 TopK 선택을 제외한 어텐션 커널만 비교했을 때 MSA 대비 BF16 forward 3.98×, backward 1.54×, FP8 prefill 4.48×, FP8 decode 8.00× 처리량.
- **서빙**: Ascend 950DT(GB300 대비 HBM 용량·대역폭 0.50×, FP4 피크 0.13×)에서 사용자당 100 tps 일 때 칩당 1,589 tps 로 GB300 위의 더 작은 open-weight 모델들과 비슷하고 GB200 기준선보다 높다(GB 데이터는 SemiAnalysis InferenceX 출처).
- **추론 최적화**: speculative online softmax 로 MSA2 커널 약 10% 가속, indexer 분리 배치로 지연 약 10% 감소(처리량 감소 2% 미만), TP GEMM 융합으로 지연 약 8% 감소, 출력 projection 에너지 튜닝으로 다층 prefill 지연 약 6% 감소.
- **Forge**: 예측 롤아웃 스케줄링이 고정 P/D 분할 대비 51%, 반응형 전환 대비 13% 유효 롤아웃 처리량 향상; P/D hot-switch 5–10 s; P90/P99 off-policy staleness 37%/68% 감소; 3T 모델 expert 가중치 교체를 10 s 미만으로(파일시스템 로딩은 100 s 초과); 롤아웃 기반 EPLB 로 학습 효율 약 15%, decode 처리량 18% 향상.
- **정확도**: 비교한 open-weight 모델 중 30개 벤치마크 중 27개에서 최고점(예: FrontierCode-AA 2.0 33.0, SWE-Marathon v1.2 44.0). 다만 같은 표에서 독점 모델 최고치는 각각 48.8, 73.3 이다. reasoning effort 를 low → max 로 올리면 Code++ 점수가 1.5× 토큰으로 18.3점 오른다.

## 한계와 시사점

저자들은 독점 최전선 모델과의 격차, 통합된 M4 가 개별 expert 의 최고 성능·토큰 효율을 항상 따라가지 못한다는 점, mid-training 데이터 규모 부족을 한계로 든다. 시스템 측면에서 주의할 점도 있다: 커널 비교는 indexer·TopK 를 제외했고, AFD 의 EP 폭 분석 그림은 측정이 아닌 해석적 모델이며, GB300/GB200 비교는 제3자 데이터와 특정 서빙 구성에 한정된다. MFlashKV 의 상세 평가는 별도 논문으로 미뤘다. 그럼에도 이 보고서는 HBM·FLOPs 가 부족한 가속기에서 아키텍처(공유 KV, 블록 크기, lookahead)를 메모리 계층과 스토리지 단위까지 맞춰 설계하면 대형 MoE 를 경쟁력 있게 서빙할 수 있음을 보여 주며, 가속기가 전력 한계에 도달하는 시점부터는 개별 커널 지연이 아닌 에너지·주파수를 파이프라인 단위로 최적화해야 한다는 시사점을 준다.

## 관련 항목

- [전문가 병렬 (Expert Parallelism)](../concepts/expert-parallelism.md)
- [KV 캐시 (KV Cache)](../concepts/kv-cache.md)
- [프리필과 디코드 (Prefill and Decode)](../concepts/prefill-and-decode.md)
- [추측 디코딩 (Speculative Decoding)](../concepts/speculative-decoding.md)
- [양자화 (Quantization)](../concepts/quantization.md)
- [루프라인 모델 (Roofline Model)](../concepts/roofline-model.md)
- [파이프라인 병렬 (Pipeline Parallelism)](../concepts/pipeline-parallelism.md)
- [커널 융합 (Kernel Fusion)](../concepts/kernel-fusion.md)
- [희소 어텐션 (Sparse Attention)](../concepts/sparse-attention.md)
- [전문가 혼합 (Mixture-of-Experts)](../concepts/mixture-of-experts.md)

## 참고문헌

- MiniMax (2026). *MiniMax-M4: Scaling Model Intelligence Under Compute Constraints*. arXiv preprint. arXiv:2612.11484 — https://arxiv.org/abs/2612.11484

## 관련 논문

- [Outrageously Large Neural Networks: The Sparsely-Gated Mixture-of-Experts Layer](../training/sparsely-gated-moe.md) — 모델 용량을 늘리면 연산이 비례해 늘어나는 문제를, 게이팅 네트워크가 예제마다 수천 개 FFN 전문가 중 소수만 고르는 Sparsely-Gated MoE 층과 noisy top-k 게이팅·부하 균형 손실·데이터/전문가 병렬 혼합 학습으로 해결해 최대 1370억 파라미터 MoE 로 언어 모델링·번역 성능을 낮은 연산으로 끌어올린 논문.
- [GLM-5: from Vibe Coding to Agentic Engineering](../training/glm-5.md) — 장기 에이전트 작업용 744B MoE 모델의 학습·추론 비용과 에이전트 RL 의 GPU 유휴 문제를, dense MLA 모델의 DSA 희소 어텐션 연속 학습과 학습·추론을 분리한 비동기 에이전트 RL 인프라(slime·TITO·DP-aware 라우팅)로 해결한 기술 보고서.
