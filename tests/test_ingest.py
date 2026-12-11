"""오프라인 테스트 — inbox PDF → 노트 반영 도우미(scripts/wiki_ingest.py) 전 과정을 검증한다.

    python -m unittest discover -s tests
"""
import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

import yaml

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "scripts"))
import wiki_ingest as wi  # noqa: E402


def make_pdf(text):
    """pypdf 가 텍스트를 읽을 수 있는 최소 1쪽 PDF."""
    stream = f"BT /F1 12 Tf 72 720 Td ({text}) Tj ET".encode()
    objs = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R "
        b"/Resources << /Font << /F1 5 0 R >> >> >>",
        b"<< /Length " + str(len(stream)).encode() + b" >>\nstream\n" + stream + b"\nendstream",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    out, offsets = bytearray(b"%PDF-1.4\n"), []
    for i, o in enumerate(objs, 1):
        offsets.append(len(out))
        out += f"{i} 0 obj\n".encode() + o + b"\nendobj\n"
    xref = len(out)
    out += f"xref\n0 {len(objs) + 1}\n0000000000 65535 f \n".encode()
    out += b"".join(f"{off:010d} 00000 n \n".encode() for off in offsets)
    out += f"trailer\n<< /Size {len(objs) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
    return bytes(out)


CONCEPT = """---
type: Concept
title: KV 캐시 (KV Cache)
description: 디코딩 때 재사용하는 어텐션 키·값 텐서.
---

# KV 캐시 (KV Cache)

본문.
"""

BODY = ("## 문제\n\n[KV 캐시](../concepts/kv-cache.md) 와 [없는 노트](../concepts/nope.md).\n\n"
        "## 방법\n\n설명.\n\n## 핵심 기여\n\n- a\n\n## 결과\n\n- b\n\n## 한계와 시사점\n\n- c")


def note(title="TestServe: Efficient Serving", venue="OSDI 2024", short="TestServe", arxiv_id=""):
    return {
        "title": title, "short_name": short, "authors": ["A. Author", "B. Author"], "year": 2024,
        "venue": venue, "venue_evidence": "In 18th USENIX OSDI", "arxiv_id": arxiv_id,
        "section": "inference", "description": "테스트 요약 문장.",
        "tags": ["KV Cache", "llm serving", "kv-cache"], "body": BODY,
        "related": ["kv-cache", "does-not-exist"],
        "new_concepts": [{"slug": "Block Table", "title": "블록 테이블 (Block Table)",
                          "description": "논리 블록과 물리 블록의 대응표.",
                          "body": "## 정의\n\n설명.\n\n## 왜 중요한가\n\n설명."}],
    }


class IngestTest(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        shutil.copytree(os.path.join(REPO, "scripts"), os.path.join(self.root, "scripts"),
                        ignore=shutil.ignore_patterns("__pycache__"))
        for d in wi.ALL_DIRS + ["inbox", "automation"]:
            os.makedirs(os.path.join(self.root, d))
        with open(os.path.join(self.root, "concepts", "kv-cache.md"), "w") as f:
            f.write(CONCEPT)
        for rel in ("README.md", "CLAUDE.md", "dashboard.md", "obsidian-setup.md",
                    "inbox/README.md", "automation/paper-ingest.md"):
            open(os.path.join(self.root, rel), "w").close()
        with open(os.path.join(self.root, "concepts", "ai-infra-overview.md"), "w") as f:
            f.write("---\ntype: Concept\ntitle: Overview\ndescription: 지도.\n---\n\n# Overview\n")
        wi.ROOT = self.root

    def tearDown(self):
        shutil.rmtree(self.root)

    def run_cli(self, *args):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            wi.main(list(args))
        return buf.getvalue()

    def put_pdf(self, name, text="TestServe: Efficient Serving"):
        with open(os.path.join(self.root, "inbox", name), "wb") as f:
            f.write(make_pdf(text))
        return f"inbox/{name}"

    def put_note(self, d):
        p = os.path.join(self.root, "note.json")
        with open(p, "w") as f:
            json.dump(d, f, ensure_ascii=False)
        return p

    def read(self, rel):
        with open(os.path.join(self.root, rel), encoding="utf-8") as f:
            return f.read()

    def fm(self, rel):
        return yaml.safe_load(self.read(rel).split("---")[1])

    def build(self):
        return subprocess.run([sys.executable, os.path.join(self.root, "scripts", "build_wiki.py")],
                              capture_output=True, text=True, env={**os.environ, "WIKI_ROOT": self.root})

    def test_scan_add_and_duplicate(self):
        pdf = self.put_pdf("my paper 2309.06180.pdf")
        open(os.path.join(self.root, "inbox", "memo.txt"), "w").close()
        scan = json.loads(self.run_cli("scan"))
        item = next(x for x in scan if x["pdf"] == pdf)
        self.assertTrue(item["ok"])
        self.assertEqual(item["arxiv_id"], "2309.06180")       # 파일명에서 arXiv ID
        self.assertIsNone(item["duplicate_of"])
        self.assertFalse(next(x for x in scan if x["pdf"] == "inbox/memo.txt")["ok"])

        out = json.loads(self.run_cli("add", "--pdf", pdf, "--note", self.put_note(note(arxiv_id="2309.06180"))))
        rel = out["added"]
        self.assertEqual(rel, "inference/testserve.md")
        self.assertTrue(out["must_read"])

        fm = self.fm(rel)
        self.assertEqual(fm["type"], "Research Paper")
        self.assertTrue(fm["must_read"])
        self.assertEqual(fm["venue_tier"], "top-tier")
        self.assertEqual(fm["arxiv"], "2309.06180")              # 문자열 유지(float 아님)
        self.assertEqual(fm["tags"][0], "ai-infra")
        self.assertEqual(fm["source_pdf"], "sources/pdf/testserve.pdf")
        body = self.read(rel)
        self.assertIn("# ⭐ TestServe", body)
        self.assertIn("[KV 캐시](../concepts/kv-cache.md)", body)
        self.assertNotIn("nope.md", body)                        # 없는 노트 링크 → 평문
        self.assertNotIn("does-not-exist", body)
        self.assertIn("[블록 테이블 (Block Table)](../concepts/block-table.md)", body)
        self.assertIn("[PDF](../sources/pdf/testserve.pdf)", body)

        self.assertTrue(os.path.exists(os.path.join(self.root, "sources/pdf/testserve.pdf")))
        self.assertFalse(os.path.exists(os.path.join(self.root, pdf)))
        self.assertIn("../inference/testserve.md", self.read("concepts/block-table.md"))
        self.assertIn("## 관련 논문\n\n- [TestServe: Efficient Serving](../inference/testserve.md)",
                      self.read("concepts/kv-cache.md"))

        r = self.build()
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("testserve.md", self.read("inference/index.md"))
        self.assertIn("⭐ [TestServe", self.read("index.md"))
        self.assertIn("`inference/testserve.md`", self.read("log.md"))

        # 같은 PDF 를 다시 올리면 scan 이 중복을 알려 주고, add 는 거부한다
        again = self.put_pdf("again.pdf")
        scan = json.loads(self.run_cli("scan"))
        self.assertEqual(next(x for x in scan if x["pdf"] == again)["duplicate_of"], rel)
        with self.assertRaises(SystemExit):
            self.run_cli("add", "--pdf", again, "--note", self.put_note(note()))
        self.run_cli("skip", "--pdf", again, "--reason", f"이미 있음: {rel}")
        self.assertFalse(os.path.exists(os.path.join(self.root, again)))
        log = self.read("log.md")
        self.assertIn("건너뜀", log)
        self.assertEqual(log.count("— 논문 반영 (inbox)"), 1)   # 같은 날은 한 항목에 모음

    def test_note_validation(self):
        pdf = self.put_pdf("p.pdf")
        bad = note()
        bad["body"] = "## 문제\n\n요약만"
        with self.assertRaises(SystemExit):
            self.run_cli("add", "--pdf", pdf, "--note", self.put_note(bad))
        bad = note()
        bad["section"] = "misc"
        with self.assertRaises(SystemExit):
            self.run_cli("add", "--pdf", pdf, "--note", self.put_note(bad))
        self.assertTrue(os.path.exists(os.path.join(self.root, pdf)))  # 실패 시 PDF 그대로

    def test_preprint_has_no_star(self):
        pdf = self.put_pdf("q.pdf", "other")
        out = json.loads(self.run_cli("add", "--pdf", pdf, "--note",
                                      self.put_note(note(title="Other Paper", venue="arXiv preprint", short="Other"))))
        self.assertFalse(out["must_read"])
        body = self.read(out["added"])
        self.assertIn("# Other Paper", body)
        self.assertNotIn("⭐", body)

    def test_fail_moves_to_failed(self):
        pdf = self.put_pdf("bad.pdf")
        self.run_cli("fail", "--pdf", pdf, "--reason", "스캔 이미지라 텍스트 없음")
        self.assertTrue(os.path.exists(os.path.join(self.root, "inbox/failed/bad.pdf")))
        self.assertIn("스캔 이미지", self.read("inbox/failed/bad.pdf.error.txt"))
        self.assertIn("❌ 실패", self.read("log.md"))

    def test_venue_tier(self):
        cases = {
            "OSDI 2024": "top", "SOSP 2023": "top", "MLSys 2024": "top", "SC '23": "top", "SC 2024": "top",
            "USENIX ATC 2023": "top", "NeurIPS 2023": "top", "ISCA 2024": "top", "EuroSys 2025": "top",
            "NeurIPS 2023 Workshop on ML Systems": "", "arXiv preprint": "", "(미확인)": "",
            "IPDPS 2024": "semi", "SoCC 2023": "semi", "IEEE Micro": "semi", "Some Journal": "",
        }
        for venue, want in cases.items():
            self.assertEqual(wi.venue_tier(venue)[0], want, venue)


if __name__ == "__main__":
    unittest.main()
