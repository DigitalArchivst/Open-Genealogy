#!/usr/bin/env python3
"""Build the two Community downloads from a reviewed checkout, using Python 3.10+."""
from __future__ import annotations

import argparse
import hashlib
import io
from pathlib import Path
import zipfile

VERSION = "10.5.0-rc.3"
AGENT = f"GRAcie-{VERSION}-Agent.zip"
CHAT = f"GRAcie-{VERSION}-Chat-Knowledge.zip"
GUIDES = ("companion-reference.md", "field-guide.md", "local-files.md", "research-assistant-full.md")
SKILL = Path("skills/gracie-community")
SETUP = Path("research/gracie-community")
FILES = (
    "README.md", "SKILL.md", "LICENSE", "agents/openai.yaml",
    "assets/workshop.html", "assets/practice.json", "scripts/family_file.py",
    *(f"references/{name}" for name in GUIDES),
)


def read_member(root: Path, path: Path) -> bytes:
    file = root / path
    if not file.is_file() or file.resolve() != root.resolve() / path:
        raise ValueError(f"Expected a regular file at {path}")
    data = file.read_bytes()
    text = data.decode("utf-8")
    if (path.name != "LICENSE" and "\r" in text) or "Private preview" in text or "Private review" in text:
        raise ValueError(f"Check line endings or preview label in {path}")
    if path.name not in {"LICENSE", "practice.json"} and VERSION not in text:
        raise ValueError(f"Missing {VERSION} in {path}")
    return data


def archive(files: dict[str, bytes], date=(2026, 12, 28, 0, 0, 0)) -> bytes:
    """Store verbatim, independent of the machine's clock, permissions, and zlib."""
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        for name, data in sorted(files.items()):
            info = zipfile.ZipInfo(name, date)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            z.writestr(info, data, compress_type=zipfile.ZIP_STORED)
    return buf.getvalue()


def build(root: Path) -> dict[str, bytes]:
    skill = {name: read_member(root, SKILL / name) for name in FILES}
    chat = {name: read_member(root, SETUP / name) for name in ("START-HERE.txt", "GRAcie-Chat.txt")}
    text = chat["GRAcie-Chat.txt"].decode().replace("\n", "\r\n")
    if len(text.encode("utf-16-le")) > 16000:
        raise ValueError("Chat instructions exceed 8,000 UTF-16 units with CRLF")
    chat["LICENSE"] = skill["LICENSE"]
    chat.update({name: skill[f"references/{name}"] for name in GUIDES})
    return {
        AGENT: archive({f"gracie-community/{name}": data for name, data in skill.items()}),
        CHAT: archive(chat),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="Directory for the two new ZIPs")
    args = parser.parse_args()
    bundles = build(Path(__file__).resolve().parents[1])
    args.output.mkdir(exist_ok=True, parents=True)
    if any((args.output / name).exists() for name in bundles):
        parser.error("Choose a fresh directory to avoid replacing an existing ZIP")
    for name, data in bundles.items():
        with (args.output / name).open("xb") as f:
            f.write(data)
        print(f"{name} · {len(data)} bytes · SHA-256 {hashlib.sha256(data).hexdigest()}")


if __name__ == "__main__":
    main()
