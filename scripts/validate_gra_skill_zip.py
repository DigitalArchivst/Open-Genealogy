#!/usr/bin/env python3
"""Validate the extracted GRA runtime skill package.

Supports both the stable v9 six-file runtime schema and the v10 seven-file
runtime schema (which adds the allowlisted ``scripts/verify_evidence.py``
helper), including exact release-candidate tokens such as ``10.0.0-rc.1``.
"""

from __future__ import annotations

import argparse
import ast
import re
import sys
from pathlib import Path
from typing import Optional
from urllib.parse import unquote


V9_EXPECTED_FILES = {
    "SKILL.md",
    "README.md",
    "LICENSE",
    "agents/openai.yaml",
    "references/research-assistant-full.md",
    "references/companion-reference.md",
}
# Preserve the legacy constant name for v9 consumers and existing tests.
EXPECTED_FILES = set(V9_EXPECTED_FILES)
V10_EXTRA_FILES = {
    "scripts/verify_evidence.py",
}
V10_EXPECTED_FILES = V9_EXPECTED_FILES | V10_EXTRA_FILES

VERSION_TOKEN_PATTERN = r"\d+\.\d+\.\d+(?:-(?:rc|beta)\.[1-9]\d*)?"
VERSION_TOKEN_RE = re.compile(rf"^{VERSION_TOKEN_PATTERN}$")
MARKDOWN_LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
SKILL_VERSION_RE = re.compile(
    rf'^\s*version:\s*"?v?(?P<version>{VERSION_TOKEN_PATTERN})(?=\s|"|$)',
    re.M,
)
README_STABLE_RE = re.compile(
    rf"^v(?P<version>{VERSION_TOKEN_PATTERN}) is the current release\b",
    re.M,
)
README_BETA_RE = re.compile(
    rf"^v(?P<version>{VERSION_TOKEN_PATTERN}) is a beta\b",
    re.M,
)
README_RC_RE = re.compile(
    rf"^v(?P<version>{VERSION_TOKEN_PATTERN}) is a release candidate\b",
    re.M,
)
VERSION_SURFACES = {
    "SKILL.md heading": (
        "SKILL.md",
        re.compile(
            r"^# Genealogical Research Assistant "
            rf"v(?P<version>{VERSION_TOKEN_PATTERN}) Skill Edition$",
            re.M,
        ),
    ),
    "agents/openai.yaml heading": (
        "agents/openai.yaml",
        re.compile(
            rf"^# GRA v(?P<version>{VERSION_TOKEN_PATTERN}) Skill Edition$",
            re.M,
        ),
    ),
    "full reference heading": (
        "references/research-assistant-full.md",
        re.compile(
            r"^# Genealogical Research Assistant "
            rf"v(?P<version>{VERSION_TOKEN_PATTERN}) Skill Edition$",
            re.M,
        ),
    ),
    "companion reference heading": (
        "references/companion-reference.md",
        re.compile(
            rf"^# GRA v(?P<version>{VERSION_TOKEN_PATTERN}) Skill Edition .+$",
            re.M,
        ),
    ),
}


def is_valid_version_token(version: str) -> bool:
    """Return True when *version* has exact form X.Y.Z, X.Y.Z-beta.N or X.Y.Z-rc.N."""
    return bool(VERSION_TOKEN_RE.fullmatch(version))


def is_prerelease_version(version: str) -> bool:
    """Return True when *version* is a beta or release-candidate token."""
    return "-rc." in version or "-beta." in version


def major_version(version: str) -> int:
    """Return the integer major component of a validated version token."""
    if not is_valid_version_token(version):
        raise ValueError(
            f"Invalid version token {version!r}; expected X.Y.Z, X.Y.Z-beta.N or X.Y.Z-rc.N"
        )
    return int(version.split(".", 1)[0])


def expected_files_for_version(version: str) -> set[str]:
    """Return the exact allowlisted runtime file set for *version*."""
    if major_version(version) >= 10:
        return set(V10_EXPECTED_FILES)
    return set(V9_EXPECTED_FILES)


def normalize_rel(path: Path) -> str:
    return path.as_posix()


def iter_markdown_links(text: str) -> list[str]:
    links: list[str] = []
    in_fence = False
    for line in text.splitlines():
        if line.strip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        links.extend(
            match.group(1).strip() for match in MARKDOWN_LINK_RE.finditer(line)
        )
    return links


def is_external(target: str) -> bool:
    lower = target.lower()
    return (
        lower.startswith("http://")
        or lower.startswith("https://")
        or lower.startswith("mailto:")
        or lower.startswith("#")
    )


def read_skill_version(skill_root: Path) -> str:
    """Derive the X.Y.Z, X.Y.Z-beta.N or X.Y.Z-rc.N token from SKILL.md metadata.version."""
    skill_md = skill_root / "SKILL.md"
    if not skill_md.is_file():
        raise ValueError("SKILL.md is missing")
    text = skill_md.read_text(encoding="utf-8")
    match = SKILL_VERSION_RE.search(text)
    if not match:
        raise ValueError("SKILL.md metadata.version is missing or invalid")
    return match.group("version")


def validate_readme_release_declaration(
    readme_text: str, metadata_version: str
) -> list[str]:
    """Require README.md to state prerelease vs stable status honestly and accurately."""
    errors: list[str] = []
    if is_prerelease_version(metadata_version):
        is_beta = "-beta." in metadata_version
        marker = README_BETA_RE if is_beta else README_RC_RE
        rc_match = marker.search(readme_text)
        stable_match = README_STABLE_RE.search(readme_text)
        if stable_match and stable_match.group("version") == metadata_version:
            errors.append(
                f"README.md release declaration must mark {metadata_version} "
                f"as a {'beta' if is_beta else 'release candidate'}, not the current release"
            )
        if not rc_match:
            errors.append("Version declaration missing: README.md release declaration")
        elif rc_match.group("version") != metadata_version:
            errors.append(
                "Version mismatch in README.md release declaration: "
                f"{rc_match.group('version')} != {metadata_version}"
            )
    else:
        stable_match = README_STABLE_RE.search(readme_text)
        if not stable_match:
            errors.append("Version declaration missing: README.md release declaration")
        elif stable_match.group("version") != metadata_version:
            errors.append(
                "Version mismatch in README.md release declaration: "
                f"{stable_match.group('version')} != {metadata_version}"
            )
    return errors


def validate_versions(
    skill_root: Path, expected_version: Optional[str] = None
) -> list[str]:
    """Check every runtime version surface against SKILL.md metadata."""
    errors: list[str] = []
    if expected_version is not None and not is_valid_version_token(expected_version):
        errors.append(
            f"Invalid requested version {expected_version!r}; "
            "expected X.Y.Z, X.Y.Z-beta.N or X.Y.Z-rc.N"
        )

    try:
        metadata_version = read_skill_version(skill_root)
    except ValueError as error:
        errors.append(str(error))
        return errors

    if (
        expected_version is not None
        and is_valid_version_token(expected_version)
        and expected_version != metadata_version
    ):
        errors.append(
            f"Requested version {expected_version} does not match "
            f"SKILL.md metadata version {metadata_version}"
        )

    for label, (relative, pattern) in VERSION_SURFACES.items():
        path = skill_root / relative
        if not path.is_file():
            continue
        match = pattern.search(path.read_text(encoding="utf-8"))
        if not match:
            errors.append(f"Version declaration missing: {label}")
        elif match.group("version") != metadata_version:
            errors.append(
                f"Version mismatch in {label}: {match.group('version')} "
                f"!= {metadata_version}"
            )

    readme_path = skill_root / "README.md"
    if readme_path.is_file():
        errors.extend(
            validate_readme_release_declaration(
                readme_path.read_text(encoding="utf-8"), metadata_version
            )
        )

    return errors


def validate_edition_markers(skill_text: str) -> list[str]:
    """Validate balanced chat-generation markers (v9 or v10 namespace)."""
    errors: list[str] = []
    has_v9 = "<!-- v9:body:start -->" in skill_text or "<!-- v9:body:end -->" in skill_text
    has_v10 = "<!-- v10:body:start -->" in skill_text or "<!-- v10:body:end -->" in skill_text

    if has_v9 and has_v10:
        errors.append("Mixed v9 and v10 edition body markers in SKILL.md")
        return errors

    prefix = "v10" if has_v10 else "v9"
    for marker in (f"<!-- {prefix}:body:start -->", f"<!-- {prefix}:body:end -->"):
        if marker not in skill_text:
            errors.append(f"Missing {prefix} edition marker: {marker}")

    starts = len(
        re.findall(
            rf"<!-- {prefix}:(?:agent-only|chat-swap:[a-z0-9-]+):start -->",
            skill_text,
        )
    )
    ends = len(
        re.findall(
            rf"<!-- {prefix}:(?:agent-only|chat-swap:[a-z0-9-]+):end -->",
            skill_text,
        )
    )
    if starts != ends:
        errors.append(
            f"Unbalanced {prefix} edition markers: {starts} start vs {ends} end"
        )
    return errors


def validate_python_runtime_helper(script_path: Path) -> list[str]:
    """Verify the v10 allowlisted Python verifier is valid UTF-8 and syntax-clean."""
    try:
        source = script_path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return [f"Runtime script is not valid UTF-8: {script_path.name}"]

    if not source.strip():
        return [f"Runtime script is empty: {script_path.name}"]

    try:
        ast.parse(source, filename=script_path.name)
    except SyntaxError as error:
        return [f"Runtime script has invalid Python syntax: {script_path.name}: {error}"]
    return []


def validate(
    skill_root: Path, expected_version: Optional[str] = None
) -> list[str]:
    errors: list[str] = []
    if not skill_root.is_dir():
        return [f"Skill root not found: {skill_root}"]

    schema_version: Optional[str] = None
    try:
        schema_version = read_skill_version(skill_root)
    except ValueError:
        if expected_version is not None and is_valid_version_token(expected_version):
            schema_version = expected_version

    expected_files = (
        expected_files_for_version(schema_version)
        if schema_version is not None
        else set(V9_EXPECTED_FILES)
    )

    files = {
        normalize_rel(path.relative_to(skill_root))
        for path in skill_root.rglob("*")
        if path.is_file()
    }

    missing = sorted(expected_files - files)
    for rel in missing:
        errors.append(f"Missing required file: {rel}")

    unexpected = sorted(files - expected_files)
    for rel in unexpected:
        errors.append(f"Unexpected runtime file: {rel}")

    for markdown_path in sorted(skill_root.rglob("*.md")):
        text = markdown_path.read_text(encoding="utf-8")
        for raw_target in iter_markdown_links(text):
            target = raw_target.split("#", 1)[0].strip()
            if not target or is_external(target):
                continue

            target = unquote(target)
            candidate = (markdown_path.parent / target).resolve()
            try:
                candidate.relative_to(skill_root.resolve())
            except ValueError:
                errors.append(
                    f"Link escapes skill root in {markdown_path.name}: "
                    f"{raw_target}"
                )
                continue
            if not candidate.exists():
                errors.append(
                    f"Broken link in {markdown_path.name}: {raw_target}"
                )

    skill_md = skill_root / "SKILL.md"
    if skill_md.is_file():
        errors.extend(validate_edition_markers(skill_md.read_text(encoding="utf-8")))

    if schema_version is not None and major_version(schema_version) >= 10:
        verifier_path = skill_root / "scripts" / "verify_evidence.py"
        if verifier_path.is_file():
            errors.extend(validate_python_runtime_helper(verifier_path))

    errors.extend(validate_versions(skill_root, expected_version))

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate an extracted GRA runtime skill package."
    )
    parser.add_argument(
        "skill_root",
        type=Path,
        help="Path to the extracted gra/ skill directory.",
    )
    parser.add_argument(
        "--version",
        help=(
            "Expected X.Y.Z, X.Y.Z-beta.N or X.Y.Z-rc.N version; must match SKILL.md metadata."
        ),
    )
    args = parser.parse_args()

    errors = validate(args.skill_root, expected_version=args.version)
    if errors:
        print("GRA runtime package validation failed:")
        for error in errors:
            print(f"- {error}")
        return 1

    print("GRA runtime package is valid.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
