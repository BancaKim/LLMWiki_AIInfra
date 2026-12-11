---
type: Tool
title: "SGLang"
description: "구조화된 LLM 프로그램 실행과 RadixAttention 기반 프리픽스 재사용을 강조하는 오픈소스 서빙 프레임워크."
tags: [ai-infra, llm-serving, inference-engine]
resource: https://github.com/sgl-project/sglang
timestamp: 2026-12-11
---

# SGLang

[← 도구 목록](index.md)

> 저장소: https://github.com/sgl-project/sglang


LLM 서빙 엔진이자 프런트엔드 언어. 요청들의 공통 프리픽스 [KV 캐시](../concepts/kv-cache.md) 를 radix tree 로 관리해 재사용하는
**RadixAttention** 을 제안했다(Zheng et al., [arXiv:2312.07104](https://arxiv.org/abs/2312.07104)). 다중 호출·구조화 출력이 많은 워크로드에 강점이 있다.

## 관련 논문

- [DFlash: Block Diffusion for Flash Speculative Decoding](../inference/dflash.md) — 자기회귀 초안 생성의 순차 비용 때문에 막혀 있던 추측 디코딩 속도를, 대상 모델 은닉 특징을 모든 초안 레이어의 KV 에 주입한 경량 블록 확산 초안 모델로 한 번의 순전파에 토큰 블록을 만들어 끌어올린 기법.
- [MFlashKV: LLM Model and Storage Infrastructure Co-Design for High-Performance Sparse Attention Serving](../inference/mflashkv.md) — 희소 어텐션 모델의 KV 기록을 분리형 SSD 풀에 두고도 HBM 수준 속도로 서빙하기 위해, 학습된 2-layer lookahead 선택·Softmax Pool FP4 인덱스·4 KiB 페이지 정렬 KV·전역 LRU 캐시·GPU 주도 RDMA–NVMe 엔진을 공동 설계한 시스템.
