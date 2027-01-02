#!/usr/bin/env python3
"""Build the GRAcie v10.6.0 downloads from a reviewed checkout, using Python 3.10+."""
from __future__ import annotations

import argparse
import hashlib
from pathlib import Path
import re

from package_gracie_community import archive as store

VERSION = "10.6.0"
AGENT = f"GRAcie-{VERSION}-Agent.zip"
CHAT = f"GRAcie-{VERSION}-Chat-Knowledge.zip"
SUITE = f"GRAcie-{VERSION}-Portable-Suite.zip"
WORKSHOP = f"GRAcie-{VERSION}-Workshop.html"
SUMS = "SHA256SUMS.txt"
SKILL = Path("skills/gracie")
SETUP = Path("research/gracie")
PORTABLE = SETUP / "portable"
CORE = "GRAcie-v10.6-canonical-core.md"
GUIDES = ("companion-reference.md", "field-guide.md", "gedcom-exchange.md",
          "local-files.md", "research-assistant-full.md")
SHARED = (*(f"references/{name}" for name in GUIDES),
          "assets/workshop.html", "assets/practice.json",
          "examples/register.txt", "examples/family.json", "examples/other-view.json")
FILES = ("SKILL.md", "README.md", "LICENSE", "agents/openai.yaml", *SHARED,
         "scripts/exchange.py", "scripts/family_file.py")
NO_VERSION = {"LICENSE", "practice.json", "register.txt", "family.json",
              "other-view.json", "part-b.md", "routes.md"}


def read_member(root: Path, path: Path) -> bytes:
    """Read one reviewed text file and stop on a wrong version or line ending."""
    file = root / path
    if not file.is_file() or file.resolve() != root.resolve() / path:
        raise ValueError(f"Expected a regular file at {path}")
    data = file.read_bytes()
    text = data.decode("utf-8")
    if path.name != "LICENSE" and (b"\r" in data or text.startswith("\ufeff")):
        raise ValueError(f"Check line endings in {path}")
    if path.name.removesuffix(".txt") not in NO_VERSION and path.name not in NO_VERSION and VERSION not in text:
        raise ValueError(f"Missing {VERSION} in {path}")
    if re.search(rf"{re.escape(VERSION)}-(?:rc|beta)", text):
        raise ValueError(f"Candidate label in {path}")
    return data


def archive(files: dict[str, bytes]) -> bytes:
    """Store files unchanged, with the same date on every machine."""
    return store(files, (2027, 1, 1, 0, 0, 0))


def core_text(skill: bytes, part_b: bytes) -> bytes:
    """Return the skill text with its header block removed and links as plain paths."""
    body = skill.decode().split("---\n", 2)[2].strip()
    body = re.sub(r"\*\*\[([^\]]+)\]\(\1\)\*\*", r"**`\1`**", body)
    body = re.sub(r"\[([^\]]+)\]\((?!https?:)([^)]+)\)", r"\1 (`\2`)", body)
    return (f"<!-- GRAcie {VERSION}. Generated from SKILL.md. Do not edit. -->\n\n"
            f"{body}\n\n{part_b.decode()}").encode()


def build(root: Path) -> dict[str, bytes]:
    """Return every release file by name."""
    skill = {name: read_member(root, SKILL / name) for name in FILES}
    shared = {name: skill[name] for name in SHARED}
    terms = skill["LICENSE"]
    chat = read_member(root, SETUP / "GRAcie-Chat.txt")
    windows = chat.decode().replace("\n", "\r\n")
    if max(len(windows.encode()), len(windows.encode("utf-16-le")) // 2) >= 8000:
        raise ValueError("Chat instructions reach 8,000 with Windows line endings")

    def part(name: str) -> bytes:
        """Markdown templates are kept as .md.txt, since their links work only in the ZIP."""
        return read_member(root, PORTABLE / (name + ".txt" if name.endswith(".md") else name))

    core = core_text(skill["SKILL.md"], part("part-b.md"))
    full = "01-full-package/"
    suite = {
        "README.md": part("README.md"),
        "CHANGELOG.md": part("CHANGELOG.md"),
        "LICENSE": terms,
        "ADOPT.md": part("ADOPT.md").replace(b"@@ROUTES@@", part("routes.md").strip()),
        f"{full}canonical-core/{CORE}": core,
        f"{full}plugin/.claude-plugin/plugin.json": part("plugin/plugin.json"),
        f"{full}plugin/README.md": part("plugin/README.md"),
        f"{full}plugin/LICENSE": terms,
        f"{full}mcp/LICENSE": terms,
        f"{full}mcp/content/{CORE}": core,
        f"{full}instruction-set/AGENTS.md":
            part("agents-header.md") + core.split(b"\n\n", 1)[1],
        f"{full}instruction-set/LICENSE": terms,
        f"{full}prompt-under-8k/GRAcie-Chat.txt": chat,
    }
    for name, data in skill.items():
        suite[f"{full}skill/gracie/{name}"] = data
        suite[f"{full}plugin/skills/gracie/{name}"] = data
    for name, data in shared.items():
        suite[f"{full}mcp/content/{name}"] = data
        suite[f"{full}instruction-set/{name}"] = data
    for name in ("server.py", "README.md", "requirements.txt"):
        suite[f"{full}mcp/{name}"] = part(f"mcp/{name}")
    for folder, name in (("02-generic", "genealogy"), ("03-generic-short", "short"),
                         ("03-generic-short", "ultra-short")):
        file = f"GRAcie-generic-{name}-instructions.md"
        suite[f"{folder}/{file}"] = part(f"prompts/{file}")

    files = {
        AGENT: archive({f"gracie/{name}": data for name, data in skill.items()}),
        CHAT: archive({"START-HERE.txt": read_member(root, SETUP / "START-HERE.txt"),
                       "GRAcie-Chat.txt": chat, "LICENSE": terms, **shared}),
        SUITE: archive(suite),
        WORKSHOP: skill["assets/workshop.html"],
    }
    files[SUMS] = "".join(f"{hashlib.sha256(data).hexdigest()}  {name}\n"
                          for name, data in sorted(files.items())).encode()
    return files


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="A fresh directory for the downloads")
    args = parser.parse_args()
    files = build(Path(__file__).resolve().parents[1])
    args.output.mkdir(exist_ok=True, parents=True)
    if any((args.output / name).exists() for name in files):
        parser.error("Choose a fresh directory to avoid replacing an existing file")
    for name, data in files.items():
        with (args.output / name).open("xb") as file:
            file.write(data)
        print(f"{name} · {len(data):,} bytes · SHA-256 {hashlib.sha256(data).hexdigest()}")


if __name__ == "__main__":
    main()
