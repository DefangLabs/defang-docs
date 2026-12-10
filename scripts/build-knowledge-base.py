#!/usr/bin/env python3
"""Builds the JSON files the Defang CLI's MCP server downloads at startup.

Outputs (written to static/, so Docusaurus publishes them at the site root):
  static/knowledge_base.json   - chunked docs + blog markdown
  static/samples_examples.json - compose/Dockerfile of every sample

Run AFTER `npm run prebuild` (it indexes the generated docs/cli pages) and
BEFORE `npm run build`. Standard library only.

Usage: build-knowledge-base.py [SAMPLES_DIR]   (default: ./samples/samples,
then ../samples/samples, matching scripts/prebuild.sh)
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "static")
# Only these trees are content. Never walk node_modules or other generated dirs.
CONTENT_DIRS = ["docs", "blog"]


def split_frontmatter(file_path):
    """(frontmatter lines, body lines) of a page; frontmatter is empty if absent."""
    with open(file_path, encoding="utf-8") as f:
        lines = f.readlines()
    if lines and lines[0].strip() == "---":
        for i in range(1, len(lines)):
            if lines[i].strip() == "---":
                return lines[1:i], lines[i + 1 :]
    return [], lines


def frontmatter_value(file_path, key):
    """Value of a simple top-level `key: value` frontmatter entry, or None."""
    for line in split_frontmatter(file_path)[0]:
        m = re.match(r"^%s:\s*(.+?)\s*$" % re.escape(key), line)
        if m:
            return m.group(1).strip("\"'")
    return None


def body_lines(file_path):
    """Lines of a page after its leading `---` frontmatter block, if any."""
    return split_frontmatter(file_path)[1]


def doc_path(file_path, root=ROOT):
    """Site path for a markdown file, following Docusaurus route conventions.

    /blog/2024/08/30/post (or /blog/<slug> when the post sets `slug:`);
    docs/providers/index.mdx -> /docs/providers; intro/intro.mdx -> /docs/intro.
    """
    rel = os.path.relpath(file_path, root).replace(os.sep, "/")
    rel = re.sub(r"\.mdx?$", "", rel)
    if rel.startswith("blog/"):
        slug = frontmatter_value(file_path, "slug")
        if slug:
            return "/blog/" + slug.strip("/")
    parts = rel.split("/")
    if len(parts) > 1 and (parts[-1].lower() in ("index", "readme") or parts[-1] == parts[-2]):
        parts.pop()
    return re.sub(r"/(\d{4})-(\d{2})-(\d{2})-", r"/\1/\2/\3/", "/" + "/".join(parts))


def is_cli_page(file_path, root=ROOT):
    rel = os.path.relpath(file_path, root).replace(os.sep, "/")
    return rel.startswith("docs/cli/")


def parse_cli_markdown(file_path, entry_id, root=ROOT):
    """CLI reference pages: one entry, 'about' is the first line (the description)."""
    lines = [l for l in body_lines(file_path) if l.strip()]
    if not lines:
        return []
    about = lines[0].strip()
    text = "".join(lines[1:]).strip()
    if not (about and text):
        return []
    return [{"id": entry_id, "about": about, "text": text, "path": doc_path(file_path, root)}]


def parse_markdown(file_path, entry_id, root=ROOT):
    """Other pages: split into sections on headings (outside code fences)."""
    title = frontmatter_value(file_path, "title") or ""
    content = "".join(body_lines(file_path))

    sections = []
    current = {"about": [], "text": []}
    has_main_header = False
    fence = None  # opening fence marker while inside a code block
    code = []
    for line in content.split("\n"):
        marker = re.match(r"^\s*(```+|~~~+)", line)
        if fence is not None:
            code.append(line)
            if marker and marker.group(1)[0] == fence[0] and len(marker.group(1)) >= len(fence):
                current["text"].append("\n".join(code))  # keep indentation and line breaks
                fence, code = None, []
            continue
        if marker:
            fence, code = marker.group(1), [line]
            continue
        m = re.match(r"^(#{1,6}|\*\*+)\s+(.*)", line)
        if not m:
            current["text"].append(line.strip())
            continue
        level = len(m.group(1).strip())
        heading = m.group(2).strip()
        if level == 1 or m.group(1).startswith("**"):  # `**` counts as a main header
            if current["about"] or current["text"]:
                sections.append(current)
            current = {"about": [heading], "text": []}
            has_main_header = True
        elif has_main_header or level != 2:
            current["about"].append(heading)
        else:
            if current["about"] or current["text"]:
                sections.append(current)
            current = {"about": [heading], "text": []}
    if code:  # unterminated fence
        current["text"].append("\n".join(code))
    if current["about"] or current["text"]:
        sections.append(current)

    entries = []
    for s in sections:
        # Introductory prose before the first heading belongs to the page title.
        about = ", ".join(s["about"]) or title
        text = " ".join(l for l in s["text"] if l.strip())
        if about and text:
            entries.append(
                {"id": entry_id, "about": about, "text": text, "path": doc_path(file_path, root)}
            )
    return entries


def build_knowledge_base(root=ROOT):
    paths = []
    for d in CONTENT_DIRS:
        for dirpath, dirnames, filenames in os.walk(os.path.join(root, d)):
            dirnames.sort()
            for name in sorted(filenames):
                if name.lower().endswith((".md", ".mdx")):
                    paths.append(os.path.join(dirpath, name))

    kb = []
    for entry_id, p in enumerate(paths, start=1):
        kb += parse_cli_markdown(p, entry_id, root) if is_cli_page(p, root) else parse_markdown(p, entry_id, root)
    return kb


TECH_BY_BASE_IMAGE = {
    "FROM python": "Python", "FROM node": "Node.js", "FROM golang": "Go",
    "FROM php": "PHP", "FROM ruby": "Ruby", "FROM rust": "Rust",
}
TECH_BY_COMPOSE = {
    "postgres": "PostgreSQL", "mysql": "MySQL", "redis": "Redis", "mongodb": "MongoDB",
}


def get_technologies(dockerfile, compose):
    tech = {t for k, t in TECH_BY_BASE_IMAGE.items() if k in dockerfile}
    low = dockerfile.lower()
    if "pip install" in dockerfile:
        tech |= {t for k, t in (("flask", "Flask"), ("django", "Django")) if k in low}
    if "npm install" in dockerfile:
        tech |= {
            t for k, t in (("react", "React"), ("express", "Express.js"), ("next", "Next.js"))
            if k in low
        }
    cl = compose.lower()
    tech |= {t for k, t in TECH_BY_COMPOSE.items() if k in cl}
    return sorted(tech)


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def process_sample(sample_dir):
    name = os.path.basename(sample_dir)
    compose = dockerfile = None
    for fn in ("compose.yaml", "compose.yml", "docker-compose.yaml", "docker-compose.yml"):
        if os.path.exists(os.path.join(sample_dir, fn)):
            compose = os.path.join(sample_dir, fn)
            break
    for dirpath, dirnames, filenames in os.walk(sample_dir):
        dirnames.sort()
        if "Dockerfile" in filenames:
            dockerfile = os.path.join(dirpath, "Dockerfile")
            break
    if not compose and not dockerfile:
        print(f"Skipping {name}: no compose file or Dockerfile")
        return None
    c = read(compose) if compose else ""
    d = read(dockerfile) if dockerfile else ""
    tech = get_technologies(d, c)
    return {
        "projectName": name,
        "compose": c,
        "dockerfile": d,
        "technologies": tech,
        "description": f"A {', '.join(tech)} application that demonstrates how to deploy a {name} project with Defang.",
    }


def build_samples(samples_dir):
    out = []
    for name in sorted(os.listdir(samples_dir)):
        p = os.path.join(samples_dir, name)
        if os.path.isdir(p):
            s = process_sample(p)
            if s:
                out.append(s)
    return out


def write_json(name, data):
    os.makedirs(OUT_DIR, exist_ok=True)
    path = os.path.join(OUT_DIR, name)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, separators=(",", ":"), ensure_ascii=False)
    print(f"Wrote {len(data)} entries to {os.path.relpath(path, ROOT)} ({os.path.getsize(path)} bytes)")


def main():
    samples_dir = sys.argv[1] if len(sys.argv) > 1 else None
    if not samples_dir:
        for c in ("samples/samples", "../samples/samples"):
            if os.path.isdir(os.path.join(ROOT, c)):
                samples_dir = os.path.join(ROOT, c)
                break
    if not samples_dir or not os.path.isdir(samples_dir):
        sys.exit("samples directory not found; pass it as the first argument")
    write_json("knowledge_base.json", build_knowledge_base())
    write_json("samples_examples.json", build_samples(samples_dir))


if __name__ == "__main__":
    main()
