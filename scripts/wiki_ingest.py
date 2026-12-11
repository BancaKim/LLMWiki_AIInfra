#!/usr/bin/env python3
"""inbox/ 의 논문 PDF → OKF 위키 노트. API 키 없이 Claude Code 세션이 쓰는 결정적 도우미.

논문을 읽고 내용을 쓰는 일은 Claude Code 세션(예약 작업)이 하고, 이 스크립트는 나머지를 코드로 한다:
중복 검사, ⭐ 등급 판정, 노트 조립(frontmatter·참고문헌·원문 링크), 깨진 링크 정리, 관련 노트 백링크,
신규 개념 노트, PDF 이동, log.md 기록. 절차서: automation/inbox-runbook.md

  python scripts/wiki_ingest.py scan                       # inbox 목록 + 중복 여부 + arXiv ID (JSON)
  python scripts/wiki_ingest.py catalog                    # 링크 가능한 노트 slug 목록
  python scripts/wiki_ingest.py tier "OSDI 2024"           # ⭐ 등급 확인
  python scripts/wiki_ingest.py add  --pdf inbox/x.pdf --note /tmp/x.json
  python scripts/wiki_ingest.py skip --pdf inbox/x.pdf --reason "이미 있음: inference/vllm.md"
  python scripts/wiki_ingest.py fail --pdf inbox/x.pdf --reason "PDF 손상"
  python scripts/build_wiki.py                             # 마지막에 인덱스 재생성 + 검사

add 의 --note JSON 필드 (모두 필수, 없으면 빈 값):
  title, short_name, authors[], year(int, 모르면 0), venue, venue_evidence, arxiv_id,
  section(training|inference|kernels|systems|hardware|surveys), description, tags[], body,
  related[] (catalog 의 slug), new_concepts[{slug, title, description, body}] (최대 2)
"""
import argparse
import datetime
import glob
import hashlib
import io
import json
import os
import re
import shutil
import sys
import unicodedata

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("WIKI_ROOT") or os.path.dirname(HERE)
TODAY = datetime.date.today().isoformat()
GENERATOR = "Claude Code (scheduled inbox ingest)"

PAPER_SECTIONS = {
    "training":  "분산 학습 시스템 (병렬화, 샤딩, 정밀도, 통신 최적화, 장애 내성, 학습 효율)",
    "inference": "추론·서빙 (서빙 엔진, 배칭·스케줄링, KV 캐시, 추측 디코딩, 프리필/디코드 분리, 양자화 서빙)",
    "kernels":   "커널·컴파일러 (어텐션 커널, 연산 융합, GPU 프로그래밍, ML 컴파일러)",
    "systems":   "클러스터·시스템 (GPU 클러스터 스케줄링, 집합 통신·네트워크, 스토리지·체크포인트, 운영)",
    "hardware":  "하드웨어 (GPU·TPU·가속기 아키텍처, 메모리·인터커넥트)",
    "surveys":   "서베이·튜토리얼 (분야를 넓게 정리한 논문)",
}
ALL_DIRS = ["concepts", "training", "inference", "kernels", "systems", "hardware", "surveys", "tools"]
REQUIRED = ["title", "short_name", "authors", "year", "venue", "venue_evidence", "arxiv_id", "section",
            "description", "tags", "body", "related", "new_concepts"]


def paths():
    inbox = os.path.join(ROOT, "inbox")
    return inbox, os.path.join(inbox, "failed"), os.path.join(ROOT, "sources", "pdf")


# --------------------------------------------------------------------------- #
# ⭐ 등급 — CLAUDE.md 의 기준과 같은 목록 (바꿀 때는 두 곳을 함께 고친다)
# --------------------------------------------------------------------------- #
TOP_TIER = [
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
    # 종합 학술지 본지만 (Nature Communications·Nature Machine Intelligence 등 자매지는 제외)
    ("Nature", r"^\s*Nature\b(?!\s+[A-Z])"), ("Science", r"^\s*Science\b(?!\s+[A-Z])"),
]
SEMI_TIER = [
    ("SoCC", r"\bSoCC\b"), ("ICS", r"\bICS\b"), ("IPDPS", r"\bIPDPS\b"), ("HPDC", r"\bHPDC\b"),
    ("CLUSTER", r"\bCLUSTER\b"), ("Middleware", r"\bMiddleware\b"), ("DAC", r"\bDAC\b"),
    ("ICPP", r"\bICPP\b"), ("TPDS", r"\bTPDS\b|Transactions on Parallel and Distributed Systems"),
    ("IEEE TC", r"Transactions on Computers"), ("IEEE Micro", r"\bIEEE Micro\b"),
]


def venue_tier(venue):
    """게재처 문자열 → ('top'|'semi'|'', 표시 이름). 워크숍·arXiv·미확인은 등급 없음."""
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
LINK_RE = re.compile(r"(?<!\!)\[([^\]]+)\]\(([^)]+)\)")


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


def pdf_info(data, filename=""):
    """(쪽수, 첫 2쪽에서 찾은 arXiv ID)"""
    pages, aid = None, None
    m = ARXIV_ID_RE.search(os.path.basename(filename))
    if m:
        aid = m.group(1)
    try:
        from pypdf import PdfReader
        reader = PdfReader(io.BytesIO(data))
        pages = len(reader.pages)
        if not aid:
            first = "\n".join((p.extract_text() or "") for p in reader.pages[:2])
            m = re.search(r"arXiv:\s*(\d{4}\.\d{4,5})(?:v\d+)?", first)
            aid = m.group(1) if m else None
    except Exception:
        pass
    return pages, aid


# --------------------------------------------------------------------------- #
# 노트 조립
# --------------------------------------------------------------------------- #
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


def assemble_paper(j, section, slug, pdf_rel, sha, catalog):
    title = j["title"].strip()
    authors = [a.strip() for a in j.get("authors") or [] if str(a).strip()]
    year = j.get("year") or None
    aid = (j.get("arxiv_id") or "").strip() or None
    venue = (j.get("venue") or "").strip() or "(미확인)"
    tier, _ = venue_tier(venue)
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
        "resource": f"https://arxiv.org/abs/{aid}" if aid else "",
        "source_pdf": pdf_rel,
        "source_sha256": sha,
        "generated_by": GENERATOR,
        "timestamp": TODAY,
    }
    lines = [f"# ⭐ {title}" if tier == "top" else f"# {title}", ""]
    if tier == "top":
        lines += [f"> ⭐ **필독 (MUST-READ)** · 탑티어 학회 게재: **{venue}**", ""]
    elif tier == "semi":
        lines += [f"> 🏅 우수 학회·저널 게재: **{venue}**", ""]
    src = [f"[PDF](../{pdf_rel})"] + ([f"[arXiv:{aid}](https://arxiv.org/abs/{aid})"] if aid else [])
    lines += [f"> 📄 원문: {' · '.join(src)} · 게재처: {venue} · Claude 자동 작성 노트 — 수치·주장은 원문으로 확인", ""]
    if (j.get("venue_evidence") or "").strip():
        lines += [f"> 게재처 근거: “{j['venue_evidence'].strip()[:200]}”", ""]
    lines += [f"**한 줄 요약:** {fm['description']}", "", sanitize_links((j.get("body") or "").strip(), section, catalog)]

    related = [s for s in dict.fromkeys(j.get("related") or []) if s in catalog and s != slug]
    if related:
        lines += ["", "## 관련 항목", ""] + [f"- {link_to(section, s, catalog)}" for s in related]
    ref = f"- {fmt_authors(authors)} ({year or 'n.d.'}). *{title}*. {venue if venue != '(미확인)' else '게재처 미확인'}."
    if aid:
        ref += f" arXiv:{aid} — https://arxiv.org/abs/{aid}"
    lines += ["", "## 참고문헌", "", ref, ""]
    return frontmatter(fm) + "\n\n" + "\n".join(lines), related, fm


def assemble_concept(c, paper_slug, paper_dir, paper_title, catalog):
    fm = {"type": "Concept", "title": c["title"].strip(), "description": c["description"].strip(),
          "tags": ["ai-infra", "concept"], "generated_by": GENERATOR, "timestamp": TODAY}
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


def log_line(line):
    """log.md 맨 위의 오늘 항목('## <날짜> — 논문 반영 (inbox)')에 한 줄 추가 (없으면 만든다)."""
    p = os.path.join(ROOT, "log.md")
    text = "# 변경 이력 (Changelog)\n"
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            text = f.read()
    heading = f"## {TODAY} — 논문 반영 (inbox)"
    if heading in text:
        start = text.index(heading) + len(heading)
        nxt = re.search(r"\n## ", text[start:])
        end = start + nxt.start() if nxt else len(text)
        block = text[start:end].rstrip("\n")
        text = text[:start] + block + "\n" + line + "\n" + ("\n" + text[end:].lstrip("\n") if nxt else "")
    else:
        idx = text.find("\n## ")
        entry = f"{heading}\n\n{line}\n"
        text = (text[:idx + 1] + entry + "\n" + text[idx + 1:]) if idx != -1 else text.rstrip() + "\n\n" + entry
    with open(p, "w", encoding="utf-8") as f:
        f.write(text)


# --------------------------------------------------------------------------- #
# 명령
# --------------------------------------------------------------------------- #
def _read_pdf(pdf):
    path = pdf if os.path.isabs(pdf) else os.path.join(ROOT, pdf)
    with open(path, "rb") as f:
        data = f.read()
    return path, data


def cmd_scan(_):
    inbox, _, _ = paths()
    _, arxiv_ids, shas, _ = wiki_state()
    out = []
    for name in sorted(os.listdir(inbox)) if os.path.isdir(inbox) else []:
        path = os.path.join(inbox, name)
        if not os.path.isfile(path) or name.startswith("."):
            continue
        rel = os.path.relpath(path, ROOT)
        if not name.lower().endswith(".pdf"):
            if name.lower() not in ("readme.md",):
                out.append({"pdf": rel, "ok": False, "problem": "PDF 가 아님 — 무시(사용자에게 알림)"})
            continue
        with open(path, "rb") as f:
            data = f.read()
        if not data.startswith(b"%PDF"):
            out.append({"pdf": rel, "ok": False, "problem": "PDF 형식이 아님(손상 또는 iCloud 자리표시자)"})
            continue
        sha = hashlib.sha256(data).hexdigest()
        pages, aid = pdf_info(data, name)
        dup = shas.get(sha) or (arxiv_ids.get(aid) if aid else None)
        out.append({"pdf": rel, "ok": True, "pages": pages, "size_kb": len(data) // 1024,
                    "arxiv_id": aid, "sha256": sha, "duplicate_of": dup})
    print(json.dumps(out, ensure_ascii=False, indent=2))


def cmd_catalog(_):
    catalog = wiki_state()[0]
    for c in catalog.values():
        print(f"{c['slug']}\t[{c['dir']}/]\t{c['title']} — {c['description'][:90]}")


def validate_note(j):
    missing = [k for k in REQUIRED if k not in j]
    if missing:
        raise SystemExit(f"note JSON 에 필드가 없습니다: {missing}")
    if j["section"] not in PAPER_SECTIONS:
        raise SystemExit(f"section 은 {list(PAPER_SECTIONS)} 중 하나여야 합니다: {j['section']!r}")
    if not str(j["title"]).strip() or not str(j["body"]).strip():
        raise SystemExit("title·body 는 비울 수 없습니다")
    for sec in ("## 문제", "## 방법", "## 핵심 기여", "## 결과", "## 한계와 시사점"):
        if sec not in j["body"]:
            raise SystemExit(f"body 에 '{sec}' 섹션이 없습니다")
    if re.match(r"\s*# ", j["body"]):
        raise SystemExit("body 에 H1 제목을 넣지 마세요 (코드가 붙입니다)")


def cmd_add(a):
    with open(a.note, encoding="utf-8") as f:
        j = json.load(f)
    validate_note(j)
    pdf_path, data = _read_pdf(a.pdf)
    sha = hashlib.sha256(data).hexdigest()
    catalog, arxiv_ids, shas, titles = wiki_state()
    aid = (j.get("arxiv_id") or "").strip()
    dup = shas.get(sha) or (arxiv_ids.get(aid) if aid else None) or titles.get(norm_title(j["title"]))
    if dup:
        raise SystemExit(f"이미 있는 논문입니다: {dup} — skip 명령을 쓰세요")

    used = set(catalog)
    section = j["section"]
    title = j["title"].strip()
    slug = slugify(j.get("short_name") or title, used)
    pdf_rel = f"sources/pdf/{slug}.pdf"
    os.makedirs(os.path.join(ROOT, "sources", "pdf"), exist_ok=True)
    shutil.move(pdf_path, os.path.join(ROOT, pdf_rel))

    new_concepts = []
    for c in (j.get("new_concepts") or [])[:2]:
        cslug = re.sub(r"[^a-z0-9-]+", "-", (c.get("slug") or "").lower()).strip("-")
        if cslug in catalog:
            # 같은 배치의 앞 논문이 이미 만든 개념 등: 새로 쓰지 않고 관련 링크로만 잇는다
            j.setdefault("related", [])
            if cslug not in j["related"]:
                j["related"].append(cslug)
            continue
        if not cslug or not c.get("title") or not c.get("body"):
            continue
        used.add(cslug)
        catalog[cslug] = {"slug": cslug, "dir": "concepts", "title": c["title"].strip(),
                          "description": c.get("description", "").strip()}
        new_concepts.append((cslug, c))
    catalog[slug] = {"slug": slug, "dir": section, "title": title, "description": j.get("description", "")}
    j["related"] = list(j.get("related") or []) + [cs for cs, _ in new_concepts]

    text, related, fm = assemble_paper(j, section, slug, pdf_rel, sha, catalog)
    rel = f"{section}/{slug}.md"
    with open(os.path.join(ROOT, rel), "w", encoding="utf-8") as f:
        f.write(text)
    for cslug, c in new_concepts:
        with open(os.path.join(ROOT, "concepts", f"{cslug}.md"), "w", encoding="utf-8") as f:
            f.write(assemble_concept(c, slug, section, title, catalog))

    backlinks = 0
    new_slugs = {cs for cs, _ in new_concepts}
    for s in related:
        if s in new_slugs:
            continue
        e = catalog[s]
        target = f"{slug}.md" if e["dir"] == section else f"../{section}/{slug}.md"
        if add_backlink(os.path.join(ROOT, e["dir"], f"{s}.md"), f"- [{title}]({target}) — {fm['description']}", target):
            backlinks += 1

    extra = []
    if new_concepts:
        extra.append("신규 개념: " + ", ".join(f"`concepts/{cs}.md`" for cs, _ in new_concepts))
    if backlinks:
        extra.append(f"백링크 {backlinks}곳")
    log_line(f"- {'⭐ ' if fm['must_read'] else ''}`{rel}` — {title} ({fm['venue']})"
             + (" · " + " · ".join(extra) if extra else ""))
    print(json.dumps({"added": rel, "must_read": fm["must_read"], "venue_tier": fm["venue_tier"],
                      "new_concepts": [f"concepts/{cs}.md" for cs, _ in new_concepts],
                      "backlinks": backlinks}, ensure_ascii=False))


def cmd_skip(a):
    pdf_path, _ = _read_pdf(a.pdf)
    os.remove(pdf_path)
    log_line(f"- 건너뜀: `{os.path.basename(pdf_path)}` — {a.reason}")
    print(f"skipped {a.pdf}")


def cmd_fail(a):
    inbox, failed, _ = paths()
    path = a.pdf if os.path.isabs(a.pdf) else os.path.join(ROOT, a.pdf)
    os.makedirs(failed, exist_ok=True)
    dest = os.path.join(failed, os.path.basename(path))
    shutil.move(path, dest)
    with open(dest + ".error.txt", "w", encoding="utf-8") as f:
        f.write(f"{datetime.datetime.now().isoformat(timespec='seconds')}\n{a.reason}\n")
    log_line(f"- ❌ 실패: `{os.path.basename(path)}` — {a.reason} → `inbox/failed/`")
    print(f"moved to {os.path.relpath(dest, ROOT)}")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("scan").set_defaults(fn=cmd_scan)
    sub.add_parser("catalog").set_defaults(fn=cmd_catalog)
    t = sub.add_parser("tier")
    t.add_argument("venue")
    t.set_defaults(fn=lambda a: print(json.dumps(dict(zip(("tier", "name"), venue_tier(a.venue))), ensure_ascii=False)))
    ad = sub.add_parser("add")
    ad.add_argument("--pdf", required=True)
    ad.add_argument("--note", required=True)
    ad.set_defaults(fn=cmd_add)
    for name, fn in (("skip", cmd_skip), ("fail", cmd_fail)):
        s = sub.add_parser(name)
        s.add_argument("--pdf", required=True)
        s.add_argument("--reason", required=True)
        s.set_defaults(fn=fn)
    a = p.parse_args(argv)
    a.fn(a)
    return 0


if __name__ == "__main__":
    sys.exit(main())
