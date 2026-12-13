---
type: Research Paper
title: Generative Curation Yields Bigger and Better Data for Pretraining LLMs
description: 규칙 기반 추출기·필터 체인이 웹 데이터를 잘못 버리거나 망가뜨리는 문제를, LLM 이 자연어 명세(spec)대로 원시 HTML 을 걸러 학습 텍스트로 바꾸는 Generative Curation 과 이를 FastText·소형 트랜스포머·ModernBERT·Rust 추출기 캐스케이드로 증류해 웹 규모로 돌리는 방식으로 해결하고, 17.1T 토큰 Atlantic-CC 를 공개한 연구.
tags: [ai-infra, pretraining-data, data-curation, common-crawl, html-extraction, distillation, classifier-cascade]
authors: [Michael J. Ryan, William Held, Suhas Kotha, Yejin Choi, Diyi Yang, Percy Liang]
year: 2026
venue: arXiv preprint
must_read: false
arxiv: "2612.02061"
resource: https://arxiv.org/abs/2612.02061
source_pdf: sources/pdf/generative-curation.pdf
source_sha256: 19e63210a3c7120544d3e9dfbba2bcf10710161d483dd4780973f4816a5e635b
generated_by: Claude Code (scheduled inbox ingest)
timestamp: "2026-12-13"
---

# Generative Curation Yields Bigger and Better Data for Pretraining LLMs

> 📄 원문: [PDF](../sources/pdf/generative-curation.pdf) · [arXiv:2612.02061](https://arxiv.org/abs/2612.02061) · 게재처: arXiv preprint · Claude 자동 작성 노트 — 수치·주장은 원문으로 확인

> 게재처 근거: “첫 쪽 머리말 'Preprint', 측면 스탬프 'arXiv:2612.02061v1 [cs.CL] 1 Dec 2026' — 학회 게재 표기 없음”

**한 줄 요약:** 규칙 기반 추출기·필터 체인이 웹 데이터를 잘못 버리거나 망가뜨리는 문제를, LLM 이 자연어 명세(spec)대로 원시 HTML 을 걸러 학습 텍스트로 바꾸는 Generative Curation 과 이를 FastText·소형 트랜스포머·ModernBERT·Rust 추출기 캐스케이드로 증류해 웹 규모로 돌리는 방식으로 해결하고, 17.1T 토큰 Atlantic-CC 를 공개한 연구.

## 문제

LLM 사전학습 데이터는 대부분 Common Crawl 같은 웹 크롤에서 온다. 웹은 상용구·스팸·깨진 문서로 가득해 걸러내야 하지만, 규모가 워낙 커서 필터링 자체가 계산 문제가 된다. 그래서 DCLM·Nemotron-CC·FineWeb 같은 공개 파이프라인은 Resiliparse·Trafilatura 같은 규칙 기반 HTML 추출기, 언어 판별, 반복률·글머리표 비율 같은 휴리스틱 필터, 경량 품질 분류기를 사슬처럼 이어 쓴다. 이 방식은 싸지만 부정확해서 오류가 누적된다. 논문의 그림 2 는 DCLM 파이프라인이 수학 페이지를 언어 판별과 토큰 반복 필터 때문에 버리고, 코드 페이지는 남기되 추출 규칙 때문에 코드를 지워 버리는 예를 보여 준다. 또 필터를 강하게 걸수록 고정된 크롤에서 얻는 고유 토큰이 줄어, 큰 모델은 같은 데이터를 여러 번 반복 학습해야 한다.

## 방법

**GC-LLM (Generative Curation with LLMs).** 사람이 웹 페이지를 하나씩 보고 쓸지 말지, 어떻게 학습 텍스트로 옮길지를 정하는 것을 LLM 으로 대신한다. LLM 에게 원시 HTML 과 자연어 명세(spec)를 주면, 명세에 따라 문서를 버리거나 학습 텍스트(마크다운)로 바꾼다. 명세는 두 개로 나눈다. 필터링 명세는 Resiliparse 로 만든 평문(입력 24k 토큰, 추론 4k 토큰)을 보고 보존 여부를 정하고, 추출 명세는 `<body>` 에서 `<script>` 를 뺀 원시 HTML 을 18k 토큰 조각으로 나눠 추론 없이 추출한다. 보존된 문서는 최소 2회, 평균 3.05회 LLM 을 호출한다.

- **모델 선택**: 내용 보존(content preservation)과 명세 준수(spec adherence)를 기준으로 Zyte 기사 추출 벤치마크(181쪽)와 직접 만든 50쪽×11개 명세(550쌍) 벤치마크에서 비교했다. GPT-OSS-120B 를 교사로 증류한 Qwen3-8B 가 100B 미만 모델 중 가장 좋았다(기사 추출 Token F1 0.930, 내용 보존 0.900, 명세 준수 0.900; 표 1).
- **명세 선정**: 2013~2026년 Common Crawl 1,934쪽을 저자가 keep/drop 으로 라벨링해 명세를 반복 개선했다. 정보성 있는 웹 콘텐츠를 폭넓게 남기는 허용적 명세이며, 시험 분할에서 keep/drop 정확도 93.4%, 최상급 페이지 보존 100%, 금본 추출과의 Token F1 0.805 를 얻었다.

**GC-Cascade.** Qwen3-8B 를 Common Crawl 전체에 돌리면 단일 명세만으로도 약 1.78×10^26 FLOPs 가 든다(논문은 GPT-4.5 사전학습 연산의 약 절반으로 추정). 그래서 이를 증류한다. DCLM 400M-1x 풀의 WARC 10,364개(약 4.74억 페이지)에 두 명세 시스템을 돌려 라벨을 만들고,

- **추출기 증류**: Resiliparse 를 Cython 에서 Rust 로 옮긴 뒤, 에이전트가 실패 유형 분류·가설·수정·재채점을 반복하는 연구 루프(179회)로 Qwen3-8B 출력에 맞췄다. 마크다운 서식, 댓글·포럼 파싱, 특징 기반 HTML 블록 삭제 분류기가 추가되어 ROUGE-5 F1 일치도가 0.625 에서 0.707 로 올랐다.
- **필터 증류**: 여덟 가지 인코더·트랜스포머 후보를 처리량-정확도 파레토 기준으로 골라, FastText(CPU, 640개 WARC 로 학습) → 64토큰 창을 벡터 하나로 압축하는 25.9M 파라미터 pooled transformer(9천만 페이지, 문맥 8k) → 68M 파라미터 Ettin(ModernBERT 계열, 문맥 2k) 순의 캐스케이드를 만들고 임계값을 함께 조정했다. GC-LLM 대비 F1 0.871 일치도를 921배 처리량으로 얻는다. 전체 Common Crawl 1회 처리 비용은 최대 5.3×10^21 FLOPs 로 줄었다.

## 핵심 기여

- 추출·선택·정제를 하나의 자연어 명세 아래 LLM 변환으로 묶은 Generative Curation 정식화. 규칙이 코드·분류기 가중치에 흩어지지 않고 읽을 수 있는 문서 하나로 관리된다.
- 이를 웹 규모로 돌리는 증류 경로: 분류기 캐스케이드(총 약 94M 파라미터)와 에이전트로 다듬은 Rust 추출기.
- 고정된 크롤 풀에서 기존 파이프라인 재현과의 통제 비교(세 모델 크기 × 12개 연산 예산, 500개 이상 모델).
- 17.1T 토큰 말뭉치 Atlantic-CC 와 코드·모델 공개.

## 결과

모든 파이프라인을 같은 DCLM 400M-1x WARC 풀(2013~2022)에서 재현하고, 각 말뭉치를 Olmix 로 재가중해, Delphi 스케일링 세트의 157M·998M·2.9B 모델(Qwen3 구조, Llama 3 토크나이저)을 1e17~9e20 FLOPs 의 12개 예산으로 학습했다. 같은 풀에서 얻은 고유 토큰은 DCLM 9.5B, Nemotron-CC 95.2B(순수 웹분 69.2B), FineWeb 44.8B, GC-Cascade 103.5B, GC-LLM 128.3B, Resiliparse(무필터) 387.5B 다. 초록 기준으로 GC-LLM 은 DCLM 의 13.5배, Nemotron-CC 의 1.3배 토큰을 남긴다.

- **언어 모델 품질**: 2.9B 규모에서 GC-Cascade 는 Olmix 51개 과제 평가에서 기준선보다 최저 bpb 가 7.6~14.6% 낮았다(본문 5.2절). 작은 예산에서는 DCLM 이 앞서지만 고유 토큰이 적어 반복 학습이 시작되면 빨리 나빠지고, 1B·2.9B 에서는 GC-Cascade 가 Olmix 와 Uncheatable Eval 모두에서 가장 낮은 bpb 에 이른다. 157M 에서는 GC-LLM 이 GC-Cascade 보다 약간 낫다.
- **도메인별 혼합**: MMLU STEM·인문·사회과학 각각에 맞춘 혼합에서 1B 규모 최고 선택지 로그 확률이 세 도메인 모두 GC-Cascade 가 가장 높았다(그림 5).
- **추출 품질**: 자체 412문서 개발셋에서 Resiliparse 포크(GC-Cascade)는 ROUGE-5 F1 0.828, GLM-5.3 기반 GC-LLM 은 0.895 로 기존 추출기보다 높았다. WebMainBench 에서는 함께 개발된 MinerU-HTML(F1 0.900)을 제외한 기준선을 앞섰다. 기존 추출기가 댓글 출처 표기와 수식을 많이 버리는 반면(Trafilatura 40%·44%), GC 추출기는 출처 표기 90% 이상, 수식 82% 이상을 남겼다.
- **다양성**: 1,000쪽의 문서 간 4-gram 반복률(SRS)이 GC 추출은 규칙 기반과 비슷한 약 2.75 수준이었고, WRAP 방식 재작성은 1.7~3.3배 높아졌다.
- **커버리지**: 주제 분포가 무필터 Resiliparse 와 비슷하며, URL 기준으로 DCLM 문서의 87.3%, FineWeb-Edu 문서의 82.8% 를 포함한다.

## 한계와 시사점

- **환각**: 1,000쪽 중 주요 환각이 있는 페이지 비율은 Qwen3-8B 증류 1.6%, GPT-OSS-120B 2.0%, GLM-5.3 0.3% 였고, 규칙 기반 추출(GC-Cascade 0.1%)은 거의 없었다. API 문서의 경로를 지어내거나 반복 루프에 빠지는 사례가 있었으며, 최종 캐스케이드는 Resiliparse 기반 추출기를 써서 이 문제를 피한다. 판정은 gemini-3-flash-preview 가 맡았다.
- **LLM 의 편향**: 명세에 없는 부분에서 모델이 편집 판단을 하거나, 안전하지 않거나 성인용인 내용 추출을 거부하는 일이 있다.
- **명세 변경 비용**: 명세를 바꾸면 GC-LLM 라벨과 분류기를 다시 만들어야 한다. 라벨링이 비용을 지배하며 약 9천만 페이지 라벨에 약 8×10^21 FLOPs 가 든다.
- **실험 범위**: 결과는 DCLM 400M-1x 고정 풀에서 데이터 양을 제한해 대규모 데이터 한계 상황을 흉내 낸 것이며, 최대 2.9B 모델까지다. 게재처 없는 프리프린트다.

AI 인프라 관점에서 이 연구는 사전학습 데이터 파이프라인을 '비싼 LLM 판단 → 싼 모델 캐스케이드 증류'로 설계하는 사례다. 고정 크롤에서 고유 토큰을 크게 늘리므로, 데이터 반복이 병목이 되는 대규모 학습([DeepSeek-V3.2](deepseek-v3-2.md) 같은 수십조 토큰 학습)에서 데이터 공급 쪽 제약을 완화할 수 있다.

## 관련 항목

- [AI 인프라 지도 (Overview)](../concepts/ai-infra-overview.md)
- [DeepSeek-V3.2: Pushing the Frontier of Open Large Language Models](deepseek-v3-2.md)
- [GLM-5: from Vibe Coding to Agentic Engineering](glm-5.md)
- [DeepSeek-R1: Incentivizing Reasoning Capability in LLMs via Reinforcement Learning](deepseek-r1.md)
- [사전학습 데이터 큐레이션 (Pretraining Data Curation)](../concepts/pretraining-data-curation.md)

## 참고문헌

- Michael J. Ryan, William Held, Suhas Kotha, Yejin Choi, Diyi Yang, Percy Liang (2026). *Generative Curation Yields Bigger and Better Data for Pretraining LLMs*. arXiv preprint. arXiv:2612.02061 — https://arxiv.org/abs/2612.02061
