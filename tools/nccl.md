---
type: Tool
title: "NCCL"
description: "NVIDIA GPU 간 all-reduce·all-gather 등 집합 통신을 제공하는 NVIDIA Collective Communications Library."
tags: [ai-infra, communication, nvidia, all-reduce]
resource: https://github.com/NVIDIA/nccl
timestamp: 2026-12-11
---

# NCCL

[← 도구 목록](index.md)

> 저장소: https://github.com/NVIDIA/nccl


GPU 간 [집합 통신](../concepts/collective-communication.md) 라이브러리. NVLink·NVSwitch·PCIe·InfiniBand·RoCE 토폴로지를 감지해
링·트리 등 알고리즘을 고른다. PyTorch 분산 학습의 기본 GPU 통신 백엔드다.
