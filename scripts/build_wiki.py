#!/usr/bin/env python3
"""Regenerate OKF indexes + validate conformance + repair relative links.

Idempotent. Run from anywhere (wiki root = parent of scripts/, or WIKI_ROOT).

  - rewrites every section `index.md` and the root `index.md` from note frontmatter
    (title, description, year, venue, must_read),
  - seeds `log.md` only if missing (never clobbers history),
  - checks every relative `.md` link, auto-repairs broken ones by file name,
    and reports OKF conformance problems / links that stay broken.

Exit code is non-zero if a conformance problem or an unrepairable link remains.
`notes/` (user's private area) and `inbox/` are never touched or validated.
"""
import os
import re
import sys
import glob
import datetime

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("WIKI_ROOT") or os.path.dirname(HERE)
TS = datetime.date.today().isoformat()
OKF_VERSION = "0.1"

# (dir, 제목, 설명) — 섹션을 늘릴 때는 여기와 wiki_ingest.py 의 PAPER_SECTIONS·ALL_DIRS 를 함께 고친다.
SECTIONS = [
    ("concepts",  "개념 (Concepts)",            "병렬화·메모리·통신·서빙 등 AI 인프라 논문을 읽는 데 필요한 공통 개념."),
    ("training",  "분산 학습 (Training)",        "대규모 모델 학습 시스템: 데이터·텐서·파이프라인·전문가 병렬, 샤딩, 정밀도, 장애 내성."),
    ("inference", "추론·서빙 (Inference)",       "LLM 서빙 엔진, 배칭·스케줄링, KV 캐시 관리, 추측 디코딩, 프리필/디코드 분리, 양자화 서빙."),
    ("kernels",   "커널·컴파일러 (Kernels)",     "어텐션 커널, 연산 융합, GPU 프로그래밍 언어, ML 컴파일러."),
    ("systems",   "클러스터·시스템 (Systems)",   "GPU 클러스터 스케줄링, 집합 통신·네트워크, 스토리지·체크포인트, 데이터센터 운영."),
    ("hardware",  "하드웨어 (Hardware)",         "GPU·TPU·전용 가속기, 메모리·인터커넥트 아키텍처."),
    ("surveys",   "서베이 (Surveys)",            "AI 인프라 분야를 정리한 서베이·튜토리얼 논문."),
    ("tools",     "도구 (Tools)",                "오픈소스 프레임워크·라이브러리·벤치마크."),
]
SECTION_DIRS = [s[0] for s in SECTIONS]
PAPER_SECTIONS = [d for d in SECTION_DIRS if d not in ("concepts", "tools")]
LINK_RE = re.compile(r'(?<!\!)\[([^\]]+)\]\(([^)]+)\)')


def parse_frontmatter(path):
    with open(path, encoding="utf-8") as f:
        text = f.read()
    m = re.match(r'^---\n(.*?)\n---\n?', text, re.DOTALL)
    if not m:
        return None, text
    try:
        return (yaml.safe_load(m.group(1)) or {}), text
    except yaml.YAMLError as e:
        return {"__error__": str(e)}, text


def collect():
    data = {d: [] for d in SECTION_DIRS}
    for d in SECTION_DIRS:
        for path in sorted(glob.glob(os.path.join(ROOT, d, "*.md"))):
            base = os.path.basename(path)
            if base in ("index.md", "log.md"):
                continue
            fm = parse_frontmatter(path)[0] or {}
            slug = base[:-3]
            data[d].append({
                "slug": slug,
                "title": str(fm.get("title") or slug.replace("-", " ").title()),
                "description": str(fm.get("description") or "").strip(),
                "fm": fm,
            })
    return data


def validate(data):
    problems = []
    for d in SECTION_DIRS:
        for e in data[d]:
            fm = e["fm"]
            if "__error__" in fm:
                problems.append(f"{d}/{e['slug']}.md: YAML error: {fm['__error__']}")
                continue
            for key in ("type", "title", "description"):
                if not (fm.get(key) and str(fm[key]).strip()):
                    problems.append(f"{d}/{e['slug']}.md: missing/empty `{key}`")
    return problems


def _star(e):
    return "⭐" if e["fm"].get("must_read") else ""


def _year(e):
    y = e["fm"].get("year")
    return int(y) if isinstance(y, int) or (isinstance(y, str) and y.isdigit()) else 0


def _cell(s):
    return str(s or "").replace("|", "\\|").replace("\n", " ")


def write_section_indexes(data):
    for d, title, desc in SECTIONS:
        entries = data[d]
        fm = {"type": "Index", "title": title, "description": desc, "timestamp": TS}
        lines = [
            "---", yaml.safe_dump(fm, sort_keys=False, allow_unicode=True).strip(), "---", "",
            f"# {title}", "", f"[← 위키 홈](../index.md)", "", desc, "",
            f"이 섹션에는 **{len(entries)}개**의 노트가 있습니다.", "",
        ]
        if d in PAPER_SECTIONS:
            entries = sorted(entries, key=lambda e: (-_year(e), e["title"].lower()))
            if entries:
                lines += ["| ⭐ | 논문 | 연도 | 게재처 | 한 줄 요약 |", "|:--:|------|:----:|--------|-----------|"]
                for e in entries:
                    lines.append(f"| {_star(e)} | [{_cell(e['title'])}]({e['slug']}.md) | {_year(e) or ''} | "
                                 f"{_cell(e['fm'].get('venue'))} | {_cell(e['description'])} |")
            else:
                lines.append("_아직 노트가 없습니다 — `inbox/` 에 논문을 올리면 자동으로 채워집니다._")
        else:
            entries = sorted(entries, key=lambda e: e["title"].lower())
            for e in entries:
                tail = f" — {e['description']}" if e["description"] else ""
                lines.append(f"- [{e['title']}]({e['slug']}.md){tail}")
        lines += ["", "> ⭐ = 탑티어 학회·저널 게재 (기준: [CLAUDE.md](../CLAUDE.md))" if d in PAPER_SECTIONS else "", ""]
        with open(os.path.join(ROOT, d, "index.md"), "w", encoding="utf-8") as f:
            f.write("\n".join(lines).rstrip() + "\n")


def write_root_index(data):
    total = sum(len(data[d]) for d in SECTION_DIRS)
    papers = [dict(e, dir=d) for d in PAPER_SECTIONS for e in data[d]]
    must = sorted([p for p in papers if p["fm"].get("must_read")], key=lambda e: (-_year(e), e["title"].lower()))
    recent = sorted(papers, key=lambda e: str(e["fm"].get("timestamp") or ""), reverse=True)[:10]
    fm = {
        "type": "Index",
        "okf_version": OKF_VERSION,
        "title": "AI Infra 지식 위키",
        "description": "AI 인프라(분산 학습·추론 서빙·커널·클러스터·하드웨어) 논문을 정리한 OKF 위키이자 Obsidian 보관소.",
        "timestamp": TS,
    }
    b = [
        "# AI Infra 지식 위키",
        "",
        "**AI 인프라** — 대규모 모델을 *학습하고 서빙하는* 시스템 — 에 관한 논문을 한국어로 정리한 "
        "[Open Knowledge Format(OKF)](https://github.com/GoogleCloudPlatform/knowledge-catalog) 지식 번들이자 "
        f"[Obsidian](https://obsidian.md) 보관소입니다. 현재 노트 **{total}개** · 논문 **{len(papers)}편** · ⭐ 필독 **{len(must)}편**.",
        "",
        "> 📥 **논문 추가:** 논문 PDF 를 [`inbox/`](inbox/README.md) 에 올리면 Claude Code 예약 작업이 직접 읽고 노트를 "
        "작성해 이 인덱스까지 갱신합니다 (API 키 불필요) → [자동화 설명](automation/paper-ingest.md)",
        "",
        "## 여기서 시작하기",
        "",
        "- [AI 인프라 지도 (Overview)](concepts/ai-infra-overview.md) — 분야 전체 구조와 각 개념의 연결",
        "- [대시보드](dashboard.md) — Dataview 로 보는 필독·연도·게재처별 목록 (Obsidian)",
        "- [Obsidian·iCloud 설정](obsidian-setup.md) — 맥·아이패드·아이폰 동기화",
        "",
        "## 섹션",
        "",
    ]
    for d, title, desc in SECTIONS:
        b.append(f"- **[{title}]({d}/index.md)** ({len(data[d])}) — {desc}")
    b += ["", "## ⭐ 필독 논문", ""]
    if must:
        for p in must:
            venue, yr = str(p['fm'].get('venue', '') or ''), str(_year(p) or '')
            if yr and yr in venue:
                yr = ""  # "ICML 2026" 처럼 게재처에 연도가 이미 있으면 다시 붙이지 않는다
            b.append(f"- ⭐ [{p['title']}]({p['dir']}/{p['slug']}.md) — {venue} {yr}".rstrip())
    else:
        b.append("_아직 없습니다._")
    b += ["", "## 최근 추가된 논문", ""]
    if recent:
        for p in recent:
            b.append(f"- {_star(p)} [{p['title']}]({p['dir']}/{p['slug']}.md) — `{p['dir']}` · {p['fm'].get('timestamp', '')}".replace("-  [", "- ["))
    else:
        b.append("_아직 없습니다 — 첫 논문을 `inbox/` 에 올려 보세요._")
    b += ["", "---", "", "변경 이력: [log.md](log.md) · 큐레이션 규칙: [CLAUDE.md](CLAUDE.md) · 구조: [README.md](README.md)", ""]
    out = "---\n" + yaml.safe_dump(fm, sort_keys=False, allow_unicode=True).strip() + "\n---\n\n" + "\n".join(b)
    with open(os.path.join(ROOT, "index.md"), "w", encoding="utf-8") as f:
        f.write(out)
    return total


def seed_log_if_missing(total):
    p = os.path.join(ROOT, "log.md")
    if os.path.exists(p):
        return
    lines = ["---", "type: Log", "title: 변경 이력", "description: AI Infra 위키의 시간순 변경 기록.", "---", "",
             "# 변경 이력 (Changelog)", "", f"## {TS} — 최초 번들 (OKF v{OKF_VERSION})", "",
             f"노트 **{total}개**로 위키를 생성했습니다.", ""]
    with open(p, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


ROOT_FILES = ("index.md", "log.md", "README.md", "CLAUDE.md", "dashboard.md", "obsidian-setup.md")
EXTRA_DIRS = ("automation", "inbox")


def all_md_files():
    out = [os.path.join(ROOT, b) for b in ROOT_FILES if os.path.exists(os.path.join(ROOT, b))]
    for d in SECTION_DIRS + list(EXTRA_DIRS):
        out += sorted(glob.glob(os.path.join(ROOT, d, "*.md")))
    return out


def build_name_map():
    m = {}
    for d in SECTION_DIRS:
        for path in glob.glob(os.path.join(ROOT, d, "*.md")):
            if os.path.basename(path) != "index.md":
                m[os.path.basename(path)] = os.path.relpath(path, ROOT)
    return m


def check_and_fix_links(name_map):
    broken, fixed = [], []
    for path in all_md_files():
        src_dir = os.path.dirname(path)
        with open(path, encoding="utf-8") as f:
            lines = f.readlines()

        def repl(match):
            label, url = match.group(1), match.group(2)
            if re.match(r'^[a-z]+://', url) or url.startswith(("mailto:", "#", "obsidian:")):
                return match.group(0)
            target = url.split("#", 1)[0]
            anchor = url[len(target):]
            if not target or os.path.exists(os.path.normpath(os.path.join(src_dir, target))):
                return match.group(0)
            base = os.path.basename(target)
            if target.endswith(".md") and base in name_map:
                newrel = os.path.relpath(os.path.join(ROOT, name_map[base]), src_dir)
                if newrel != target:
                    fixed.append(f"{os.path.relpath(path, ROOT)}: '{url}' -> '{newrel}{anchor}'")
                    return f"[{label}]({newrel}{anchor})"
            broken.append(f"{os.path.relpath(path, ROOT)}: unresolved '{url}'")
            return match.group(0)

        in_fence, out = False, []
        for line in lines:
            s = line.lstrip()
            if s.startswith("```") or s.startswith("~~~"):
                in_fence = not in_fence
                out.append(line)
                continue
            out.append(line if in_fence else re.sub(r"`[^`]*`|" + LINK_RE.pattern,
                                                    lambda m: m.group(0) if m.group(0).startswith("`") else repl(m),
                                                    line))
        new_text = "".join(out)
        if new_text != "".join(lines):
            with open(path, "w", encoding="utf-8") as f:
                f.write(new_text)
    return broken, fixed


def main():
    data = collect()
    problems = validate(data)
    total = write_root_index(data)
    write_section_indexes(data)
    seed_log_if_missing(total)
    broken, fixed = check_and_fix_links(build_name_map())

    print(f"Notes: {total} across {len(SECTIONS)} sections")
    for d, title, _ in SECTIONS:
        print(f"  {title}: {len(data[d])}")
    print(f"Conformance problems: {len(problems)}")
    for p in problems:
        print("  - " + p)
    print(f"Links auto-fixed: {len(fixed)}")
    for x in fixed:
        print("  - " + x)
    print(f"Links still broken: {len(broken)}")
    for x in broken:
        print("  - " + x)
    return 0 if not problems and not broken else 1


if __name__ == "__main__":
    sys.exit(main())
