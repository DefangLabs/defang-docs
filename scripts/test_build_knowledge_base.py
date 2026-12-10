import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location(
    "build_knowledge_base", Path(__file__).with_name("build-knowledge-base.py")
)
kb = importlib.util.module_from_spec(spec)
spec.loader.exec_module(kb)


def write(root, rel, text):
    path = Path(root) / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return str(path)


class KnowledgeBaseTest(unittest.TestCase):
    def build(self, files):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        for rel, text in files.items():
            write(temp.name, rel, text)
        return kb.build_knowledge_base(Path(temp.name))

    def test_deterministic_and_ids_per_file(self):
        files = {"docs/intro.md": "---\ntitle: Intro\n---\n# Intro\nHello.\n## Next\nMore.\n", "blog/2024-01-02-post.md": "# Post\nBody\n"}
        a, b = self.build(files), self.build(files)
        self.assertEqual(a, b)
        self.assertEqual(a[0], {"id": 1, "about": "Intro, Next", "text": "Hello. More.", "path": "/docs/intro"})
        self.assertEqual(a[-1]["path"], "/blog/2024/01/02/post")

    def test_docusaurus_routes(self):
        with tempfile.TemporaryDirectory() as t:
            for rel, want in (
                ("docs/providers/index.mdx", "/docs/providers"),
                ("docs/intro/intro.mdx", "/docs/intro"),
                ("docs/providers/aws.md", "/docs/providers/aws"),
            ):
                self.assertEqual(kb.doc_path(write(t, rel, "x"), t), want)

    def test_blog_slug(self):
        with tempfile.TemporaryDirectory() as t:
            p = write(t, "blog/2025-08-22-agentic-apps.md", "---\nslug: agentic\n---\nx")
            self.assertEqual(kb.doc_path(p, t), "/blog/agentic")

    def test_fenced_comment_is_not_a_heading_and_whitespace_kept(self):
        entries = self.build({"docs/a.md": "# A\nText\n```yaml\nservices:\n  web:\n    image: x  # or\n# or\n```\n"})
        self.assertEqual(len(entries), 1)
        self.assertIn("services:\n  web:\n    image: x  # or\n# or", entries[0]["text"])

    def test_preamble_kept_under_title(self):
        entries = self.build({"docs/a.md": "---\ntitle: Overview\n---\nIntro prose.\n## Setup\nSteps.\n"})
        self.assertEqual([(e["about"], e["text"]) for e in entries], [("Overview", "Intro prose."), ("Setup", "Steps.")])


if __name__ == "__main__":
    unittest.main()
