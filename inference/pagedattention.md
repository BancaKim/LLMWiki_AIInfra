---
type: Research Paper
title: Efficient Memory Management for Large Language Model Serving with PagedAttention
description: LLM 서빙에서 연속 할당·최대 길이 예약 때문에 KV 캐시 메모리가 단편화·중복으로 낭비되는 문제를, 운영체제의 가상 메모리·페이징처럼 KV 캐시를 비연속 고정 크기 블록으로 관리하는 PagedAttention 과 블록 공유·copy-on-write 를 갖춘 서빙 엔진 vLLM 으로 해결해 같은 지연에서 처리량을 2–4× 높인 논문.
tags: [ai-infra, kv-cache, paged-attention, llm-serving, memory-management, continuous-batching, copy-on-write]
authors: [Woosuk Kwon, Zhuohan Li, Siyuan Zhuang, Ying Sheng, Lianmin Zheng, Cody Hao Yu, Joseph E. Gonzalez, Hao Zhang, Ion Stoica]
year: 2023
venue: SOSP 2023
venue_tier: top-tier
must_read: true
arxiv: "2309.06180"
resource: https://arxiv.org/abs/2309.06180
source_pdf: sources/pdf/pagedattention.pdf
source_sha256: 55b3b324d779a67c59dac2519445e3b07c14e6ff5c656fadb47a3d7b5997469e
generated_by: Claude Code (scheduled inbox ingest)
timestamp: "2026-12-11"
---

# ⭐ Efficient Memory Management for Large Language Model Serving with PagedAttention

> ⭐ **필독 (MUST-READ)** · 탑티어 학회 게재: **SOSP 2023**

> 📄 원문: [PDF](../sources/pdf/pagedattention.pdf) · [arXiv:2309.06180](https://arxiv.org/abs/2309.06180) · 게재처: SOSP 2023 · Claude 자동 작성 노트 — 수치·주장은 원문으로 확인

> 게재처 근거: “SOSP '23, October 23–26, 2023, Koblenz, Germany”

**한 줄 요약:** LLM 서빙에서 연속 할당·최대 길이 예약 때문에 KV 캐시 메모리가 단편화·중복으로 낭비되는 문제를, 운영체제의 가상 메모리·페이징처럼 KV 캐시를 비연속 고정 크기 블록으로 관리하는 PagedAttention 과 블록 공유·copy-on-write 를 갖춘 서빙 엔진 vLLM 으로 해결해 같은 지연에서 처리량을 2–4× 높인 논문.

## 문제

LLM 서빙의 처리량은 한 번에 묶을 수 있는 요청 수에 좌우되고, 그 수는 GPU 메모리 중 **KV 캐시**에 쓸 수 있는 공간이 정한다. 논문은 NVIDIA A100 40GB 에서 13B 모델을 서빙할 때 파라미터가 약 26GB(65%)를 차지하고 KV 캐시가 30% 이상을 쓴다고 보여 준다. OPT-13B 에서 토큰 하나의 KV 캐시는 800KB 이고, 최대 길이 2048 토큰 요청 하나에 최대 1.6GB 가 필요하다. KV 캐시는 디코딩하면서 늘었다 줄고, 출력 길이를 미리 알 수 없다.

기존 시스템(FasterTransformer, Orca)은 딥러닝 프레임워크 관행대로 요청 하나의 KV 캐시를 **연속된 메모리**에 두고, 요청의 최대 가능 길이만큼 미리 잡는다. 그 결과 세 종류의 낭비가 생긴다. 앞으로 쓸 슬롯을 미리 잡아 두는 예약(reserved), 실제 길이가 최대치보다 짧아 끝내 쓰이지 않는 내부 단편화, 버디 할당기에서 생기는 외부 단편화다. 저자들의 프로파일링(그림 2)에서 실제 토큰 상태가 KV 캐시 메모리에서 차지하는 비율은 20.4%–38.2% 에 그쳤다. 또 병렬 샘플링·빔 서치처럼 한 요청이 여러 시퀀스를 만드는 디코딩에서는 시퀀스들이 KV 캐시 일부를 공유할 수 있는데, 시퀀스마다 별도의 연속 공간에 저장하므로 공유가 불가능하다.

## 방법

**PagedAttention** 은 운영체제의 가상 메모리·페이징을 KV 캐시에 옮긴 어텐션 알고리즘이다. 각 시퀀스의 KV 캐시를 고정 개수 토큰의 키·값을 담는 **KV 블록**으로 나누고, 블록이 물리 메모리에서 연속일 필요가 없게 했다. 어텐션은 블록 단위로 계산된다. 커널이 블록 테이블에 따라 흩어진 블록을 하나씩 가져와 쿼리와 곱하고 값 벡터를 가중합한다. 블록은 페이지, 토큰은 바이트, 요청은 프로세스에 대응한다.

이 위에 서빙 엔진 [vLLM](../tools/vllm.md) 을 만들었다. 중앙 스케줄러 안의 **KV 캐시 매니저**가 요청마다 논리 블록 → 물리 블록 매핑(블록 테이블, 블록별 채워진 슬롯 수)을 관리하고, GPU 워커의 블록 엔진이 GPU DRAM 을 물리 블록으로 나눠 둔다(스와핑용으로 CPU RAM 도 같은 방식). 프롬프트에 필요한 블록만 먼저 할당하고, 마지막 블록이 가득 찰 때만 새 물리 블록을 붙인다. 따라서 요청당 낭비는 블록 하나 이내로 제한된다.

공유는 OS 의 fork 와 같은 방식으로 처리한다. 물리 블록마다 **참조 카운트**를 두어 여러 시퀀스의 논리 블록이 같은 물리 블록을 가리키게 하고, 공유 블록에 쓰기가 일어나면 블록 단위 **copy-on-write** 로 복사한다. 이 방식으로 병렬 샘플링(프롬프트 블록 공유), 빔 서치(후보 간 공유 패턴이 계속 바뀌는 트리 형태 공유), 서비스 제공자가 미리 계산해 둔 공통 프리픽스(시스템 프롬프트) 공유, 서로 다른 디코딩 방식의 혼합 배치를 지원한다.

메모리가 모자라면 FCFS 정책으로 가장 늦게 온 요청부터 선점하며, 한 시퀀스의 블록은 전부 아니면 전무(all-or-nothing)로 내보낸다. 빔 후보처럼 메모리를 공유하는 시퀀스들은 시퀀스 그룹으로 묶어 함께 스케줄한다. 복구 방법은 두 가지다. CPU RAM 으로 블록을 옮기는 **스와핑**과, 프롬프트에 생성 토큰을 이어 붙여 한 번의 프리필로 KV 를 다시 만드는 **재계산**이다. 분산 실행에서는 Megatron-LM 방식 [텐서 병렬](../concepts/tensor-parallelism.md)을 쓰며, 모든 GPU 워커가 같은 블록 ID 매핑을 공유하고 자기 어텐션 헤드 몫의 KV 만 저장한다.

구현은 FastAPI 프런트엔드와 OpenAI API 호환 인터페이스, Python 8.5K 줄·C++/CUDA 2K 줄이다. 커널 측에서는 reshape 와 블록 쓰기 융합, 블록 읽기와 어텐션 융합(블록마다 GPU warp 하나 배정, 가변 길이 지원), copy-on-write 의 여러 블록 복사를 한 번의 커널 호출로 묶는 융합 블록 복사를 구현했다. 디코딩 알고리즘은 fork·append·free 세 연산의 조합으로 표현한다.

## 핵심 기여

- LLM 서빙의 메모리 할당 문제(예약·내부·외부 단편화, 공유 불가)를 정량화했다.
- KV 캐시를 비연속 페이지 메모리에 두는 어텐션 알고리즘 PagedAttention 과, 블록 단위 할당·참조 카운트·copy-on-write 로 이뤄진 [페이지 기반 KV 캐시](../concepts/paged-kv-cache.md) 관리를 제안했다.
- 이를 바탕으로 [연속 배칭](../concepts/continuous-batching.md)과 결합된 분산 서빙 엔진 vLLM 을 구현하고, 스와핑·재계산 기반 선점을 설계했다.

## 결과

실험은 Google Cloud 의 NVIDIA A100 에서 OPT-13B(A100 1장), OPT-66B(A100 4장), OPT-175B(A100-80GB 8장)와 LLaMA-13B 로 수행했다. 워크로드는 ShareGPT·Alpaca 데이터셋의 입출력 길이로 합성하고 도착 시간은 포아송 분포로 만들었다. 지표는 요청별 종단 지연을 출력 길이로 나눈 정규화 지연이며, 비교 대상은 FasterTransformer 와 저자들이 다시 구현한 Orca 세 변형(Oracle·Pow2·Max)이다.

- **기본 샘플링**: ShareGPT 에서 vLLM 은 비슷한 지연을 유지하며 Orca(Oracle) 대비 1.7×–2.7×, Orca(Max) 대비 2.7×–8× 높은 요청률을 감당했고, FasterTransformer 대비 최대 22× 높았다. OPT-13B·ShareGPT(2 req/s)에서 동시에 처리한 요청 수는 Orca(Oracle)의 2.2×, Orca(Max)의 4.3× 였다. 전체적으로 같은 지연에서 처리량을 2–4× 높였다.
- **병렬 샘플링·빔 서치**(OPT-13B, Alpaca): Orca(Oracle) 대비 향상이 기본 샘플링의 1.3× 에서 빔 폭 6 의 2.3× 로 커졌다. 블록 공유로 인한 메모리 절감은 Alpaca 에서 병렬 샘플링 6.1%–9.8%, 빔 서치 37.6%–55.2%, ShareGPT 에서 각각 16.2%–30.5%, 44.3%–66.3% 였다.
- **공유 프리픽스**(LLaMA-13B, WMT16 영-독 번역): 1-shot 프리픽스에서 Orca(Oracle) 대비 1.67×, 5-shot 에서 3.58× 높은 처리량.
- **챗봇**(OPT-13B, ShareGPT): Orca 세 변형 대비 2× 높은 요청률.
- **절삭 실험**: 블록 테이블 접근·추가 분기 때문에 어텐션 커널 지연은 FasterTransformer 보다 20–26% 높지만, 어텐션 연산에만 영향을 줘 종단 성능은 크게 앞선다. ShareGPT 에서는 블록 크기 16–128 이 가장 좋았고 기본값은 16 이다. 재계산 오버헤드는 스와핑 지연의 20% 를 넘지 않았고, 작은 블록에서는 PCIe 소량 전송 때문에 스와핑이 불리했다. 블록 크기 16–64 에서는 두 방법의 종단 성능이 비슷했다.

## 한계와 시사점

이득은 워크로드가 메모리 바운드일 때 나온다. OPT-175B·Alpaca 처럼 KV 캐시 공간이 넉넉하고 시퀀스가 짧아 연산 바운드가 되면 Orca(Oracle)·Orca(Pow2) 대비 우위가 줄었다. 저자들도 텐서 모양이 고정된 DNN 학습이나 연산 바운드인 비-LLM 서빙에서는 메모리 간접 참조와 비연속 블록 접근의 오버헤드가 오히려 손해일 수 있다고 적는다. Orca 는 공개되지 않아 저자 구현과 비교했다는 점, 스케줄링이 FCFS·all-or-nothing 축출로 단순하다는 점도 감안해야 한다.

시사점은 크다. KV 캐시를 OS 처럼 고정 크기 블록으로 가상화하자 단편화가 거의 사라졌고, 참조 카운트와 copy-on-write 로 요청 내·요청 간 공유를 같은 추상화로 다룰 수 있게 됐다. 이 블록 추상화는 이후 프리픽스 캐싱, [KV 캐시 오프로딩](../concepts/kv-cache-offloading.md), [프리필·디코드 분리](../concepts/prefill-and-decode.md) 같은 서빙 기법의 공통 기반이 되었다. 처리량은 [서빙 지표](../concepts/llm-serving-metrics.md) 관점에서 지연 SLO 를 지키며 배치를 얼마나 키울 수 있느냐의 문제라는 점도 보여 준다.

## 관련 항목

- [vLLM](../tools/vllm.md)
- [KV 캐시 (KV Cache)](../concepts/kv-cache.md)
- [연속 배칭 (Continuous Batching)](../concepts/continuous-batching.md)
- [KV 캐시 오프로딩 (KV Cache Offloading)](../concepts/kv-cache-offloading.md)
- [프리필과 디코드 (Prefill and Decode)](../concepts/prefill-and-decode.md)
- [텐서 병렬 (Tensor Parallelism)](../concepts/tensor-parallelism.md)
- [LLM 서빙 지표 (Serving Metrics)](../concepts/llm-serving-metrics.md)
- [페이지 기반 KV 캐시 (Paged KV Cache)](../concepts/paged-kv-cache.md)

## 참고문헌

- Woosuk Kwon, Zhuohan Li, Siyuan Zhuang, Ying Sheng, Lianmin Zheng, Cody Hao Yu et al. (2023). *Efficient Memory Management for Large Language Model Serving with PagedAttention*. SOSP 2023. arXiv:2309.06180 — https://arxiv.org/abs/2309.06180
