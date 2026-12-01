#!/usr/bin/env python3
"""Build the MCP server's legacy JSON resources from the checked-out docs and samples."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def sections(path, root):
    text = path.read_text(encoding="utf-8")
    title = ""
    if text.startswith("---\n"):
        parts = text.split("\n---", 1)
        if len(parts) == 2:
            title_match = re.search(r"^title:\s*(.+)$", parts[0], re.MULTILINE)
            if title_match:
                title = title_match.group(1).strip().strip("\"'")
            text = parts[1].lstrip("\n")
    url = "/" + path.relative_to(root).with_suffix("").as_posix()
    url = re.sub(r"/(\d{4})-(\d{2})-(\d{2})-", r"/\1/\2/\3/", url)
    headings, body = [], []
    for line in text.splitlines():
        match = re.match(r"^(#{1,6})\s+(.+?)\s*$", line)
        if match:
            if len(match.group(1)) <= 2 and headings and body:
                yield {"about": ", ".join(headings), "text": " ".join(body), "path": url}
                headings, body = [], []
            headings.append(match.group(2))
        elif line.strip():
            body.append(line.strip())
    if body and (headings or title):
        yield {"about": ", ".join(headings) if headings else title, "text": " ".join(body), "path": url}


def sample_entries(samples):
    for sample in sorted(samples.iterdir()):
        if not sample.is_dir():
            continue
        compose = next((sample / name for name in ("compose.yaml", "compose.yml", "docker-compose.yaml", "docker-compose.yml") if (sample / name).is_file()), None)
        dockerfile = next(iter(sorted(sample.rglob("Dockerfile"))), None)
        if not compose and not dockerfile:
            continue
        compose_text = compose.read_text(encoding="utf-8") if compose else ""
        docker_text = dockerfile.read_text(encoding="utf-8") if dockerfile else ""
        technologies = []
        for needle, name in (("FROM python", "Python"), ("FROM node", "Node.js"), ("FROM golang", "Go"), ("FROM php", "PHP"), ("FROM ruby", "Ruby"), ("FROM rust", "Rust")):
            if needle in docker_text:
                technologies.append(name)
        for needle, name in (("flask", "Flask"), ("django", "Django"), ("react", "React"), ("express", "Express.js"), ("next", "Next.js")):
            if ("pip install" in docker_text or "npm install" in docker_text) and needle in docker_text.lower():
                technologies.append(name)
        for needle, name in (("postgres", "PostgreSQL"), ("mysql", "MySQL"), ("redis", "Redis"), ("mongodb", "MongoDB")):
            if needle in compose_text.lower():
                technologies.append(name)
        yield {"projectName": sample.name, "compose": compose_text, "dockerfile": docker_text, "technologies": technologies, "description": f"A {', '.join(technologies)} application that demonstrates how to deploy a {sample.name} project with Defang."}


def build(root, samples, output):
    entries = []
    for directory in (root / "docs", root / "blog"):
        for path in sorted(directory.rglob("*")):
            if path.is_file() and path.suffix.lower() in (".md", ".mdx"):
                for entry in sections(path, root):
                    entries.append({"id": len(entries) + 1, **entry})
    examples = list(sample_entries(samples))
    if not entries or not examples:
        raise ValueError("Knowledge base and sample examples must both be non-empty")
    output.mkdir(parents=True, exist_ok=True)
    for name, data in (("knowledge_base.json", entries), ("samples_examples.json", examples)):
        (output / name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"Wrote {len(data)} entries to {output / name}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Usage: build-knowledge-base.py SAMPLES_DIR OUTPUT_DIR")
    build(ROOT, Path(sys.argv[1]), Path(sys.argv[2]))
