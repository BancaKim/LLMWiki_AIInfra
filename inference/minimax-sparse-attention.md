---
type: Research Paper
title: MiniMax Sparse Attention
description: GQA 그룹마다 경량 인덱서가 top-k KV 블록을 골라 그 블록에만 softmax 어텐션을 계산하고, exp-free top-k 와 KV-outer 희소 어텐션 커널을 함께 설계해 1M 문맥에서 어텐션 FLOPs 를 28.4× 줄이고 H800 에서 prefill 14.2×·decode 7.6× 속도를 낸 블록 희소 어텐션.
tags: [ai-infra, sparse-attention, long-context, grouped-query-attention, attention-kernel, top-k-selection, mixture-of-experts]
authors: [Xunhao Lai, Weiqi Xu, Yufeng Yang, Qiaorui Chen, Yang Xu, Lunbin Zeng, Xiaolong Li, Haohai Sun, Haichao Zhu, Vito Zhang, Jinkai Hu, Jiayao Li, Rui Gao, Zekun Li, Songquan Zhu, Jingkai Zhou, Pengyu Zhao]
year: 2026
venue: arXiv preprint
must_read: false
arxiv: "2606.13392"
resource: https://arxiv.org/abs/2606.13392
source_pdf: sources/pdf/minimax-sparse-attention.pdf
source_sha256: 595d4411649dc9cd6b4eac16585cfe57bd456f6d4b1cd8e02cd33e96ef7c2fe5
generated_by: Claude Code (scheduled inbox ingest)
timestamp: "2026-12-11"
---

# MiniMax Sparse Attention

> 📄 원문: [PDF](../sources/pdf/minimax-sparse-attention.pdf) · [arXiv:2606.13392](https://arxiv.org/abs/2606.13392) · 게재처: arXiv preprint · Claude 자동 작성 노트 — 수치·주장은 원문으로 확인

> 게재처 근거: “arXiv:2606.13392v2 [cs.AI] 12 Jun 2026”

**한 줄 요약:** GQA 그룹마다 경량 인덱서가 top-k KV 블록을 골라 그 블록에만 softmax 어텐션을 계산하고, exp-free top-k 와 KV-outer 희소 어텐션 커널을 함께 설계해 1M 문맥에서 어텐션 FLOPs 를 28.4× 줄이고 H800 에서 prefill 14.2×·decode 7.6× 속도를 낸 블록 희소 어텐션.

## 문제

에이전트 워크플로우, 저장소 규모의 코드 추론, 영속 메모리처럼 수십만~수백만 토큰을 한 번에 다뤄야 하는 작업이 늘면서, 시퀀스 길이에 대해 제곱으로 늘어나는 softmax 어텐션 비용이 학습과 배포 모두의 병목이 되었다. 선형 어텐션·슬라이딩 윈도우를 섞는 하이브리드 구조는 일부 레이어의 정확한 softmax 능력을 포기하고, 서빙 시점에만 희소화하는 방법(H2O, SnapKV, Quest 등)은 학습 비용이 그대로이거나 어느 한 추론 단계가 여전히 full attention 속도에 머문다. 학습 단계부터 인덱서를 함께 학습하는 기존 방식(NSA, MoBA, DSA)은 각각 MQA/MHA 전제, 매우 큰 블록, 토큰 단위 선택과 전 헤드 공유 인덱스 같은 제약이 있다. 저자들은 GQA 백본에 그대로 얹을 수 있고, 다양한 GPU 에서 이론적 FLOPs 절감이 실제 벽시계 속도로 이어지는 단순한 희소 어텐션을 목표로 한다.

## 방법

MiniMax Sparse Attention(MSA)은 [희소 어텐션](../concepts/sparse-attention.md)을 두 단계로 나눈다.

- **Index Branch**: GQA 그룹마다 인덱스 쿼리 헤드 1개, 그룹 전체가 공유하는 인덱스 키 헤드 1개만 추가한다(투영 행렬 두 개). 토큰 단위 점수를 블록(크기 B_k) 안에서 max-pooling 해 블록 점수로 만들고, GQA 그룹마다 독립적으로 top-k 블록을 고른다. 쿼리가 속한 로컬 블록은 항상 포함한다.
- **Main Branch**: 선택된 블록 안의 인과적으로 보이는 토큰에 대해서만 표준 softmax 어텐션을 계산한다. 쿼리당 비용이 O(N)에서 O(kB_k)로 고정된다.
- **학습**: top-k 는 미분 불가능하므로 인덱서는 KL 정렬 손실로 학습한다. 교사 분포는 그룹 내 Main Branch 헤드들의 확률을 평균한 것이며 stop-gradient 를 건다. 인덱서 입력에도 stop-gradient 를 걸어(Gradient Detach) KL 손실이 백본으로 새지 않게 한다. 처음 몇 단계는 두 브랜치 모두 full attention 으로 돌리며 인덱서만 학습하는 Indexer Warmup 을 두며, 이 절차는 사전학습된 GQA 체크포인트를 희소화할 때도 그대로 쓴다.

**커널 공동 설계.** 배치 설정은 B_k = 128, k = 16 이다.
- *exp-free top-k*: softmax 는 순서를 보존하므로 max/exp/sum 없이 원시 점수로 선택한다. 워프의 32 레인이 각각 k 원소 min-heap 을 유지하고 k 라운드 셔플로 병합하는, 작은 k 에 특화된 커널이다.
- *KV-outer 희소 어텐션*: 쿼리를 바깥 루프로 돌리면 FLOPs/IO ≈ G(GQA 비율)이지만, KV 블록을 바깥 루프로 두고 그 블록을 고른 쿼리를 모으면 FLOPs/IO ≈ (2/3)B_k 로 산술 집약도가 높아진다([루프라인 모델](../concepts/roofline-model.md) 관점). 여러 쿼리 위치와 G 개 헤드를 묶어 128×128 MMA 를 채우고, 인기 블록(sink)에 몰리는 부하는 사전 스케줄된 청크 분할과 원자 연산 없는 2단계(부분 출력 + LSE 결합) 순전파로 처리한다.
- *학습용*: KL 손실에 필요한 LSE 를 주 순전파에서 바로 기록해 KL 순전파를 생략하고, 역전파는 전역 카운터 기반 persistent 그리드로 부하를 동적으로 나눈다.

## 핵심 기여

- GQA 그룹별 독립 top-k 와 블록 단위 선택을 결합해, 그룹마다 다른 장거리 검색 패턴을 허용하면서도 연속적인 KV 읽기를 유지하는 최소 구성의 희소 어텐션.
- 처음부터 학습(MSA-PT)과 GQA 체크포인트에서의 거의 무손실 전환(MSA-CPT)을 모두 지원하는 학습 절차(KL 정렬, gradient detach, warmup, 강제 로컬 블록).
- 작은 k 특화 top-k, KV-outer 어텐션, LSE 융합 등 이론적 절감을 실제 속도로 바꾸는 커널(오픈소스 공개).
- 10B 파일럿부터 109B MoE 까지의 절제 실험. 고정 sink·넓은 로컬 윈도우 강제, 인덱스 value head, 학습 가능한 attention sink 가 최종 설계에서 불필요함을 보였다.

## 결과

실험 모델은 41 레이어(dense 3 + MoE 38), 총 약 109B·토큰당 활성 6B 파라미터의 네이티브 멀티모달 MoE(쿼리 헤드 64, KV 헤드 4, 헤드 차원 128)이며 총 3T 토큰 예산으로 학습했다. MSA-PT 는 처음부터 학습(40B 토큰 warmup), MSA-CPT 는 2.6T 토큰까지 학습한 GQA 체크포인트에서 400B 토큰을 추가 학습했다.

- **품질(표 2)**: Full / MSA-PT / MSA-CPT 기준 MMLU 67.0 / 67.2 / 66.8, GSM8K 76.2 / 77.7 / 73.7, HumanEval 61.0 / 64.0 / 57.9, RULER-8K 79.8 / 84.2 / 77.2, RULER-32K 75.0 / 77.5 / 75.7, MMMU 46.8 / 45.9 / 44.5. 3T 토큰 동안 MSA-PT 와 full attention 의 LM 손실·그래디언트 노름 곡선은 거의 겹친다.
- **긴 문맥 확장(표 3)**: MSA-CPT 를 약 140B 토큰 더 긴 문맥으로 학습한 뒤 HELMET-128K Overall 46.53 → 45.93(−0.60), RULER-128K Overall 72.00 → 72.12(+0.12). 쿼리·GQA 그룹당 2,048 토큰만 보는 조건이다.
- **효율(그림 4)**: 쿼리 헤드 64, KV 헤드 4, 헤드 차원 128 에서 1M 문맥 기준 토큰당 어텐션 FLOPs 를 28.4× 줄이고, H800 에서 측정한 prefill 14.2×, decoding 7.6× 의 벽시계 속도 향상을 얻었다.
- **top-k 커널(표 1, H800, fp32)**: 128K·k=16 에서 779 µs 로 torch.topk 대비 5.1×, TileLang radix-select 대비 3.7×, 512K·k=16 에서 각각 4.3×, 2.3× 빠르다.
- **절제(부록, 10B 파일럿)**: KL gradient 를 백본까지 흘리면 손실 발산·단문맥 성능 저하가 생기고, warmup 이 단문맥·장문맥 검색을 모두 개선했다. 같은 FLOPs 의 슬라이딩 윈도우는 에이전트 과제 perplexity 가 MSA 보다 높았고, 블록 크기 32·64·128 사이의 품질 차이는 작았다.

## 한계와 시사점

- 측정된 속도 향상은 FLOPs 절감보다 작다. 인덱스 구성, top-k, 역인덱스 생성, 쿼리 gather, 부하 분산 오버헤드와 불규칙한 메모리 접근 때문이라고 저자들이 밝힌다. 속도 측정은 H800 기준이다.
- HELMET Rerank/RAG(−2.10) 처럼 장문맥 검색에서 남는 격차가 있고, MSA-CPT 는 일부 수학·코드 지표(GSM8K 73.7)에서 baseline 보다 낮다. 저자들은 더 긴 희소 학습, 추론 시 더 큰 선택 예산, 더 풍부한 인덱서 점수 함수를 다음 과제로 든다.
- 비교는 GQA full attention 하나와 하며, NSA·DSA 같은 학습형 희소 어텐션과의 직접 수치 비교는 없다.
- 시사점: GQA 는 현재 오픈 모델 대부분의 백본이므로, 인덱서만 붙이고 KL 로 정렬하는 이 레시피는 기존 체크포인트를 장문맥용으로 전환하는 실용적 경로가 된다. [KV 캐시](../concepts/kv-cache.md) 자체는 줄지 않고 읽는 양이 줄어든다는 점에서, [프리필과 디코드](../concepts/prefill-and-decode.md) 모두에서 대역폭·연산 병목을 함께 완화하는 방향이다. 블록 단위 선택과 KV-outer 순서는 [GPU 메모리 계층](../concepts/gpu-memory-hierarchy.md)에 맞춘 알고리즘-커널 공동 설계의 사례다.

## 관련 항목

- [KV 캐시 (KV Cache)](../concepts/kv-cache.md)
- [프리필과 디코드 (Prefill and Decode)](../concepts/prefill-and-decode.md)
- [루프라인 모델 (Roofline Model)](../concepts/roofline-model.md)
- [GPU 메모리 계층 (GPU Memory Hierarchy)](../concepts/gpu-memory-hierarchy.md)
- [커널 융합 (Kernel Fusion)](../concepts/kernel-fusion.md)
- [희소 어텐션 (Sparse Attention)](../concepts/sparse-attention.md)

## 참고문헌

- Xunhao Lai, Weiqi Xu, Yufeng Yang, Qiaorui Chen, Yang Xu, Lunbin Zeng et al. (2026). *MiniMax Sparse Attention*. arXiv preprint. arXiv:2606.13392 — https://arxiv.org/abs/2606.13392

## 관련 논문

- [Generating Long Sequences with Sparse Transformers](../training/sparse-transformer.md) — self-attention 의 시퀀스 길이 제곱 비용 때문에 긴 시퀀스를 자기회귀로 모델링하기 어려운 문제를, 어텐션을 strided·fixed 희소 패턴으로 인수분해해 O(n√n) 으로 줄이고 재계산·융합 블록 희소 커널·깊은 네트워크용 초기화를 더해 이미지·텍스트·오디오에서 길이 수만 스텝을 수백 층으로 학습한 논문.
- [DeepSeek-V3.2: Pushing the Frontier of Open Large Language Models](../training/deepseek-v3-2.md) — 장문맥 효율과 오픈 모델의 추론·에이전트 성능 격차를 줄이기 위해, 경량 인덱서가 top-k 토큰을 고르는 DeepSeek Sparse Attention(DSA)을 계속 학습으로 도입하고, Keep Routing 등 MoE RL 안정화 장치로 사전학습 비용의 10% 를 넘는 RL 을 돌리며 대규모 합성 에이전트 과제로 후학습한 모델 보고서다.
