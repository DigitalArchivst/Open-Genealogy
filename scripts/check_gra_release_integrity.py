#!/usr/bin/env python3
"""Smoke-test a published GRA release without mutating its assets.

The check deliberately resolves one exact version tag (stable ``vX.Y.Z`` or
prerelease ``vX.Y.Z-beta.N`` or ``vX.Y.Z-rc.N``). It compares the expected GRA assets
with GitHub's release metadata and with the integrity text printed in the
release notes, enforces prerelease status consistency for RC tags, downloads
and hashes every asset, validates historical Agent and Chat formats or the pinned GRAcie files, and rejects public documentation that routes readers through
the repository-wide ``/releases/latest`` alias.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import stat
import sys
import tempfile
import zipfile
from collections import Counter
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Any, Iterable
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlsplit
from urllib.request import Request, urlopen

from validate_gra_skill_zip import (
    VERSION_TOKEN_PATTERN,
    expected_files_for_version,
    is_prerelease_version,
    validate as validate_skill,
)


# GRAcie releases pin the complete reviewed bytes of every asset by exact tag
# so later default-branch development cannot silently change a published release.
GRACIE_FILES = {
    "v10.6.0": {
        "GRAcie-10.6.0-Agent.zip":
            "e29f57318bbcb652268446fb226833713170b49aac32aa3a270833794d972542",
        "GRAcie-10.6.0-Chat-Knowledge.zip":
            "383f5550f9ccd25a5ab6440f4ee0a73d434b0a2fa494f477003d615664176f30",
        "GRAcie-10.6.0-Portable-Suite.zip":
            "0cbffbd06061f0e602ed35eb98ca6c7851814f32609abdda087c511b3da1c714",
        "GRAcie-10.6.0-Workshop.html":
            "3fd86877acb15bcbfb01b48e6f5dd1b5ca2f56792f81cc5a2f9ee0c548dc7b81",
        "SHA256SUMS.txt":
            "0f6b3b008097806529a8408669eb5a301335ec178eee516395fb247347d2ec15",
    },
    "v10.5.0-rc.3": {
        "GRAcie-10.5.0-rc.3-Agent.zip":
            "b1689b08c9041d79310c168af5d885cd7c76bcc63d2773b59ee4df91162a6842",
        "GRAcie-10.5.0-rc.3-Chat-Knowledge.zip":
            "84a530de882fb69d01a13e975c6bc3a808919057fa3d3825039c41fcb1b3290f",
    },
}

DEFAULT_REPOSITORY = "DigitalArchivst/Open-Genealogy"
PUBLIC_TEXT_SUFFIXES = {".htm", ".html", ".markdown", ".md", ".txt"}
IGNORED_DIRECTORIES = {
    ".git",
    ".mypy_cache",
    ".pytest_cache",
    ".venv",
    "dist",
    "node_modules",
    "__pycache__",
}
LATEST_RELEASE_TOKEN = "/releases/latest"
TAG_RE = re.compile(rf"^v(?P<version>{VERSION_TOKEN_PATTERN})$")
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
CHAT_HEADING_RE = re.compile(
    r"^# Genealogical Research Assistant "
    rf"v(?P<version>{VERSION_TOKEN_PATTERN}) Skill Edition \(Chat\)$",
    re.M,
)


class ReleaseIntegrityError(RuntimeError):
    """A published release failed an integrity requirement."""


@dataclass(frozen=True)
class IntegrityRecord:
    """Expected asset identity recorded in the public release notes."""

    name: str
    size: int
    sha256: str


def version_from_tag(tag: str) -> str:
    """Return the X.Y.Z, X.Y.Z-beta.N or X.Y.Z-rc.N token from an exact GRA release tag."""
    match = TAG_RE.fullmatch(tag)
    if not match:
        raise ReleaseIntegrityError(
            "GRA release tag must have exact form vX.Y.Z, vX.Y.Z-beta.N or vX.Y.Z-rc.N, "
            f"got {tag!r}"
        )
    return match.group("version")


def expected_asset_names(tag: str) -> tuple[str, ...]:
    """Return the pinned GRAcie names, or derive the older Agent and Chat names."""
    version = version_from_tag(tag)
    if tag in GRACIE_FILES:
        return tuple(GRACIE_FILES[tag])
    return (
        f"gra-skill-v{version}.zip",
        f"research-assistant-v{version}-chat.md",
    )


def github_api_request(url: str) -> Request:
    """Authenticate only the initial HTTPS request to the GitHub API."""
    location = urlsplit(url)
    if location.scheme != "https" or location.netloc != "api.github.com":
        raise ReleaseIntegrityError("Expected an HTTPS GitHub API URL")
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "Open-Genealogy-GRA-release-integrity",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    request = Request(url, headers=headers)
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        request.add_unredirected_header("Authorization", f"Bearer {token}")
    return request


def fetch_json(url: str) -> dict[str, Any]:
    """Fetch one JSON object from GitHub."""
    request = github_api_request(url)
    try:
        with urlopen(request, timeout=30) as response:
            payload = json.load(response)
    except (HTTPError, URLError, TimeoutError) as error:
        raise ReleaseIntegrityError(f"GitHub request failed: {url}: {error}") from error
    if not isinstance(payload, dict):
        raise ReleaseIntegrityError(f"GitHub returned a non-object payload: {url}")
    return payload


def validate_release_metadata(release: dict[str, Any], tag: str) -> None:
    """Verify tag match, non-draft status, and prerelease flag integrity."""
    version = version_from_tag(tag)
    if release.get("tag_name") != tag:
        raise ReleaseIntegrityError(
            f"GitHub resolved tag {release.get('tag_name')!r}, expected {tag!r}"
        )
    if release.get("draft"):
        raise ReleaseIntegrityError(f"Release {tag} is still a draft")

    prerelease = release.get("prerelease")
    if is_prerelease_version(version) and prerelease is not True:
        raise ReleaseIntegrityError(
            f"Prerelease {tag} must be marked prerelease=true on GitHub"
        )
    if not is_prerelease_version(version) and prerelease is not False:
        raise ReleaseIntegrityError(
            f"Stable release {tag} must not be marked prerelease=true on GitHub"
        )


def fetch_release(repository: str, tag: str) -> dict[str, Any]:
    """Resolve a release only by its exact tag, never by a latest alias."""
    if repository.count("/") != 1:
        raise ReleaseIntegrityError(
            f"Repository must have owner/name form, got {repository!r}"
        )
    endpoint = (
        "https://api.github.com/repos/"
        f"{repository}/releases/tags/{quote(tag, safe='')}"
    )
    release = fetch_json(endpoint)
    validate_release_metadata(release, tag)
    return release


def parse_integrity_record(body: str, asset_name: str) -> IntegrityRecord:
    """Parse one asset's bytes and full SHA-256 from release-note prose."""
    pattern = re.compile(
        rf"(?im)^[^\n]*{re.escape(asset_name)}[^\n]*?"
        rf"(?P<size>\d[\d,]*)\s+bytes[^\n]*?"
        rf"SHA-256\s+`?(?P<digest>[0-9a-f]{{64}})`?[^\n]*$"
    )
    matches = list(pattern.finditer(body))
    if len(matches) != 1:
        raise ReleaseIntegrityError(
            f"Release notes must contain exactly one integrity record for "
            f"{asset_name}; found {len(matches)}"
        )
    match = matches[0]
    return IntegrityRecord(
        name=asset_name,
        size=int(match.group("size").replace(",", "")),
        sha256=match.group("digest").lower(),
    )


def release_note_records(
    release: dict[str, Any], asset_names: Iterable[str]
) -> dict[str, IntegrityRecord]:
    """Read all required integrity records from the release description."""
    body = release.get("body")
    if not isinstance(body, str):
        raise ReleaseIntegrityError("Release notes body is missing")
    return {name: parse_integrity_record(body, name) for name in asset_names}


def metadata_records(
    release: dict[str, Any], asset_names: Iterable[str]
) -> dict[str, IntegrityRecord]:
    """Read required names, sizes, and GitHub SHA-256 metadata."""
    assets = release.get("assets")
    if not isinstance(assets, list):
        raise ReleaseIntegrityError("GitHub release asset list is missing")
    by_name = {
        asset.get("name"): asset
        for asset in assets
        if isinstance(asset, dict) and isinstance(asset.get("name"), str)
    }
    records: dict[str, IntegrityRecord] = {}
    for name in asset_names:
        asset = by_name.get(name)
        if asset is None:
            raise ReleaseIntegrityError(f"Required release asset is missing: {name}")
        size = asset.get("size")
        digest = asset.get("digest")
        if not isinstance(size, int):
            raise ReleaseIntegrityError(f"GitHub size is missing for {name}")
        if not isinstance(digest, str) or not digest.lower().startswith("sha256:"):
            raise ReleaseIntegrityError(f"GitHub SHA-256 digest is missing for {name}")
        sha256 = digest.split(":", 1)[1].lower()
        if not SHA256_RE.fullmatch(sha256):
            raise ReleaseIntegrityError(f"GitHub digest is malformed for {name}: {digest}")
        records[name] = IntegrityRecord(name=name, size=size, sha256=sha256)
    return records


def compare_records(
    notes: dict[str, IntegrityRecord], metadata: dict[str, IntegrityRecord]
) -> None:
    """Require release-note integrity text to match GitHub metadata."""
    errors: list[str] = []
    for name, expected in notes.items():
        actual = metadata[name]
        if expected.size != actual.size:
            errors.append(
                f"{name}: release notes say {expected.size} bytes; "
                f"GitHub metadata says {actual.size}"
            )
        if expected.sha256 != actual.sha256:
            errors.append(
                f"{name}: release notes SHA-256 {expected.sha256}; "
                f"GitHub metadata SHA-256 {actual.sha256}"
            )
    if errors:
        raise ReleaseIntegrityError("\n".join(errors))


def public_latest_release_references(root: Path) -> list[str]:
    """Return public text locations containing the repository-wide alias."""
    findings: list[str] = []
    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in PUBLIC_TEXT_SUFFIXES:
            continue
        if any(part in IGNORED_DIRECTORIES for part in path.relative_to(root).parts):
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        for line_number, line in enumerate(text.splitlines(), start=1):
            if LATEST_RELEASE_TOKEN in line.lower():
                findings.append(f"{path.relative_to(root).as_posix()}:{line_number}")
    return findings


def assert_no_public_latest_release_references(root: Path) -> None:
    """Reject public instructions that can route to another product family."""
    findings = public_latest_release_references(root)
    if findings:
        raise ReleaseIntegrityError(
            "Public documentation must not use /releases/latest:\n- "
            + "\n- ".join(findings)
        )


def download_asset(url: str, destination: Path) -> None:
    """Download one immutable public release asset anonymously over HTTPS."""
    if urlsplit(url).scheme != "https":
        raise ReleaseIntegrityError(f"Expected an HTTPS asset download URL: {url}")
    request = Request(
        url, headers={"User-Agent": "Open-Genealogy-GRA-release-integrity"}
    )
    try:
        with urlopen(request, timeout=60) as response, destination.open("wb") as handle:
            while chunk := response.read(1024 * 1024):
                handle.write(chunk)
    except (HTTPError, URLError, TimeoutError) as error:
        raise ReleaseIntegrityError(f"Asset download failed: {url}: {error}") from error


def sha256_file(path: Path) -> str:
    """Return a lower-case SHA-256 digest for a file."""
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def assert_download_matches(path: Path, expected: IntegrityRecord) -> None:
    """Compare downloaded bytes with the public integrity record."""
    size = path.stat().st_size
    digest = sha256_file(path)
    if size != expected.size or digest != expected.sha256:
        raise ReleaseIntegrityError(
            f"Downloaded {expected.name} does not match GitHub metadata: "
            f"size={size}, SHA-256={digest}; expected size={expected.size}, "
            f"SHA-256={expected.sha256}"
        )


def safely_extract_zip(archive_path: Path, destination: Path) -> None:
    """Extract a ZIP after rejecting traversal and symbolic-link entries."""
    destination = destination.resolve()
    with zipfile.ZipFile(archive_path) as archive:
        for info in archive.infolist():
            relative = PurePosixPath(info.filename)
            if relative.is_absolute() or ".." in relative.parts:
                raise ReleaseIntegrityError(
                    f"Unsafe path in Agent Skill ZIP: {info.filename}"
                )
            unix_mode = info.external_attr >> 16
            if stat.S_ISLNK(unix_mode):
                raise ReleaseIntegrityError(
                    f"Symbolic link in Agent Skill ZIP: {info.filename}"
                )
            target = (destination / Path(*relative.parts)).resolve()
            try:
                target.relative_to(destination)
            except ValueError as error:
                raise ReleaseIntegrityError(
                    f"Unsafe extraction target in Agent Skill ZIP: {info.filename}"
                ) from error
        archive.extractall(destination)


def assert_exact_archive_manifest(archive_path: Path, version: str) -> None:
    """Verify exact complete ZIP member names and count before extraction."""
    expected_names = {
        f"gra/{relative}" for relative in expected_files_for_version(version)
    }
    with zipfile.ZipFile(archive_path) as archive:
        member_names = [info.filename for info in archive.infolist()]

    duplicates = sorted(
        name for name, count in Counter(member_names).items() if count > 1
    )
    if duplicates:
        raise ReleaseIntegrityError(
            "Duplicate member filename(s) in Agent Skill ZIP: "
            + ", ".join(duplicates)
        )

    actual_set = set(member_names)
    unexpected = sorted(actual_set - expected_names)
    missing = sorted(expected_names - actual_set)
    if unexpected or missing or len(member_names) != len(expected_names):
        details: list[str] = []
        if missing:
            details.append("missing: " + ", ".join(missing))
        if unexpected:
            details.append("unexpected: " + ", ".join(unexpected))
        raise ReleaseIntegrityError(
            f"Agent Skill ZIP archive manifest mismatch for v{version} "
            f"(expected {len(expected_names)} exact members, found {len(member_names)}): "
            + "; ".join(details)
        )


def validate_agent_zip(archive_path: Path, version: str, stage: Path) -> None:
    """Verify exact archive manifest, extract safely, and run runtime validator."""
    assert_exact_archive_manifest(archive_path, version)
    safely_extract_zip(archive_path, stage)
    errors = validate_skill(stage / "gra", expected_version=version)
    if errors:
        raise ReleaseIntegrityError(
            "Downloaded Agent Skill ZIP failed runtime validation:\n- "
            + "\n- ".join(errors)
        )


def validate_chat_artifact(chat_path: Path, version: str) -> None:
    """Verify the paired Chat Edition declares the exact release version."""
    try:
        text = chat_path.read_text(encoding="utf-8")
    except UnicodeDecodeError as error:
        raise ReleaseIntegrityError(
            f"Downloaded Chat Edition is not valid UTF-8: {chat_path.name}"
        ) from error

    if len(text) >= 8000:
        raise ReleaseIntegrityError("Chat Edition must be under 8000 characters")
    if not text.strip():
        raise ReleaseIntegrityError(
            f"Downloaded Chat Edition is empty: {chat_path.name}"
        )

    match = CHAT_HEADING_RE.search(text)
    if not match:
        raise ReleaseIntegrityError(
            f"Downloaded Chat Edition {chat_path.name} is missing a valid "
            f"v{version} Skill Edition (Chat) heading"
        )
    found = match.group("version")
    if found != version:
        raise ReleaseIntegrityError(
            f"Downloaded Chat Edition {chat_path.name} declares version "
            f"{found}; expected {version}"
        )


def asset_download_urls(
    release: dict[str, Any], asset_names: Iterable[str]
) -> dict[str, str]:
    """Return browser download URLs for required assets."""
    assets = release.get("assets", [])
    by_name = {
        asset.get("name"): asset
        for asset in assets
        if isinstance(asset, dict)
    }
    urls: dict[str, str] = {}
    for name in asset_names:
        url = by_name[name].get("browser_download_url")
        if not isinstance(url, str) or not url.startswith("https://"):
            raise ReleaseIntegrityError(f"Download URL is missing for {name}")
        urls[name] = url
    return urls


def verify_paired_release_assets(
    release: dict[str, Any],
    tag: str,
    source_root: Path,
    downloaded: dict[str, Path],
    stage_root: Path,
) -> dict[str, IntegrityRecord]:
    """Validate release metadata, notes, asset digests, and contents."""
    version = version_from_tag(tag)
    asset_names = expected_asset_names(tag)

    assert_no_public_latest_release_references(source_root)
    validate_release_metadata(release, tag)
    notes = release_note_records(release, asset_names)
    metadata = metadata_records(release, asset_names)
    compare_records(notes, metadata)

    for name in asset_names:
        if name not in downloaded:
            raise ReleaseIntegrityError(f"Downloaded asset is missing: {name}")
        assert_download_matches(downloaded[name], metadata[name])

    if tag in GRACIE_FILES:
        # The builder tests bind these digests to reviewed files and shared guides.
        # Never extract a downloaded GRAcie archive to verify its content.
        assets = release["assets"]
        if (len(assets) != len(asset_names)
                or any(not isinstance(asset, dict) for asset in assets)):
            raise ReleaseIntegrityError(f"Expected exactly {len(asset_names)} files")
        for name, pinned in GRACIE_FILES[tag].items():
            if metadata[name].sha256 != pinned:
                raise ReleaseIntegrityError(f"Unreviewed GRAcie file: {name}")
        return metadata

    agent_name, chat_name = asset_names
    validate_agent_zip(downloaded[agent_name], version, stage_root)
    validate_chat_artifact(downloaded[chat_name], version)
    return metadata


# Packaging tags have one ZIP and retain a separately versioned runtime.
# Pin the baseline explicitly. Unknown pairs require a reviewed mapping.
COMPONENTS = {"gra-agent-packager-v9.2.1": ("gra-skill-v9.2.1.zip", "v9.2.0")}


def compare_runtime_files(component: Path, baseline: Path, version: str) -> None:
    """Require exact member names and uncompressed bytes, including line endings."""
    for path in (component, baseline):
        assert_exact_archive_manifest(path, version)
    with zipfile.ZipFile(component) as new, zipfile.ZipFile(baseline) as old:
        for name in old.namelist():
            if new.read(name) != old.read(name):
                raise ReleaseIntegrityError(f"Packaging release changed runtime file {name}")


def check_component(repository: str, tag: str) -> None:
    """Verify a published packaging-only release against the pinned product ZIP."""
    if tag not in COMPONENTS:
        raise ReleaseIntegrityError(f"No approved runtime mapping for {tag}")
    name, baseline_tag = COMPONENTS[tag]
    component = fetch_json(
        f"https://api.github.com/repos/{repository}/releases/tags/{quote(tag, safe='')}"
    )
    if (component.get("tag_name") != tag or component.get("draft") is not False
            or component.get("prerelease") is not False):
        raise ReleaseIntegrityError(f"Unexpected component release metadata for {tag}")
    matches = re.findall(
        rf"(?m)^\|\s*`{re.escape(name)}`\s*\|\s*([\d,]+)\s*\|\s*`([a-f0-9]{{64}})`\s*\|\s*$",
        component.get("body") or "",
    )
    if len(matches) != 1:
        raise ReleaseIntegrityError("Expected one component integrity row")
    size, digest = matches[0]
    records = metadata_records(component, [name])
    compare_records({name: IntegrityRecord(name, int(size.replace(",", "")), digest)}, records)
    baseline = fetch_release(repository, baseline_tag)
    old_name, _ = expected_asset_names(baseline_tag)
    old_records = metadata_records(baseline, [old_name])
    compare_records(release_note_records(baseline, [old_name]), old_records)
    with tempfile.TemporaryDirectory(prefix="gra-component-") as temp:
        root = Path(temp)
        for release, asset, record in [(component, name, records[name]),
                                       (baseline, old_name, old_records[old_name])]:
            download_asset(asset_download_urls(release, [asset])[asset], root / asset)
            assert_download_matches(root / asset, record)
        compare_runtime_files(root / name, root / old_name, version_from_tag(baseline_tag))
    print(f"Packaging integrity passed: {tag} matches {baseline_tag}")


def run_check(repository: str, tag: str, source_root: Path) -> None:
    """Run the complete read-only release-integrity smoke test."""
    if tag.startswith("gra-agent-packager-"):
        return check_component(repository, tag)
    asset_names = expected_asset_names(tag)
    assert_no_public_latest_release_references(source_root)

    release = fetch_release(repository, tag)
    notes = release_note_records(release, asset_names)
    metadata = metadata_records(release, asset_names)
    compare_records(notes, metadata)
    urls = asset_download_urls(release, asset_names)

    with tempfile.TemporaryDirectory(prefix=f"gra-release-{tag}-") as temp_dir:
        temp_root = Path(temp_dir)
        downloaded: dict[str, Path] = {}
        for name in asset_names:
            path = temp_root / name
            download_asset(urls[name], path)
            downloaded[name] = path
        verify_paired_release_assets(
            release,
            tag,
            source_root,
            downloaded,
            temp_root / "extracted",
        )

    print(f"GRA release integrity check passed: {repository} {tag}")
    for name in asset_names:
        record = metadata[name]
        print(f"- {name}: {record.size} bytes; SHA-256 {record.sha256}")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Verify an exact published GRA release and its public links."
    )
    parser.add_argument(
        "--repository",
        default=os.environ.get("GITHUB_REPOSITORY", DEFAULT_REPOSITORY),
        help="GitHub owner/name (default: current workflow repository).",
    )
    parser.add_argument(
        "--tag",
        required=True,
        help=(
            "Exact GRA release tag in vX.Y.Z, vX.Y.Z-beta.N or vX.Y.Z-rc.N form; "
            "latest aliases are forbidden."
        ),
    )
    parser.add_argument(
        "--source-root",
        type=Path,
        default=Path(__file__).resolve().parents[1],
        help="Repository root whose public documentation should be scanned.",
    )
    args = parser.parse_args()

    try:
        run_check(args.repository, args.tag, args.source_root.resolve())
    except ReleaseIntegrityError as error:
        print(f"GRA release integrity check failed:\n{error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
