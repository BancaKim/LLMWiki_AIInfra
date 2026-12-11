---
type: Tool
title: "Triton (GPU 프로그래밍 언어)"
description: "블록 단위 프로그래밍으로 고성능 GPU 커널을 파이썬에서 작성하게 해 주는 OpenAI 의 언어·컴파일러."
tags: [ai-infra, kernels, compiler, gpu-programming]
resource: https://github.com/triton-lang/triton
timestamp: 2026-12-11
---

# Triton (GPU 프로그래밍 언어)

[← 도구 목록](index.md)

> 저장소: https://github.com/triton-lang/triton


파이썬 문법으로 **블록(타일) 단위** GPU 커널을 작성하는 언어·컴파일러(Tillet et al., MAPL 2019). 스레드 수준 대신 블록 수준으로
메모리 접근·병렬성을 표현하면 컴파일러가 공유 메모리 배치·벡터화를 맡는다. [융합 커널](../concepts/kernel-fusion.md)·어텐션 커널 작성에 널리 쓰이며,
PyTorch 의 TorchInductor 가 생성하는 GPU 코드도 Triton 이다. (추론 서버 NVIDIA Triton Inference Server 와는 다른 프로젝트.)
