"""오프라인 테스트 — API 키·네트워크 없이 inbox → 노트 파이프라인 전체를 검증한다.

    python -m unittest discover -s tests
"""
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
import ingest_papers as ing  # noqa: E402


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


def fake_answer(title, venue="OSDI 2024", section="inference", short="TestServe"):
    return {
        "title": title, "short_name": short, "authors": ["A. Author", "B. Author"], "year": 2024,
        "venue": venue, "venue_evidence": "In 18th USENIX OSDI", "arxiv_id": "",
        "section": section, "description": "테스트 요약 문장.",
        "tags": ["KV Cache", "llm serving", "kv-cache"],
        "body": "## 문제\n\n[KV 캐시](../concepts/kv-cache.md) 와 [없는 노트](../concepts/nope.md).\n\n"
                "## 방법\n\n설명.\n\n## 핵심 기여\n\n- a\n\n## 결과\n\n- b\n\n## 한계와 시사점\n\n- c",
        "related": ["kv-cache", "does-not-exist"],
        "new_concepts": [{"slug": "Block Table", "title": "블록 테이블 (Block Table)",
                          "description": "논리 블록과 물리 블록의 대응표.",
                          "body": "## 정의\n\n설명.\n\n## 왜 중요한가\n\n설명."}],
    }


class IngestTest(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        shutil.copytree(os.path.join(REPO, "scripts"), os.path.join(self.root, "scripts"))
        for d in ing.ALL_DIRS:
            os.makedirs(os.path.join(self.root, d))
        os.makedirs(os.path.join(self.root, "inbox"))
        with open(os.path.join(self.root, "concepts", "kv-cache.md"), "w") as f:
            f.write(CONCEPT)
        # 루트 인덱스가 링크하는 고정 파일들의 자리
        os.makedirs(os.path.join(self.root, "automation"))
        for rel in ("README.md", "CLAUDE.md", "dashboard.md", "obsidian-setup.md",
                    "inbox/README.md", "automation/paper-ingest.md"):
            open(os.path.join(self.root, rel), "w").close()
        with open(os.path.join(self.root, "concepts", "ai-infra-overview.md"), "w") as f:
            f.write("---\ntype: Concept\ntitle: Overview\ndescription: 지도.\n---\n\n# Overview\n")
        ing.ROOT = self.root
        ing.INBOX = os.path.join(self.root, "inbox")
        ing.FAILED = os.path.join(ing.INBOX, "failed")
        ing.PDF_DIR = os.path.join(self.root, "sources", "pdf")
        ing.DRY_RUN = False
        os.environ["ANTHROPIC_API_KEY"] = "test-key"
        os.environ.pop("ARXIV_IDS", None)
        self.calls = []
        self._orig = (ing.call_claude, ing.fetch_arxiv_meta, ing.fetch_arxiv_pdf)

    def tearDown(self):
        ing.call_claude, ing.fetch_arxiv_meta, ing.fetch_arxiv_pdf = self._orig
        shutil.rmtree(self.root)

    def read(self, rel):
        with open(os.path.join(self.root, rel), encoding="utf-8") as f:
            return f.read()

    def fm(self, rel):
        return yaml.safe_load(self.read(rel).split("---")[1])

    def test_pdf_end_to_end(self):
        with open(os.path.join(self.root, "inbox", "my paper.pdf"), "wb") as f:
            f.write(make_pdf("TestServe: Efficient Serving"))

        def fake(client, content):
            self.calls.append(content)
            return fake_answer("TestServe: Efficient Serving")
        ing.call_claude = fake
        self.assertEqual(ing.main(), 0)

        # Claude 에는 PDF 가 document 블록으로 갔다
        self.assertEqual(self.calls[0][0]["type"], "document")
        self.assertEqual(self.calls[0][0]["source"]["media_type"], "application/pdf")

        rel = "inference/testserve.md"
        fm = self.fm(rel)
        self.assertEqual(fm["type"], "Research Paper")
        self.assertTrue(fm["must_read"])                       # OSDI → ⭐
        self.assertEqual(fm["venue_tier"], "top-tier")
        self.assertEqual(fm["tags"][0], "ai-infra")
        self.assertEqual(fm["source_pdf"], "sources/pdf/testserve.pdf")
        body = self.read(rel)
        self.assertIn("# ⭐ TestServe", body)
        self.assertIn("[KV 캐시](../concepts/kv-cache.md)", body)
        self.assertNotIn("nope.md", body)                      # 없는 노트 링크는 평문으로
        self.assertNotIn("does-not-exist", body)               # 카탈로그 밖 related 제거
        self.assertIn("[블록 테이블 (Block Table)](../concepts/block-table.md)", body)

        # PDF 이동, inbox 비움
        self.assertTrue(os.path.exists(os.path.join(self.root, "sources/pdf/testserve.pdf")))
        self.assertFalse(os.path.exists(os.path.join(self.root, "inbox", "my paper.pdf")))
        # 신규 개념 + 백링크
        self.assertIn("../inference/testserve.md", self.read("concepts/block-table.md"))
        self.assertIn("## 관련 논문\n\n- [TestServe: Efficient Serving](../inference/testserve.md)",
                      self.read("concepts/kv-cache.md"))
        # 인덱스·로그
        self.assertIn("testserve.md", self.read("inference/index.md"))
        self.assertIn("⭐ [TestServe", self.read("index.md"))
        self.assertIn("inference/testserve.md", self.read("log.md"))
        r = subprocess.run([sys.executable, os.path.join(self.root, "scripts", "build_wiki.py")],
                           capture_output=True, text=True, env={**os.environ, "WIKI_ROOT": self.root})
        self.assertEqual(r.returncode, 0, r.stdout)

        # 같은 PDF 를 다시 올리면 건너뛴다 (Claude 호출 없음)
        with open(os.path.join(self.root, "inbox", "again.pdf"), "wb") as f:
            f.write(make_pdf("TestServe: Efficient Serving"))
        self.assertEqual(ing.main(), 0)
        self.assertEqual(len(self.calls), 1)
        self.assertFalse(os.path.exists(os.path.join(self.root, "inbox", "again.pdf")))
        self.assertIn("건너뜀(이미 있음)", self.read("log.md"))

    def test_arxiv_link_uses_metadata(self):
        with open(os.path.join(self.root, "inbox", "links.md"), "w") as f:
            f.write("# 읽을 논문\n\n- https://arxiv.org/abs/2309.06180v2\n- 메모 줄\n")
        meta = {"id": "2309.06180", "title": "Real Title From arXiv", "authors": ["Real Author"],
                "year": 2023, "journal_ref": "", "comment": "SOSP 2023", "abs_url": "https://arxiv.org/abs/2309.06180"}
        ing.fetch_arxiv_meta = lambda aid: meta
        ing.fetch_arxiv_pdf = lambda aid: make_pdf("anything")
        ing.call_claude = lambda c, content: fake_answer("Hallucinated Title", venue="SOSP 2023",
                                                          short="vLLM")
        self.assertEqual(ing.main(), 0)
        fm = self.fm("inference/vllm.md")
        self.assertEqual(fm["title"], "Real Title From arXiv")  # 서지정보는 arXiv 가 이긴다
        self.assertEqual(fm["authors"], ["Real Author"])
        self.assertEqual(fm["arxiv"], "2309.06180")             # 문자열 유지(float 아님)
        self.assertEqual(fm["resource"], "https://arxiv.org/abs/2309.06180")
        links = self.read("inbox/links.md")
        self.assertNotIn("2309.06180", links)                   # 처리한 줄만 지움
        self.assertIn("메모 줄", links)

    def test_failure_moves_to_failed(self):
        with open(os.path.join(self.root, "inbox", "bad.pdf"), "wb") as f:
            f.write(make_pdf("x"))

        def boom(client, content):
            raise RuntimeError("API down")
        ing.call_claude = boom
        self.assertEqual(ing.main(), 1)
        self.assertTrue(os.path.exists(os.path.join(self.root, "inbox/failed/bad.pdf")))
        self.assertIn("API down", self.read("inbox/failed/bad.pdf.error.txt"))
        self.assertIn("❌ 실패", self.read("log.md"))

    def test_venue_tier(self):
        cases = {
            "OSDI 2024": "top", "SOSP 2023": "top", "MLSys 2024": "top", "SC '23": "top", "SC 2024": "top",
            "USENIX ATC 2023": "top", "NeurIPS 2023": "top", "ISCA 2024": "top", "EuroSys 2025": "top",
            "NeurIPS 2023 Workshop on ML Systems": "", "arXiv preprint": "", "(미확인)": "",
            "IPDPS 2024": "semi", "SoCC 2023": "semi", "IEEE Micro": "semi", "Some Journal": "",
        }
        for venue, want in cases.items():
            self.assertEqual(ing.venue_tier(venue)[0], want, venue)

    def test_schema_is_strict(self):
        s = ing.note_schema()
        self.assertFalse(s["additionalProperties"])
        self.assertEqual(set(s["required"]), set(s["properties"]))
        json.dumps(s)


if __name__ == "__main__":
    unittest.main()
