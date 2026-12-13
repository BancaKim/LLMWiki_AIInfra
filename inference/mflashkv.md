---
type: Research Paper
title: "MFlashKV: LLM Model and Storage Infrastructure Co-Design for High-Performance Sparse Attention Serving"
description: 희소 어텐션 모델의 KV 기록을 분리형 SSD 풀에 두고도 HBM 수준 속도로 서빙하기 위해, 학습된 2-layer lookahead 선택·Softmax Pool FP4 인덱스·4 KiB 페이지 정렬 KV·전역 LRU 캐시·GPU 주도 RDMA–NVMe 엔진을 공동 설계한 시스템.
tags: [ai-infra, kv-cache, sparse-attention, kv-cache-offloading, nvme-ssd, gpu-initiated-io, rdma, llm-serving]
authors: [Weiqi Xu, Weiwei Chen, Xunhao Lai, Linxuan Li, Jize Guo, Simin Xiong, Yusen Zhang, Jiaqi Zhuang, Jie Zhang, Shengwen Liang, Junbin Ruan, Yanxi Wu, Xiaolong Li, Vito Zhang, Haichao Zhu, Xinjie Zhang, Mengge Liu, Xingyu Huang, Junjie Yan]
year: 2026
venue: arXiv preprint
must_read: false
arxiv: "2612.09588"
resource: https://arxiv.org/abs/2612.09588
source_pdf: sources/pdf/mflashkv.pdf
source_sha256: 00e80e54d81540f8459d395519f3666eb4f8852f0393ef3518a1edcc2b7f2a7a
generated_by: Claude Code (scheduled inbox ingest)
timestamp: "2026-12-11"
---

# MFlashKV: LLM Model and Storage Infrastructure Co-Design for High-Performance Sparse Attention Serving

> 📄 원문: [PDF](../sources/pdf/mflashkv.pdf) · [arXiv:2612.09588](https://arxiv.org/abs/2612.09588) · 게재처: arXiv preprint · Claude 자동 작성 노트 — 수치·주장은 원문으로 확인

**한 줄 요약:** 희소 어텐션 모델의 KV 기록을 분리형 SSD 풀에 두고도 HBM 수준 속도로 서빙하기 위해, 학습된 2-layer lookahead 선택·Softmax Pool FP4 인덱스·4 KiB 페이지 정렬 KV·전역 LRU 캐시·GPU 주도 RDMA–NVMe 엔진을 공동 설계한 시스템.

## 문제

장기 컨텍스트 모델들은 블록 단위 [희소 어텐션](../concepts/sparse-attention.md)으로 디코드 한 스텝의 연산을 줄였지만, 선택되는 블록이 스텝·턴마다 바뀌므로 전체 [KV 캐시](../concepts/kv-cache.md) 기록은 계속 보관해야 한다. 조 단위 파라미터 모델은 가중치가 HBM 대부분을 차지하고, 저자들의 DeepSWE 트레이스에서 세션 중앙값이 5.48 GB 라 2노드 서빙 유닛이 1,700–4,000 세션을 유지하려면 9.4–21.9 TB 가 필요하다(서버당 DRAM 4 TB 의 2.4–5.5배). HiSparse·ECHO 처럼 호스트 DRAM 에 두는 방식은 DRAM 이 SSD 보다 약 22배 비싸 확장성이 없고, 로컬 SSD 를 쓰는 SolidAttention·Janus 는 모델을 블랙박스로 둔 채 예측 기반 프리페치에 의존한다.

저자들은 프로덕션 환경(3T 파라미터급 MiniMax-M4, 68층, 4노드 32개 NVMe SSD 를 RoCEv2 로 묶은 분리형 SSD 풀)에서 세 가지 관찰을 제시한다. (1) 원격 SSD 는 4 KiB 읽기 중앙값 지연을 로컬 32.3 µs 에서 65.6 µs 로 늘리고, 토큰당 256 B 엔트리를 읽어도 4 KiB 페이지 전체를 가져와 93.8% 를 낭비하며, 16블록을 순차로 읽으면 802.1 µs 로 디코드 한 층(812 µs)과 맞먹는다. CPU 로 읽기를 구동하면 코어를 많이 쓰고, 기존 GPU 주도 I/O(BaM)는 완료를 기다리며 GPU 스레드를 점유한다. (2) 인덱서가 전체 기록을 점수화하므로 1M 토큰 기록에서 층별 디코드 시간 중 인덱서 비중이 배치 2 에서 16%, 배치 128 에서 63% 까지 오르고, main KV 를 오프로딩하면 인덱스 키가 요청당 HBM 사용량의 53–95% 를 차지한다. (3) 학습 없이 앞선 층의 hidden state 로 선택을 미리 예측하면 층별로 12.4–18.0% 의 블록을 놓치고, 보정 없이 쓰면 RULER-32K multi-key 정확도가 81.8% 에서 70.0–74.8% 로 떨어진다.

## 방법

핵심 아이디어는 "KV 선택 시점을 모델 설계의 선택지로 만든다"는 것이다. 호스트 DRAM 계층 없이 HBM–SSD 두 계층으로 희소 어텐션을 서빙한다.

**2-layer lookahead 선택.** 층 ℓ 의 인덱서가 층 ℓ−2 의 pre-MoE 잔차 상태(stop-gradient 후 층 ℓ 의 RMSNorm 으로 재정규화)로 Top-k 블록(k=128, 16토큰 블록)을 고르도록 모델을 학습시킨다. 이 선택이 곧 어텐션이 쓰는 최종 선택이므로 대상 층의 재인덱싱이나 예측 실패에 따른 보정 읽기가 없다. 인덱서는 층 ℓ−2 의 MoE 블록과 나란히(all-to-all 구간의 유휴 연산을 채우며) 돌고, 읽기는 층 ℓ−1 전체와 겹쳐 1.5층 길이의 시간 창 A_ℓ 이 생긴다. 학습 시 Index Branch 는 main branch 의 어텐션 분포에 맞추는 KL 손실만 받아 백본을 건드리지 않는다.

**학습된 인덱스 압축.** 연속한 4개 인덱스 키를 층별 학습 probe 로 가중합하는 Softmax Pool 과 FP4 저장을 결합해 16토큰 블록당 인덱스 저장을 FP16 4,096 B 에서 288 B 로 14.2배 줄인다. 덕분에 활성 세션의 전체 인덱스가 HBM 에 상주하고 스캔이 소스 MoE 블록 안에 끝난다. 균일 AvgPool 과 달리 쿼리에 맞춘 가중치로 중요한 키를 보존한다.

**페이지 정렬 KV 레이아웃.** 128개 쿼리 헤드가 토큰당 256차원 벡터 하나를 공유하는 shared-KV MQA(앞 64차원에만 RoPE, 나머지 192차원은 값으로 재사용)를 FP8 로 저장해, 16토큰 블록 = 4,096 B = SSD 페이지 1개 = HBM 슬롯 1개로 맞춘다. 블록 하나가 빠지면 SSD 읽기 1회다.

**캐시 플래너.** 디코드 GPU 의 남는 HBM 전체를 층·요청 구분 없는 exact-LRU 풀 하나로 운영한다. 256-슬롯 descriptor 리스트로 GPU 에서 resolve–access–emit 단계로 계획을 세우고, 프리필이 마지막 min(L_ext, 512) 프롬프트 토큰이 선택한 블록을 GPU-to-GPU RDMA 로 디코드 캐시에 미리 채워(warm-up) 콜드 스타트를 줄인다.

**GPU 주도 RDMA–NVMe 엔진.** 서빙 GPU 가 단방향 RDMA 로 원격 NVMe 제출 큐에 명령을 쓰고 doorbell 을 울리며, 양쪽 CPU 는 데이터 경로에 관여하지 않는다. `issue` 커널은 명령을 올리고 바로 반환하고, `finish` 커널은 필요 직전에 완료 항목과 페이지를 한 번의 RDMA 체인으로 가져온다. 호스트 동기화가 없어 I/O 가 디바이스 실행 그래프 안에 들어간다.

## 핵심 기여

- 희소 어텐션 오프로딩을 블랙박스 프리페치 문제가 아니라 모델–저장장치 공동 설계 문제로 재정의하고, 학습된 2-layer lookahead 로 예측과 보정 읽기를 없앴다.
- 학습된 Softmax Pool + FP4 인덱스로 인덱서 연산과 HBM 사용을 동시에 줄였다.
- 모델·캐시·전송이 같은 4 KiB 단위를 쓰는 레이아웃, 프리필 warm-up 이 있는 전역 LRU 풀, CPU 없이 노드 간 읽기를 묶는 GPU 주도 I/O 엔진을 결합해 분리형 SSD 풀을 [GPU 메모리 계층](../concepts/gpu-memory-hierarchy.md) 아래의 일급 KV 계층으로 만들었다.

## 결과

실험은 [프리필·디코드 분리](../concepts/prefill-and-decode.md) 배포(프리필 인스턴스 3개, 16-way 데이터 병렬 어텐션 + [전문가 병렬](../concepts/expert-parallelism.md) 디코드 인스턴스 1개, 7토큰 초안 모델)에서 DeepSWE 세션 429개(요청 51,225개, 평균 프롬프트 114.4K 토큰)를 재생해 수행했다. 기준선은 All-HBM, [SGLang](../tools/sglang.md) 의 HiCache, HiSparse 방식을 따른 MFlashKV (DRAM), Janus 다.

- 중앙값 [TPOT](../concepts/llm-serving-metrics.md) 25 ms 목표에서 MFlashKV 는 53.8K tokens/s 로 MFlashKV (DRAM), HiCache, All-HBM 대비 각각 1.25×, 1.39×, 1.39× 높고, Janus 는 측정한 부하 중 이 목표를 만족한 경우가 없었다(Table 3).
- KV 가 HBM 에 들어가는 768 세션에서는 All-HBM 처리량의 99.3%(38.5K vs 38.8K tokens/s)를 내고, 읽기 대기는 디코드 시간의 1.7% 였다(Janus 23.4%). 1,152 세션에서는 All-HBM 이 2.1K tokens/s 로 무너지는 반면 MFlashKV 는 47.6K tokens/s, 읽기 대기 0.8% 였다.
- 1,536–1,920 세션에서 Janus 대비 1.5–1.6× 처리량을 약 절반의 중앙값 TPOT 로 냈다(초록은 1.5–1.8× 처리량, TPOT 48–52% 감소로 요약).
- 모델 품질: 사후 SFT 후 AIME·MMMU-Pro 는 기준 모델 대비 −0.49~+1.13%p 범위였고, DeepSWE 는 43.48% 로 기준(40.22%)보다 3.26%p 높았다. 중간 학습 전환 후 RULER-256K/512K·LongBio-512K 는 약 420B 토큰 안에 원래 수준을 회복했다.
- I/O: 원격 SSD 하나에 64개 읽기를 묶으면 블록당 상각 시간이 65.6 µs 에서 2.14 µs 로 줄었고, 체인 제출로 제출 시간이 55.26 µs 에서 16.22 µs 로 3.4배 빨라졌다. 1→32 GPU·SSD 확장에서 P50/P99 배치 지연 증가는 6.6%/4.4% 였다.

## 한계와 시사점

lookahead·인덱스 압축은 모델을 계속 학습시켜야 하므로 기존 체크포인트에 그대로 붙일 수 없고, 학습 없이 적용하면 RULER-32K multi-key 정확도가 32.8% 까지 떨어진다(Table 4). 앞쪽 2–4층은 직전 층이 짧은 dense 층이라 겹칠 시간이 부족해 작은 배치에서 약간의 읽기 대기가 남는다. 평가 워크로드는 DeepSWE 코딩 에이전트 트레이스와 자사 모델 하나에 한정되며, 동시성 실험은 지속 처리량이 아니라 수용 후 서비스 지연을 보여 준다고 저자들이 명시한다. 하드웨어 측면에서는 호스트 연결 SSD 가 GPU 대비 PCIe 대역폭의 1/4 에 그친다며 NIC 쪽 PCIe 스위치에 SSD 를 붙이는 서버 구성을 제안한다.

시사점은 [KV 캐시 오프로딩](../concepts/kv-cache-offloading.md)에서 "무엇을 언제 읽을지"를 모델이 미리 알려 주도록 학습시키면 저장 계층의 지연을 연산 뒤에 숨길 수 있다는 점이다. 선택 단위·저장 형식·SSD 페이지를 일치시키고 I/O 를 GPU 실행 그래프 안으로 넣는 설계는 희소 어텐션 모델이 늘수록 서빙 시스템 설계의 기본 원칙이 될 가능성이 있다.

## 관련 항목

- [KV 캐시 (KV Cache)](../concepts/kv-cache.md)
- [프리필과 디코드 (Prefill and Decode)](../concepts/prefill-and-decode.md)
- [LLM 서빙 지표 (Serving Metrics)](../concepts/llm-serving-metrics.md)
- [GPU 메모리 계층 (GPU Memory Hierarchy)](../concepts/gpu-memory-hierarchy.md)
- [전문가 병렬 (Expert Parallelism)](../concepts/expert-parallelism.md)
- [SGLang](../tools/sglang.md)
- [양자화 (Quantization)](../concepts/quantization.md)
- [희소 어텐션 (Sparse Attention)](../concepts/sparse-attention.md)
- [KV 캐시 오프로딩 (KV Cache Offloading)](../concepts/kv-cache-offloading.md)

## 참고문헌

- Weiqi Xu, Weiwei Chen, Xunhao Lai, Linxuan Li, Jize Guo, Simin Xiong et al. (2026). *MFlashKV: LLM Model and Storage Infrastructure Co-Design for High-Performance Sparse Attention Serving*. arXiv preprint. arXiv:2612.09588 — https://arxiv.org/abs/2612.09588

## 관련 논문

- [MemLLM: End-to-end In-Storage Acceleration of On-device Retrieval-Augmented Generation using Precomputed KV Caches](../hardware/memllm.md) — 온디바이스 RAG 에서 사전 계산 KV 캐시를 좁은 PCIe 로 옮기느라 생기는 I/O 병목을, 선택적 재계산과 쿼리 어텐션을 한 번의 NAND 읽기로 합친 융합 커널과 NAND 채널별 Elastic-SIMD 가속기로 어텐션 전체를 SSD 안에서 실행해 없앤 스토리지 내 연산 구조.
