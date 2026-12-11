#!/usr/bin/env python3
"""inbox/ 에 올라온 논문 → OKF 위키 노트 (LLM-Wiki 자동 구현).

입력 (inbox/):
  - *.pdf                       : 논문 PDF
  - *.md / *.txt (README.md 제외): 한 줄에 하나씩 arXiv ID·arXiv URL·PDF URL
  - env ARXIV_IDS               : 공백/쉼표로 구분한 arXiv ID (workflow_dispatch 입력)

논문마다:
  1. PDF 확보 (+ arXiv ID 가 있으면 arXiv 메타데이터 조회)
  2. 중복 검사 (arXiv ID · PDF sha256 · 정규화 제목)
  3. Claude 1회 호출 (PDF 를 document 블록으로 전달, 구조화 출력 JSON)
     → 섹션·요약·태그·본문·관련 노트·신규 개념 노트
  4. 코드가 노트를 조립: 서지정보는 arXiv 메타데이터가 있으면 그것으로 덮어쓰고(환각 방지),
     ⭐ 등급은 게재처 문자열을 VENUE 규칙으로 코드가 판정, 본문의 깨진 링크는 평문으로 바꾼다
  5. 관련 노트에 '## 관련 논문' 백링크 추가 (위키가 서로 엮이도록)
  6. PDF 를 sources/pdf/<slug>.pdf 로 옮기고 inbox 에서 제거
실패한 입력은 inbox/failed/ 로 옮기고 사유(.error.txt)를 남긴다 — 다른 논문 처리는 계속한다.
마지막으로 log.md 갱신 + scripts/build_wiki.py 로 인덱스 재생성.

Env:
  ANTHROPIC_API_KEY  필수 (DRY_RUN 이 아니면)
  ANTHROPIC_MODEL    기본 claude-opus-5-5
  ANTHROPIC_EFFORT   기본 high (low|medium|high|xhigh|max)
  MAX_PAPERS         기본 10 (한 번에 처리할 최대 편수, 나머지는 다음 실행)
  DRY_RUN            1 이면 inbox 해석·중복 검사만 출력
  COMMIT_MSG_FILE    지정하면 커밋 메시지를 이 파일에 쓴다 (CI)
  WIKI_ROOT          저장소 루트 (기본: scripts/ 의 상위)
"""
import base64
import datetime
import glob
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import time
import unicodedata
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("WIKI_ROOT") or os.path.dirname(HERE)
INBOX = os.path.join(ROOT, "inbox")
FAILED = os.path.join(INBOX, "failed")
PDF_DIR = os.path.join(ROOT, "sources", "pdf")

MODEL = os.environ.get("ANTHROPIC_MODEL") or "claude-opus-5-5"
EFFORT = os.environ.get("ANTHROPIC_EFFORT") or "high"
MAX_PAPERS = int(os.environ.get("MAX_PAPERS") or "10")
DRY_RUN = (os.environ.get("DRY_RUN") or "").lower() in ("1", "true", "yes")
TODAY = datetime.date.today().isoformat()

# 논문이 들어갈 수 있는 섹션 (concepts·tools 는 사람이/신규 개념으로만 채운다)
PAPER_SECTIONS = {
    "training":  "분산 학습 시스템 (병렬화, 샤딩, 정밀도, 통신 최적화, 장애 내성, 학습 효율)",
    "inference": "추론·서빙 (서빙 엔진, 배칭·스케줄링, KV 캐시, 추측 디코딩, 프리필/디코드 분리, 양자화 서빙)",
    "kernels":   "커널·컴파일러 (어텐션 커널, 연산 융합, GPU 프로그래밍, ML 컴파일러)",
    "systems":   "클러스터·시스템 (GPU 클러스터 스케줄링, 집합 통신·네트워크, 스토리지·체크포인트, 운영)",
    "hardware":  "하드웨어 (GPU·TPU·가속기 아키텍처, 메모리·인터커넥트)",
    "surveys":   "서베이·튜토리얼 (분야를 넓게 정리한 논문)",
}
ALL_DIRS = ["concepts", "training", "inference", "kernels", "systems", "hardware", "surveys", "tools"]

# --------------------------------------------------------------------------- #
# ⭐ 등급 — CLAUDE.md 의 기준과 같은 목록 (바꿀 때는 두 곳을 함께 고친다)
# --------------------------------------------------------------------------- #
TOP_TIER = [  # (표시 이름, 정규식)
    # 일반 AI/ML · DM · NLP · CV
    ("NeurIPS", r"\bNeurIPS\b|\bNIPS\b|Neural Information Processing Systems"),
    ("ICML", r"\bICML\b|International Conference on Machine Learning"),
    ("ICLR", r"\bICLR\b|International Conference on Learning Representations"),
    ("AAAI", r"\bAAAI\b"), ("IJCAI", r"\bIJCAI\b"),
    ("KDD", r"\bKDD\b|Knowledge Discovery and Data Mining"),
    ("WWW", r"\bWWW\b|The Web Conference|TheWebConf"),
    ("ACL", r"\bACL\b"), ("EMNLP", r"\bEMNLP\b"), ("NAACL", r"\bNAACL\b"),
    ("CVPR", r"\bCVPR\b"), ("ICCV", r"\bICCV\b"), ("ECCV", r"\bECCV\b"),
    ("JMLR", r"\bJMLR\b|Journal of Machine Learning Research"),
    ("TPAMI", r"\bT-?PAMI\b|Pattern Analysis and Machine Intelligence"), ("TMLR", r"\bTMLR\b"),
    # 시스템 · 아키텍처 · HPC · 네트워크 · DB (AI 인프라의 1차 게재처)
    ("OSDI", r"\bOSDI\b|Operating Systems Design and Implementation"),
    ("SOSP", r"\bSOSP\b|Symposium on Operating Systems Principles"),
    ("NSDI", r"\bNSDI\b|Networked Systems Design and Implementation"),
    ("EuroSys", r"\bEuroSys\b"),
    ("USENIX ATC", r"\bATC\b|Annual Technical Conference"),
    ("MLSys", r"\bMLSys\b|Conference on Machine Learning and Systems"),
    ("ASPLOS", r"\bASPLOS\b|Architectural Support for Programming Languages"),
    ("ISCA", r"\bISCA\b|International Symposium on Computer Architecture"),
    ("MICRO", r"\bMICRO\b|International Symposium on Microarchitecture"),
    ("HPCA", r"\bHPCA\b|High-Performance Computer Architecture"),
    ("SC", r"\bSC\s?['’]?\d{2}\b|\bSC\s20\d{2}\b|International Conference for High Performance Computing, Networking"),
    ("PPoPP", r"\bPPoPP\b|Principles and Practice of Parallel Programming"),
    ("SIGCOMM", r"\bSIGCOMM\b"),
    ("FAST", r"\bFAST\s?['’]?\d{2}\b|File and Storage Technologies"),
    ("VLDB", r"\bVLDB\b|\bPVLDB\b"), ("SIGMOD", r"\bSIGMOD\b"),
]
SEMI_TIER = [
    ("SoCC", r"\bSoCC\b"), ("ICS", r"\bICS\b"), ("IPDPS", r"\bIPDPS\b"), ("HPDC", r"\bHPDC\b"),
    ("CLUSTER", r"\bCLUSTER\b"), ("Middleware", r"\bMiddleware\b"), ("DAC", r"\bDAC\b"),
    ("ICPP", r"\bICPP\b"), ("TPDS", r"\bTPDS\b|Transactions on Parallel and Distributed Systems"),
    ("IEEE TC", r"Transactions on Computers"), ("IEEE Micro", r"\bIEEE Micro\b"),
]


def venue_tier(venue):
    """게재처 문자열 → ('top'|'semi'|'', 표시 이름). 워크숍·arXiv 는 등급 없음."""
    v = venue or ""
    if not v or re.search(r"workshop|arxiv|preprint|미확인|under review|submitted", v, re.I):
        return "", ""
    for name, pat in TOP_TIER:
        if re.search(pat, v):
            return "top", name
    for name, pat in SEMI_TIER:
        if re.search(pat, v):
            return "semi", name
    return "", ""


# --------------------------------------------------------------------------- #
# 유틸
# --------------------------------------------------------------------------- #
ARXIV_ID_RE = re.compile(r"(?<![\d.])(\d{4}\.\d{4,5})(?:v\d+)?(?![\d])")
ARXIV_URL_RE = re.compile(r"arxiv\.org/(?:abs|pdf|html)/(\d{4}\.\d{4,5})(?:v\d+)?", re.I)
URL_RE = re.compile(r"https?://[^\s<>()\"']+")


def _http_get(url, timeout=90):
    req = urllib.request.Request(url, headers={"User-Agent": "llmwiki-ai-infra-bot/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read(), r.headers.get("Content-Type", "")


def norm_title(t):
    return re.sub(r"[^a-z0-9]+", " ", (t or "").lower()).strip()


def slugify(text, used):
    t = unicodedata.normalize("NFKD", text or "")
    t = re.sub(r"[^a-zA-Z0-9]+", "-", t.lower()).strip("-")
    t = "-".join([w for w in t.split("-") if w][:6]) or "paper"
    slug, n = t, 2
    while slug in used:
        slug, n = f"{t}-{n}", n + 1
    used.add(slug)
    return slug


def _scalar(x):
    """YAML 스칼라 — 문자열로 되돌아오지 않을 값(예: arXiv ID 2309.06180 → float)은 따옴표."""
    if isinstance(x, bool):
        return "true" if x else "false"
    if isinstance(x, (int, float)):
        return str(x)
    s = str(x).replace("\n", " ").strip()
    needs = (s == "" or s[0] in "!&*?|>%@`\"'#,[]{} -" or ": " in s or s.endswith(":") or " #" in s)
    if not needs:
        try:
            needs = not isinstance(yaml.safe_load(s), str)
        except yaml.YAMLError:
            needs = True
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"' if needs else s


def frontmatter(d):
    out = ["---"]
    for k, v in d.items():
        if v is None or v == "" or v == []:
            continue
        out.append(f"{k}: [{', '.join(_scalar(x) for x in v)}]" if isinstance(v, list) else f"{k}: {_scalar(v)}")
    out.append("---")
    return "\n".join(out)


def read_fm(path):
    with open(path, encoding="utf-8") as f:
        text = f.read()
    m = re.match(r"^---\n(.*?)\n---", text, re.DOTALL)
    try:
        return (yaml.safe_load(m.group(1)) or {}) if m else {}
    except yaml.YAMLError:
        return {}


# --------------------------------------------------------------------------- #
# 위키 현재 상태
# --------------------------------------------------------------------------- #
def wiki_state():
    catalog, arxiv_ids, shas, titles = {}, {}, {}, {}
    for d in ALL_DIRS:
        for path in sorted(glob.glob(os.path.join(ROOT, d, "*.md"))):
            if os.path.basename(path) == "index.md":
                continue
            fm = read_fm(path)
            slug = os.path.basename(path)[:-3]
            rel = f"{d}/{slug}.md"
            catalog[slug] = {"slug": slug, "dir": d, "title": str(fm.get("title") or slug),
                             "description": str(fm.get("description") or "")}
            if fm.get("arxiv"):
                arxiv_ids[str(fm["arxiv"]).strip()] = rel
            if fm.get("source_sha256"):
                shas[str(fm["source_sha256"])] = rel
            if fm.get("title") and d not in ("concepts", "tools"):
                titles[norm_title(str(fm["title"]))] = rel
    return catalog, arxiv_ids, shas, titles


# --------------------------------------------------------------------------- #
# 입력 수집
# --------------------------------------------------------------------------- #
def collect_inputs():
    """inbox 를 훑어 처리할 항목 목록을 만든다.
    항목: {"kind": "pdf", "path"} | {"kind": "link", "file", "line", "arxiv"|"url"} | {"kind": "dispatch", "arxiv"}"""
    items = []
    for raw in re.split(r"[\s,]+", os.environ.get("ARXIV_IDS") or ""):
        m = ARXIV_URL_RE.search(raw) or ARXIV_ID_RE.fullmatch(raw.strip()) if raw.strip() else None
        if m:
            items.append({"kind": "dispatch", "arxiv": m.group(1), "label": f"arXiv:{m.group(1)}"})
    if not os.path.isdir(INBOX):
        return items
    for name in sorted(os.listdir(INBOX)):
        path = os.path.join(INBOX, name)
        if not os.path.isfile(path) or name.startswith("."):
            continue
        low = name.lower()
        if low.endswith(".pdf"):
            items.append({"kind": "pdf", "path": path, "label": name})
        elif low.endswith((".md", ".txt")) and low != "readme.md":
            with open(path, encoding="utf-8") as f:
                for line in f.read().splitlines():
                    s = line.strip()
                    if not s or s.startswith(("#", ">", "<!--")):
                        continue
                    m = ARXIV_URL_RE.search(s)
                    bare = re.sub(r"^[-*\d.)\s\[\]x]*", "", s)  # '- ', '1. ', '- [ ] ' 등 목록 기호 제거
                    m2 = m or ARXIV_ID_RE.match(bare) or re.match(r"arxiv:\s*(\d{4}\.\d{4,5})", bare, re.I)
                    if m2:
                        items.append({"kind": "link", "file": path, "line": line, "arxiv": m2.group(1),
                                      "label": f"arXiv:{m2.group(1)}"})
                        continue
                    u = URL_RE.search(s)
                    if u:
                        items.append({"kind": "link", "file": path, "line": line, "url": u.group(0).rstrip(".,;"),
                                      "label": u.group(0)})
    return items


# --------------------------------------------------------------------------- #
# arXiv · PDF
# --------------------------------------------------------------------------- #
ATOM = "{http://www.w3.org/2005/Atom}"
ARX = "{http://arxiv.org/schemas/atom}"


def fetch_arxiv_meta(aid):
    raw, _ = _http_get("https://export.arxiv.org/api/query?" + urllib.parse.urlencode({"id_list": aid}))
    entry = ET.fromstring(raw).find(f"{ATOM}entry")
    if entry is None or not (entry.findtext(f"{ATOM}title") or "").strip():
        raise ValueError(f"arXiv:{aid} 메타데이터를 찾지 못함")
    published = (entry.findtext(f"{ATOM}published") or "")[:10]
    return {
        "id": aid,
        "title": " ".join((entry.findtext(f"{ATOM}title") or "").split()),
        "authors": [a.findtext(f"{ATOM}name").strip() for a in entry.findall(f"{ATOM}author")
                    if a.findtext(f"{ATOM}name")],
        "year": int(published[:4]) if published[:4].isdigit() else None,
        "journal_ref": " ".join((entry.findtext(f"{ARX}journal_ref") or "").split()),
        "comment": " ".join((entry.findtext(f"{ARX}comment") or "").split()),
        "abs_url": f"https://arxiv.org/abs/{aid}",
    }


def fetch_arxiv_pdf(aid):
    data, _ = _http_get(f"https://arxiv.org/pdf/{aid}")
    if not data.startswith(b"%PDF"):
        raise ValueError(f"arXiv:{aid} PDF 다운로드 실패")
    return data


def pdf_text(data, max_pages=None):
    from pypdf import PdfReader
    reader = PdfReader(io.BytesIO(data))
    pages = reader.pages if max_pages is None else reader.pages[:max_pages]
    return "\n\n".join((p.extract_text() or "") for p in pages), len(reader.pages)


def detect_arxiv_id(data, filename=""):
    m = ARXIV_ID_RE.search(os.path.basename(filename))
    if m:
        return m.group(1)
    try:
        first, _ = pdf_text(data, max_pages=2)
    except Exception:
        return None
    m = re.search(r"arXiv:\s*(\d{4}\.\d{4,5})(?:v\d+)?", first)
    return m.group(1) if m else None


# --------------------------------------------------------------------------- #
# Claude 호출
# --------------------------------------------------------------------------- #
def note_schema():
    s = lambda: {"type": "string"}  # noqa: E731
    arr = lambda item: {"type": "array", "items": item}  # noqa: E731
    concept = {"type": "object", "additionalProperties": False,
               "required": ["slug", "title", "description", "body"],
               "properties": {"slug": s(), "title": s(), "description": s(), "body": s()}}
    props = {
        "title": s(), "short_name": s(), "authors": arr(s()), "year": {"type": "integer"},
        "venue": s(), "venue_evidence": s(), "arxiv_id": s(),
        "section": {"type": "string", "enum": list(PAPER_SECTIONS)},
        "description": s(), "tags": arr(s()), "body": s(),
        "related": arr(s()), "new_concepts": arr(concept),
    }
    return {"type": "object", "additionalProperties": False, "required": list(props), "properties": props}


def build_prompt(catalog, meta, extra_hint=""):
    cat_lines = "\n".join(f"- {c['slug']}  [{c['dir']}/]  {c['title']} — {c['description'][:80]}"
                          for c in catalog.values()) or "(아직 노트 없음)"
    sections = "\n".join(f"- {k}: {v}" for k, v in PAPER_SECTIONS.items())
    meta_txt = "없음 (PDF 에서 직접 읽을 것)"
    if meta:
        meta_txt = (f"제목: {meta['title']}\n저자: {', '.join(meta['authors'][:20])}\n연도: {meta['year']}\n"
                    f"arXiv: {meta['id']}\njournal_ref: {meta['journal_ref'] or '-'}\ncomment: {meta['comment'] or '-'}")
    return f"""당신은 'AI Infra 지식 위키'(OKF 형식, 한국어)에 논문 노트를 작성하는 AI 시스템 연구자입니다.
첨부한 논문을 끝까지 읽고 아래 JSON 스키마대로만 답하세요.

## arXiv 메타데이터 (있으면 서지정보의 정답)
{meta_txt}
{extra_hint}
## 섹션 (section 은 하나만)
{sections}

## 필드 작성 규칙
- title: 논문 원제목(영문 그대로). authors: 저자 전원(원문 표기). year: 게재/공개 연도, 모르면 0.
- short_name: 시스템·기법 이름이 있으면 그 이름(예: "vLLM", "ZeRO"), 없으면 제목 핵심 2~4단어(영문). 파일명에 쓰인다.
- venue: 정식 게재처를 '학회약칭 연도' 형식으로(예: "OSDI 2024", "NeurIPS 2023"). 논문 본문·각주·메타데이터의
  journal_ref/comment 에 근거가 있을 때만 적는다. 근거가 없으면 "arXiv preprint", 판단 불가면 "(미확인)".
  워크숍이면 반드시 "Workshop" 을 포함해 적는다.
- venue_evidence: venue 의 근거가 된 원문 문구를 그대로 짧게 인용(없으면 빈 문자열).
- arxiv_id: 논문에 표기된 arXiv ID(예: "2309.06180"), 없으면 빈 문자열.
- description: 한국어 한 문장 요약(무엇을 해결했고 핵심 수단이 무엇인지).
- tags: 소문자-하이픈 영문 태그 4~7개(예: kv-cache, pipeline-parallelism, llm-serving).
- body: 한국어 마크다운 본문. H1 제목은 쓰지 말고 다음 '## ' 섹션을 이 순서로 쓴다:
  `## 문제` → `## 방법` → `## 핵심 기여` → `## 결과` → `## 한계와 시사점`.
  분량 600~1200 단어. 수치(속도 향상, 처리량, 규모)는 **논문에 적힌 값만** 실험 조건과 함께 적고,
  확인할 수 없는 내용은 쓰지 않는다. 필요하면 표·목록을 써도 된다.
  다른 노트를 본문에서 링크할 때는 아래 카탈로그의 slug 만 쓰고, 같은 섹션이면 [이름](slug.md),
  다른 섹션 D 이면 [이름](../D/slug.md) 형식(모든 노트는 한 단계 깊이).
  '## 관련 항목'·'## 참고문헌'은 쓰지 말 것(코드가 붙인다).
- related: 이 논문과 직접 관련된 카탈로그 slug 3~8개(개념·도구·다른 논문). 카탈로그에 없는 slug 금지.
- new_concepts: 이 논문 이해에 핵심인데 카탈로그에 **없는** 일반 개념이 있으면 최대 2개(없으면 []).
  slug 는 영문 kebab-case, title 은 "한국어 (English)" 형식, body 는 '## 정의'·'## 왜 중요한가' 두 섹션의
  150~300 단어 한국어 설명(특정 논문의 수치 없이 일반 개념으로). 특정 시스템 이름은 개념이 아니다.

## 카탈로그 (slug [dir/] 제목 — 설명)
{cat_lines}
"""


def call_claude(client, content):
    """구조화 출력(JSON)으로 1회 호출. 거부 시 서버측 fallback(가능할 때) → 일반 호출."""
    import anthropic
    kwargs = dict(
        model=MODEL, max_tokens=32000,
        output_config={"effort": EFFORT, "format": {"type": "json_schema", "schema": note_schema()}},
        messages=[{"role": "user", "content": content}],
    )
    try:
        with client.beta.messages.stream(betas=["server-side-fallback-2026-07-01"], fallbacks="default",
                                         **kwargs) as stream:
            msg = stream.get_final_message()
    except anthropic.BadRequestError as e:  # 모델/구성이 fallbacks 를 받지 않으면 일반 호출
        print(f"[info] fallback 없이 재시도: {getattr(e, 'message', e)}", file=sys.stderr)
        with client.messages.stream(**kwargs) as stream:
            msg = stream.get_final_message()
    if msg.stop_reason == "refusal":
        raise RuntimeError(f"모델이 거부함: {getattr(msg, 'stop_details', None)}")
    if msg.stop_reason == "max_tokens":
        raise RuntimeError("출력이 max_tokens 에서 잘림")
    text = next(b.text for b in msg.content if getattr(b, "type", "") == "text")
    u = msg.usage
    print(f"    tokens in={u.input_tokens} out={u.output_tokens} model={msg.model}")
    return json.loads(text)


def paper_content(pdf_bytes, filename, prompt):
    """PDF 가 API 한도(32MB 요청·600쪽) 안이면 document 블록, 아니면 추출 텍스트."""
    pages = None
    try:
        _, pages = pdf_text(pdf_bytes, max_pages=0)
    except Exception:
        pass
    if len(pdf_bytes) <= 24 * 1024 * 1024 and (pages is None or pages <= 600):
        doc = {"type": "document", "title": filename[:200],
               "source": {"type": "base64", "media_type": "application/pdf",
                          "data": base64.standard_b64encode(pdf_bytes).decode("ascii")}}
        return [doc, {"type": "text", "text": prompt}], None
    text, pages = pdf_text(pdf_bytes)
    note = f"PDF 가 커서({len(pdf_bytes) // (1024 * 1024)}MB, {pages}쪽) 텍스트 추출본으로 작성"
    limit = 1_500_000
    if len(text) > limit:
        note += f" — 앞 {limit:,}자만 사용(그림·표 누락 가능)"
        text = text[:limit]
    return [{"type": "text", "text": f"<paper_text>\n{text}\n</paper_text>"}, {"type": "text", "text": prompt}], note


# --------------------------------------------------------------------------- #
# 노트 조립
# --------------------------------------------------------------------------- #
LINK_RE = re.compile(r"(?<!\!)\[([^\]]+)\]\(([^)]+)\)")


def link_to(from_dir, slug, catalog, label=None):
    e = catalog[slug]
    path = f"{slug}.md" if e["dir"] == from_dir else f"../{e['dir']}/{slug}.md"
    return f"[{label or e['title']}]({path})"


def sanitize_links(body, from_dir, catalog):
    """카탈로그에 없는 .md 링크는 평문으로, 경로가 틀린 링크는 바로잡는다."""
    def repl(m):
        label, url = m.group(1), m.group(2)
        if re.match(r"^[a-z]+://", url) or url.startswith("#"):
            return m.group(0)
        slug = os.path.basename(url.split("#", 1)[0])
        slug = slug[:-3] if slug.endswith(".md") else slug
        return link_to(from_dir, slug, catalog, label) if slug in catalog else label
    return LINK_RE.sub(repl, body)


def clean_tags(tags):
    out = []
    for t in tags or []:
        t = re.sub(r"[^a-z0-9-]+", "-", str(t).lower()).strip("-")
        if t and t not in out:
            out.append(t)
    return (["ai-infra"] + [t for t in out if t != "ai-infra"])[:8]


def fmt_authors(authors):
    a = list(authors or [])
    return ", ".join(a[:6]) + (" et al." if len(a) > 6 else "")


def assemble_paper(j, meta, section, slug, pdf_rel, sha, src_url, catalog, note_extra):
    title = (meta or {}).get("title") or j["title"].strip()
    authors = (meta or {}).get("authors") or [a for a in j.get("authors", []) if a.strip()]
    year = (meta or {}).get("year") or (j.get("year") or None)
    aid = (meta or {}).get("id") or (j.get("arxiv_id") or "").strip() or None
    venue = (j.get("venue") or "").strip() or "(미확인)"
    tier, vname = venue_tier(venue)
    resource = (meta or {}).get("abs_url") or (f"https://arxiv.org/abs/{aid}" if aid else src_url)

    fm = {
        "type": "Survey" if section == "surveys" else "Research Paper",
        "title": title,
        "description": (j.get("description") or "").strip() or title,
        "tags": clean_tags(j.get("tags")),
        "authors": authors[:20],
        "year": year,
        "venue": venue,
        "venue_tier": {"top": "top-tier", "semi": "semi-top"}.get(tier, ""),
        "must_read": tier == "top",
        "arxiv": aid,
        "resource": resource,
        "source_pdf": pdf_rel,
        "source_sha256": sha,
        "generated_by": f"{MODEL} (auto-ingest)",
        "timestamp": TODAY,
    }
    h1 = f"# ⭐ {title}" if tier == "top" else f"# {title}"
    lines = [h1, ""]
    if tier == "top":
        lines += [f"> ⭐ **필독 (MUST-READ)** · 탑티어 학회 게재: **{venue}**", ""]
    elif tier == "semi":
        lines += [f"> 🏅 우수 학회·저널 게재: **{venue}**", ""]
    src = [f"[PDF](../{pdf_rel})"] if pdf_rel else []
    if aid:
        src.append(f"[arXiv:{aid}](https://arxiv.org/abs/{aid})")
    elif src_url:
        src.append(f"[원문 링크]({src_url})")
    lines += [f"> 📄 원문: {' · '.join(src) or '(없음)'} · 게재처: {venue} · "
              f"Claude 자동 작성 노트 — 수치·주장은 원문으로 확인", ""]
    if j.get("venue_evidence"):
        lines += [f"> 게재처 근거: “{j['venue_evidence'].strip()[:200]}”", ""]
    if note_extra:
        lines += [f"> ⚠️ {note_extra}", ""]
    lines.append(f"**한 줄 요약:** {fm['description']}")
    lines.append("")
    lines.append(sanitize_links((j.get("body") or "").strip(), section, catalog))

    related = [s for s in dict.fromkeys(j.get("related") or []) if s in catalog and s != slug]
    if related:
        lines += ["", "## 관련 항목", ""] + [f"- {link_to(section, s, catalog)}" for s in related]
    venue_ref = venue if venue not in ("(미확인)",) else "게재처 미확인"
    ref = f"- {fmt_authors(authors)} ({year or 'n.d.'}). *{title}*. {venue_ref}."
    if aid:
        ref += f" arXiv:{aid} — https://arxiv.org/abs/{aid}"
    elif src_url:
        ref += f" — {src_url}"
    lines += ["", "## 참고문헌", "", ref, ""]
    return frontmatter(fm) + "\n\n" + "\n".join(lines), related, fm


def assemble_concept(c, paper_slug, paper_dir, paper_title, catalog):
    fm = {"type": "Concept", "title": c["title"].strip(), "description": c["description"].strip(),
          "tags": ["ai-infra", "concept"], "generated_by": f"{MODEL} (auto-ingest)", "timestamp": TODAY}
    body = sanitize_links(c["body"].strip(), "concepts", catalog)
    return (frontmatter(fm) + f"\n\n# {fm['title']}\n\n[← 개념 목록](index.md)\n\n{body}\n\n"
            f"## 관련 논문\n\n- [{paper_title}](../{paper_dir}/{paper_slug}.md)\n")


def add_backlink(note_path, link_line, target_rel):
    """note 의 '## 관련 논문' 섹션에 link_line 을 추가 (이미 있으면 그대로)."""
    with open(note_path, encoding="utf-8") as f:
        text = f.read()
    if f"({target_rel})" in text:
        return False
    heading = "## 관련 논문"
    if heading in text:
        start = text.index(heading) + len(heading)
        nxt = re.search(r"\n## ", text[start:])
        end = start + nxt.start() if nxt else len(text)
        section = text[start:end].rstrip("\n")
        text = text[:start] + section + "\n" + link_line + "\n" + ("\n" + text[end:].lstrip("\n") if nxt else "")
    else:
        text = text.rstrip("\n") + f"\n\n{heading}\n\n{link_line}\n"
    with open(note_path, "w", encoding="utf-8") as f:
        f.write(text)
    return True


# --------------------------------------------------------------------------- #
# inbox 정리
# --------------------------------------------------------------------------- #
def remove_line(path, line):
    with open(path, encoding="utf-8") as f:
        lines = f.read().splitlines()
    if line in lines:
        lines.remove(line)
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + ("\n" if lines else ""))


def fail(item, err):
    os.makedirs(FAILED, exist_ok=True)
    msg = f"{datetime.datetime.now().isoformat(timespec='seconds')} — {item['label']}\n{err}\n"
    if item["kind"] == "pdf":
        dest = os.path.join(FAILED, os.path.basename(item["path"]))
        shutil.move(item["path"], dest)
        with open(dest + ".error.txt", "w", encoding="utf-8") as f:
            f.write(msg)
    else:
        if item["kind"] == "link":
            remove_line(item["file"], item["line"])
        with open(os.path.join(FAILED, "links-failed.md"), "a", encoding="utf-8") as f:
            f.write(f"- {item.get('line', item['label']).strip()}  <!-- {str(err)[:300]} -->\n")


def done(item):
    if item["kind"] == "pdf" and os.path.exists(item["path"]):
        os.remove(item["path"])
    elif item["kind"] == "link":
        remove_line(item["file"], item["line"])


# --------------------------------------------------------------------------- #
def prepend_log(added, skipped, failed, deferred):
    p = os.path.join(ROOT, "log.md")
    text = "# 변경 이력 (Changelog)\n"
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            text = f.read()
    out = [f"## {TODAY} — 논문 자동 반영 (inbox)", ""]
    for a in added:
        star = "⭐ " if a["must_read"] else ""
        out.append(f"- {star}`{a['rel']}` — {a['title']} ({a['venue']})"
                   + (f" · 신규 개념: {', '.join(a['concepts'])}" if a["concepts"] else "")
                   + (f" · 백링크 {a['backlinks']}곳" if a["backlinks"] else ""))
        if a.get("note"):
            out.append(f"  - ⚠️ {a['note']}")
    for s in skipped:
        out.append(f"- 건너뜀(이미 있음): {s}")
    for f_ in failed:
        out.append(f"- ❌ 실패: {f_} → `inbox/failed/` 확인")
    if deferred:
        out.append(f"- 다음 실행으로 미룸: {deferred}건 (MAX_PAPERS={MAX_PAPERS})")
    entry = "\n".join(out) + "\n"
    idx = text.find("\n## ")
    new = (text[:idx + 1] + entry + "\n" + text[idx + 1:]) if idx != -1 else text.rstrip() + "\n\n" + entry
    with open(p, "w", encoding="utf-8") as f:
        f.write(new)


def process(item, client, catalog, arxiv_ids, shas, titles, used):
    """논문 1편 처리 → added dict | ('skip', 사유)"""
    meta, pdf, src_url, filename = None, None, None, item["label"]
    aid = item.get("arxiv")
    if item["kind"] == "pdf":
        with open(item["path"], "rb") as f:
            pdf = f.read()
        if not pdf.startswith(b"%PDF"):
            raise ValueError("PDF 파일이 아님")
        filename = os.path.basename(item["path"])
        aid = detect_arxiv_id(pdf, filename)
    elif item.get("url"):
        src_url = item["url"]
        pdf, ctype = _http_get(src_url)
        if not pdf.startswith(b"%PDF"):
            raise ValueError(f"PDF 가 아닌 링크입니다(Content-Type: {ctype}). PDF 주소나 arXiv 링크를 넣어 주세요")
        filename = os.path.basename(urllib.parse.urlparse(src_url).path) or "paper.pdf"
        aid = detect_arxiv_id(pdf, filename)

    if aid and aid in arxiv_ids:
        return ("skip", f"{item['label']} → {arxiv_ids[aid]}")
    if aid:
        try:
            meta = fetch_arxiv_meta(aid)
        except Exception as e:
            print(f"    [warn] arXiv 메타데이터 조회 실패({e}) — PDF 내용으로 진행", file=sys.stderr)
        if pdf is None:
            pdf = fetch_arxiv_pdf(aid)
            time.sleep(3)  # arXiv 예의상 간격
    sha = hashlib.sha256(pdf).hexdigest()
    if sha in shas:
        return ("skip", f"{item['label']} → {shas[sha]} (같은 PDF)")
    if meta and norm_title(meta["title"]) in titles:
        return ("skip", f"{item['label']} → {titles[norm_title(meta['title'])]} (같은 제목)")

    if DRY_RUN:
        return ("skip", f"[DRY_RUN] 처리 예정: {item['label']} (arXiv:{aid or '-'}, {len(pdf) // 1024}KB)")

    content, note_extra = paper_content(pdf, filename, build_prompt(catalog, meta))
    j = call_claude(client, content)

    title = (meta or {}).get("title") or j["title"]
    if norm_title(title) in titles:
        return ("skip", f"{item['label']} → {titles[norm_title(title)]} (같은 제목)")
    section = j["section"] if j.get("section") in PAPER_SECTIONS else "systems"
    slug = slugify(j.get("short_name") or title, used)
    pdf_rel = f"sources/pdf/{slug}.pdf"
    os.makedirs(PDF_DIR, exist_ok=True)
    with open(os.path.join(ROOT, pdf_rel), "wb") as f:
        f.write(pdf)

    # 신규 개념 먼저 카탈로그에 넣어 본문·관련 항목에서 링크되게 한다
    new_concepts = []
    for c in (j.get("new_concepts") or [])[:2]:
        cslug = re.sub(r"[^a-z0-9-]+", "-", (c.get("slug") or "").lower()).strip("-")
        if not cslug or cslug in catalog or not c.get("title") or not c.get("body"):
            continue
        used.add(cslug)
        catalog[cslug] = {"slug": cslug, "dir": "concepts", "title": c["title"].strip(),
                          "description": c.get("description", "").strip()}
        new_concepts.append((cslug, c))
    catalog[slug] = {"slug": slug, "dir": section, "title": title, "description": j.get("description", "")}
    j["related"] = list(j.get("related") or []) + [cs for cs, _ in new_concepts]

    text, related, fm = assemble_paper(j, meta, section, slug, pdf_rel, sha, src_url, catalog, note_extra)
    rel = f"{section}/{slug}.md"
    with open(os.path.join(ROOT, rel), "w", encoding="utf-8") as f:
        f.write(text)
    for cslug, c in new_concepts:
        with open(os.path.join(ROOT, "concepts", f"{cslug}.md"), "w", encoding="utf-8") as f:
            f.write(assemble_concept(c, slug, section, title, catalog))

    # 관련 노트(신규 개념 제외)에 역방향 링크
    backlinks = 0
    new_slugs = {cs for cs, _ in new_concepts}
    for s in related:
        if s in new_slugs:
            continue
        e = catalog[s]
        target = f"{slug}.md" if e["dir"] == section else f"../{section}/{slug}.md"
        line = f"- [{title}]({target}) — {fm['description']}"
        if add_backlink(os.path.join(ROOT, e["dir"], f"{s}.md"), line, target):
            backlinks += 1

    if fm["arxiv"]:
        arxiv_ids[fm["arxiv"]] = rel
    shas[sha] = rel
    titles[norm_title(title)] = rel
    return {"rel": rel, "title": title, "venue": fm["venue"], "must_read": fm["must_read"],
            "concepts": [f"concepts/{cs}.md" for cs, _ in new_concepts], "backlinks": backlinks,
            "note": note_extra}


def main():
    items = collect_inputs()
    print(f"inbox 항목 {len(items)}건 (MAX_PAPERS={MAX_PAPERS}, model={MODEL}, effort={EFFORT})")
    if not items:
        print("처리할 논문이 없습니다.")
        return 0
    if not DRY_RUN and not os.environ.get("ANTHROPIC_API_KEY"):
        print("!! ANTHROPIC_API_KEY 가 없습니다. 저장소 Settings → Secrets → Actions 에 등록하세요.", file=sys.stderr)
        return 2

    catalog, arxiv_ids, shas, titles = wiki_state()
    used = set(catalog)
    client = None
    if not DRY_RUN:
        import anthropic
        client = anthropic.Anthropic()

    added, skipped, failed = [], [], []
    todo, deferred = items[:MAX_PAPERS], len(items[MAX_PAPERS:])
    for item in todo:
        print(f"  • {item['label']}")
        try:
            r = process(item, client, catalog, arxiv_ids, shas, titles, used)
        except Exception as e:  # 한 편이 실패해도 나머지는 계속
            print(f"    ❌ {type(e).__name__}: {e}", file=sys.stderr)
            if not DRY_RUN:
                fail(item, f"{type(e).__name__}: {e}")
            failed.append(item["label"])
            continue
        if isinstance(r, tuple):
            print(f"    → {r[1]}")
            if not DRY_RUN:
                done(item)
                skipped.append(r[1])
            continue
        done(item)
        added.append(r)
        print(f"    + {r['rel']}  ({r['venue']}){' ⭐' if r['must_read'] else ''}")

    if DRY_RUN or not (added or skipped or failed):
        return 0
    prepend_log(added, skipped, failed, deferred)
    subprocess.run([sys.executable, os.path.join(HERE, "build_wiki.py")], check=False,
                   env={**os.environ, "WIKI_ROOT": ROOT})

    msg_file = os.environ.get("COMMIT_MSG_FILE")
    if msg_file:
        head = f"wiki: ingest {len(added)} paper(s)" + (f", {len(failed)} failed" if failed else "")
        body = "\n".join([f"- {a['rel']} — {a['title']}" for a in added]
                         + [f"- skipped: {s}" for s in skipped] + [f"- failed: {f}" for f in failed])
        with open(msg_file, "w", encoding="utf-8") as f:
            f.write(head + "\n\n" + body + "\n")
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as f:
            f.write(f"### 논문 반영: {len(added)}건 추가 · {len(skipped)}건 건너뜀 · {len(failed)}건 실패\n\n")
            f.writelines(f"- {'⭐ ' if a['must_read'] else ''}`{a['rel']}` — {a['title']}\n" for a in added)
            f.writelines(f"- ❌ {x}\n" for x in failed)
    return 1 if failed and not added else 0


if __name__ == "__main__":
    sys.exit(main())
