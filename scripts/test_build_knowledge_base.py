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


class KnowledgeBaseBuildTest(unittest.TestCase):
    def test_builds_legacy_resources_without_accumulating_entries(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "docs").mkdir()
            (root / "blog").mkdir()
            (root / "docs" / "intro.md").write_text(
                "---\ntitle: Intro\n---\n# Intro\nHello.\n## Next\nMore.\n"
            )
            sample = root / "samples" / "example"
            sample.mkdir(parents=True)
            (sample / "compose.yaml").write_text("services:\n  db:\n    image: redis\n")
            (sample / "Dockerfile").write_text("FROM python:3\n")
            output = root / "output"
            kb.build(root, sample.parent, output)
            first = (output / "knowledge_base.json").read_text()
            kb.build(root, sample.parent, output)
            self.assertEqual(first, (output / "knowledge_base.json").read_text())
            docs = json.loads(first)
            self.assertEqual([entry["id"] for entry in docs], [1, 2])
            self.assertEqual(docs[0], {"id": 1, "about": "Intro", "text": "Hello.", "path": "/docs/intro"})
            examples = json.loads((output / "samples_examples.json").read_text())
            self.assertEqual(examples[0]["projectName"], "example")
            self.assertEqual(examples[0]["technologies"], ["Python", "Redis"])
            self.assertEqual(set(examples[0]), {"projectName", "compose", "dockerfile", "technologies", "description"})


if __name__ == "__main__":
    unittest.main()
