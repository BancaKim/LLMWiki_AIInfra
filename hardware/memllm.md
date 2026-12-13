---
type: Research Paper
title: "MemLLM: End-to-end In-Storage Acceleration of On-device Retrieval-Augmented Generation using Precomputed KV Caches"
description: 온디바이스 RAG 에서 사전 계산 KV 캐시를 좁은 PCIe 로 옮기느라 생기는 I/O 병목을, 선택적 재계산과 쿼리 어텐션을 한 번의 NAND 읽기로 합친 융합 커널과 NAND 채널별 Elastic-SIMD 가속기로 어텐션 전체를 SSD 안에서 실행해 없앤 스토리지 내 연산 구조.
tags: [ai-infra, in-storage-processing, kv-cache, retrieval-augmented-generation, on-device-inference, computational-storage, prefill, kv-cache-offloading]
authors: [Seungkwan Kang, Hyungseok Ko, Heemin Kim, Myoungsoo Jung]
year: 2026
venue: arXiv preprint
must_read: false
arxiv: "2610.22579"
resource: https://arxiv.org/abs/2610.22579
source_pdf: sources/pdf/memllm.pdf
source_sha256: 7c4b0aaf0282b1bd09a6a70bbc723ea875c9a3f0001121542c001a9a748d3df1
generated_by: Claude Code (scheduled inbox ingest)
timestamp: "2026-12-13"
---

# MemLLM: End-to-end In-Storage Acceleration of On-device Retrieval-Augmented Generation using Precomputed KV Caches

> 📄 원문: [PDF](../sources/pdf/memllm.pdf) · [arXiv:2610.22579](https://arxiv.org/abs/2610.22579) · 게재처: arXiv preprint · Claude 자동 작성 노트 — 수치·주장은 원문으로 확인

> 게재처 근거: “arXiv:2610.22579v1 [cs.AR] 15 Oct 2026”

**한 줄 요약:** 온디바이스 RAG 에서 사전 계산 KV 캐시를 좁은 PCIe 로 옮기느라 생기는 I/O 병목을, 선택적 재계산과 쿼리 어텐션을 한 번의 NAND 읽기로 합친 융합 커널과 NAND 채널별 Elastic-SIMD 가속기로 어텐션 전체를 SSD 안에서 실행해 없앤 스토리지 내 연산 구조.

## 문제

기기 안에서 도는 검색 증강 생성(RAG)은 검색된 문맥이 수천 토큰인데 답은 짧다. 논문은 이 길이 비대칭을 100~1000배로 보고, 그래서 병목이 디코드가 아니라 [프리필](../concepts/prefill-and-decode.md)에 있다고 진단한다. 지식 베이스가 거의 정적이므로 문서별 [KV 캐시](../concepts/kv-cache.md)를 오프라인에서 미리 계산해 저장해 두고 추론 때 읽어 오면 프리필 연산을 저장 장치 읽기로 바꿀 수 있다. 저장 대역폭이 넉넉한 서버에서는 이 방식이 8개 RAG 데이터셋 평균 2.1배의 종단 간 속도 향상을 낸다(프리필 비중 74.8% → 16.9%). 그러나 NVIDIA Jetson Orin 에서는 평균 속도가 오히려 기준선의 0.58배 아래로 떨어진다. 프리필 연산 비중은 59.8%에서 3.53%로 줄지만 저장 장치 I/O 가 전체 지연의 80.2%를 차지하기 때문이다. 논문은 이를 **I/O wall** 이라 부른다.

원인은 두 가지다. 첫째, 엣지 SoC 의 메모리에는 수 GB 의 사전 계산 KV 캐시가 모델 가중치와 함께 들어가지 않아 KV 캐시를 SSD 에 두어야 한다([KV 캐시 오프로딩](../concepts/kv-cache-offloading.md)). 표 II 기준으로 8GiB 에 들어가는 토큰 수는 OPT-350M 이 4만 개 정도이고, top-5 검색에서는 대부분의 모델·데이터셋 조합이 이 예산을 넘는다. 둘째, 문서별로 따로 계산한 KV 캐시는 문서 사이의 교차 어텐션이 빠져 있어서, CacheBlend 방식대로 편차가 큰 토큰(HKVD, 약 15%)을 모델 가중치로 **선택적 재계산**해야 품질이 돌아온다. 이 재계산은 호스트 GPU 에서 해야 하므로 사전 계산 KV 를 한 번 읽어 재계산하고, 쿼리 프리필을 위해 또 한 번 읽는다. 수 GB 가 좁은 PCIe 를 두 번 지나가고, 이 I/O 가 문맥 길이와 무관하게 프리필 시간의 96%를 넘는다.

기존 스토리지 내 연산(ISP) 설계는 이 문제를 풀지 못한다. 디코드 단계 어텐션만 SSD 로 내리는 설계(InstAttention 등)는 병목을 프리필로 옮길 뿐이다. 루프라인 분석으로 보면 2D systolic 배열은 조밀한 GEMM 에는 맞지만 디코드의 GEMV 와 재계산 대상 15%만 다루는 얇은 GEMM 에서는 대부분의 연산 소자가 논다. SIMD 전용 구조는 GEMV 와 softmax 는 잘 처리하지만 GEMM 에 필요한 소자 간 전달 경로가 없다. 약 3W 인 SSD 전력 예산 안에서 두 가지를 다 해야 한다.

## 방법

MemLLM 은 사전 계산 KV 기반 어텐션 파이프라인 전체를 SSD 안에서 실행한다. 호스트 GPU 는 모델 가중치를 갖고 projection 과 FFN 만 계산하고, MemLLM SSD 는 모든 KV 캐시를 플래시에 두고 어텐션을 계산한다. 설계는 메모리 계층의 세 층에서 I/O 를 줄이는 원칙을 따른다.

- **NAND 읽기 줄이기 — 융합 커널.** 호스트가 0번 레이어를 온전히 계산해 1번 레이어 KV 를 얻고, 저장된 1번 레이어 사전 계산 KV(전체의 5% 미만)만 읽어 비교해 편차가 큰 약 15%를 HKVD 토큰으로 고른다. 그 뒤로는 재계산 대상의 쿼리 벡터와 새 사용자 쿼리를 하나의 조밀한 행렬 Q_fused 로 쌓아 SSD 로 보내고, SSD 는 플래시에서 KV 를 한 번만 흘려 읽으며 재계산과 쿼리 어텐션을 함께 처리한다. 재계산 대상은 원래 위치가 흩어져 있어 인과 마스크가 불규칙한 계단 모양(jagged attention mask)이 되는데, 하드웨어 Stream Filter 가 마스크에 따라 유효 토큰만 조밀한 스트림으로 압축한다. 재계산된 KV 는 원본을 덮어쓰지 않고 별도 위치에 추가 기록해, 원본은 다른 질의에서 다시 쓴다.
- **NAND 채널 대역폭 모두 쓰기 — 채널별 Elastic-SIMD.** SSD 내부 버스에 묶인 중앙 가속기 하나 대신, NAND 채널 끝마다 가벼운 가속기를 둔다. Elastic-SIMD 는 1차원 연산 소자 배열(예: 어텐션 헤드 차원에 맞춘 128개)에 재구성 가능한 라우팅 망을 얹은 것으로, 디코드에서는 모든 소자가 병렬로 GEMV 를 하는 broadside 모드, 프리필에서는 행 사이로 데이터를 넘기는 cascaded 모드로 바뀐다. 각 소자에는 곱셈-누산기와 함께 행별 max/sum 비교기, LUT 기반 지수 유닛이 있어 온라인 softmax 보정을 레지스터 안에서 끝낸다.
- **NAND 인지 타일링.** FP16, 헤드 차원 128 에서 16KB NAND 페이지 하나에 K 와 V 가 정확히 32토큰 들어가므로 K/V 타일 크기를 32토큰으로 고정한다. KV 페이지는 한 번만 읽어 채널 쪽 스크래치패드에 두고 Q 타일을 흘려 보낸다. 다이 단위 3단계 파이프라인과 이중 버퍼로 NAND 감지 시간(5~20μs)을 가린다.
- **SSD 내부 DRAM 우회.** 채널별 부분 결과는 컨트롤러의 1MB 전역 SRAM 에서 log-sum-exp 보정으로 합쳐진다. Q_fused 와 최종 출력 O_final 이 SRAM 에 들어갈 만큼 작으므로 컨트롤러 DRAM 은 FTL 에만 쓰이고, PCIe 를 건너는 양은 문맥 길이와 무관하게 약 512KB 로 묶인다.

소프트웨어 쪽은 NVMe passthrough 의 벤더 전용 명령과 dma-buf 기반 P2P DMA 로 GPU 메모리와 SSD 사이를 복사 없이 잇고, io_uring 으로 비동기 처리해 호스트의 projection·FFN 계산과 겹친다. 응용에는 PyTorch C++ 확장 연산 하나로 보인다.

## 핵심 기여

- 사전 계산 KV 캐시와 선택적 재계산이 온디바이스에서 I/O wall 을 만든다는 것을 서버와 대조해 정량화했다.
- 재계산과 쿼리 어텐션을 한 번의 NAND 읽기로 합친 융합 커널과, 불규칙 마스크를 조밀하게 바꾸는 Stream Filter.
- GEMV, 얇은 GEMM, 원소별 softmax 를 모두 높은 활용률로 처리하는 채널별 Elastic-SIMD.
- NAND 페이지에 맞춘 타일링과 전역 SRAM 축약 엔진으로 SSD 내부 DRAM 을 어텐션 경로에서 뺀 데이터 흐름.

## 결과

평가는 RTL(Chisel/Chipyard) 프로토타입을 16nm FPGA 에 올려 얻은 사이클 수·면적·전력과, Jetson Orin NX 16GB(RAG 에 약 8GB 가정)에서 잰 GPU 커널 시간, SimpleSSD(10채널, TLC, 16KB 페이지)를 묶은 trace 기반 사이클 수준 시뮬레이터로 했다. 모델은 OPT 와 SmolLM2 계열 6개(FP16), 데이터셋은 금융·의료·법률·일반 지식 8개, 재계산 비율 15%, top-5 검색이 기본이다.

- 종단 간 속도는 사전 계산 없이 GPU 로 프리필하는 기준선(GPU-FullCompute) 대비 평균 4.06배, 사전 계산 KV 를 GPU 로 읽어 오는 방식(GPU-PreCompute) 대비 4.18배다. GPU-PreCompute 는 기준선보다 평균 2.86% 느리다.
- 디코드 전용 ISP 인 InstAttention 은 평균 1.61배, 가중치 연산을 플래시로 내리는 AiF 는 1.17배이고, AiF 는 문맥이 긴 데이터셋에서 메모리 부족으로 실행되지 않는다.
- 단계별 기여: SSD 컨트롤러에 가속기 하나를 둔 구성이 기준선 대비 1.80배, 융합 커널이 추가로 1.11배, 채널별 분산이 1.82배, DRAM 우회 축약이 1.12배.
- 전력은 FPGA 측정으로 평균 2.12W, 최대 2.55W. 채널별 가속기 면적은 Elastic-SIMD 0.11mm², Stream Filter 0.023mm², 스크래치패드 0.06mm² 이다(45nm 추정).
- TriviaQA 정확도와 F1 은 기준선과 0.3% 미만 차이다. 계산 순서만 다르고 CacheBlend 와 같은 연산이기 때문이다.
- 다이 단위 파이프라인으로 유효 NAND 대역폭이 약 11GB/s 에서 약 19GB/s 로 오른다.
- [양자화](../concepts/quantization.md)(8비트, 4비트)나 SnapKV, KVZip 같은 [KV 캐시 압축](../concepts/kv-cache-compression.md)을 함께 써도 기준선 대비 2.0~4.4배 빠르다. 호스트 메모리를 16GB 로 늘려도 1.83배 우위가 남는다.

## 한계와 시사점

- 저자들이 밝힌 적용 범위는 사전 계산 KV, 선택적 재계산, 긴 문맥, 짧은 답이 겹치는 온디바이스 RAG 다. 답이 길어져 디코드가 지배하면 이득이 줄고(답 100토큰 고정 실험에서는 KV 를 GPU 메모리에 두는 AiF 가 문맥 증가에 더 완만하게 느려진다), KV 캐시가 메모리에 들어가는 경우에도 I/O wall 자체가 작아진다.
- 채널별 가속기와 중앙 조정 로직을 갖춘 연산형 SSD, 벤더 전용 NVMe 명령, GPU 와 장치 사이의 P2P DMA 지원이 전제다. 실제 칩이 아니라 FPGA 프로토타입과 시뮬레이터로 평가했고, 수 TB 가 넘는 대형 데이터셋은 KV 캐시를 실제로 저장하지 않고 접근 패턴 trace 로 평가했다.
- 평가 모델은 1.7B 이하의 소형 모델이다. 본문의 OPT 크기 범위 서술(350M~6.7B)과 표 II 의 목록(125M, 350M, 1.3B)이 서로 다르다.
- 감사의 글에 ASPLOS'26 과 MICRO'26 심사자 언급이 있으나 게재를 뜻하는 표기는 없어 게재처는 arXiv preprint 로 둔다.
- 서버에서 희소 어텐션 KV 를 SSD 풀에 두는 [MFlashKV](../inference/mflashkv.md)와 같은 방향(KV 를 저장 장치에 두고 연산을 데이터 곁으로 보냄)이지만, MemLLM 은 대역폭이 좁은 엣지 기기에서 SSD 안에 어텐션 연산 자체를 넣는다는 점이 다르다. 어떤 연산이 연산 병목이고 어떤 연산이 대역폭 병목인지 가르는 데에는 [루프라인 모델](../concepts/roofline-model.md)이 쓰였다.

## 관련 항목

- [KV 캐시 (KV Cache)](../concepts/kv-cache.md)
- [KV 캐시 오프로딩 (KV Cache Offloading)](../concepts/kv-cache-offloading.md)
- [프리필과 디코드 (Prefill and Decode)](../concepts/prefill-and-decode.md)
- [KV 캐시 압축 (KV Cache Compression)](../concepts/kv-cache-compression.md)
- [양자화 (Quantization)](../concepts/quantization.md)
- [루프라인 모델 (Roofline Model)](../concepts/roofline-model.md)
- [MFlashKV: LLM Model and Storage Infrastructure Co-Design for High-Performance Sparse Attention Serving](../inference/mflashkv.md)
- [스토리지 내 연산 (In-Storage Processing)](../concepts/in-storage-processing.md)
- [검색 증강 생성 (Retrieval-Augmented Generation)](../concepts/retrieval-augmented-generation.md)

## 참고문헌

- Seungkwan Kang, Hyungseok Ko, Heemin Kim, Myoungsoo Jung (2026). *MemLLM: End-to-end In-Storage Acceleration of On-device Retrieval-Augmented Generation using Precomputed KV Caches*. arXiv preprint. arXiv:2610.22579 — https://arxiv.org/abs/2610.22579
