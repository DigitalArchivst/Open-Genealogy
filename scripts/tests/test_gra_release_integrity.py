"""Offline tests for the published GRA release-integrity smoke check."""

from __future__ import annotations

import io
import os
import stat
import sys
import tempfile
import unittest
import warnings
import zipfile
from pathlib import Path
from unittest.mock import patch


SCRIPTS = Path(__file__).resolve().parents[1]
TESTS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(TESTS_DIR))

import check_gra_release_integrity as release_check  # noqa: E402
import package_gra_skill as package  # noqa: E402
from test_gra_package import create_skill_fixture  # noqa: E402


ZIP_NAME = "gra-skill-v9.2.0.zip"
CHAT_NAME = "research-assistant-v9.2.0-chat.md"
ZIP_DIGEST = "2" * 64
CHAT_DIGEST = "d" * 64

RC_TAG = "v10.0.0-rc.1"
RC_VERSION = "10.0.0-rc.1"
RC_ZIP_NAME = "gra-skill-v10.0.0-rc.1.zip"
RC_CHAT_NAME = "research-assistant-v10.0.0-rc.1-chat.md"


def sample_release() -> dict[str, object]:
    """Return a minimal coherent stable GitHub release payload."""
    return {
        "tag_name": "v9.2.0",
        "draft": False,
        "prerelease": False,
        "body": (
            "## Editions And Checksums\n\n"
            f"- Agent Skill: `{ZIP_NAME}` — 60,068 bytes — "
            f"SHA-256 `{ZIP_DIGEST}`.\n"
            f"- Chat Edition: `{CHAT_NAME}` — 8,016 bytes and 7,968 "
            f"LF-normalized characters — SHA-256 `{CHAT_DIGEST}`.\n"
        ),
        "assets": [
            {
                "name": ZIP_NAME,
                "size": 60068,
                "digest": f"sha256:{ZIP_DIGEST}",
                "browser_download_url": "https://example.invalid/agent.zip",
            },
            {
                "name": CHAT_NAME,
                "size": 8016,
                "digest": f"sha256:{CHAT_DIGEST}",
                "browser_download_url": "https://example.invalid/chat.md",
            },
        ],
    }


def build_offline_paired_release(
    root: Path,
    *,
    tag: str = RC_TAG,
    zip_version: str | None = None,
    chat_version: str | None = None,
    prerelease: bool = True,
    include_verifier: bool | None = None,
) -> tuple[dict[str, object], dict[str, Path], Path]:
    """Build real paired Agent ZIP + Chat .md files and matching release metadata."""
    tag_version = release_check.version_from_tag(tag)
    actual_zip_ver = zip_version or tag_version
    actual_chat_ver = chat_version or tag_version
    agent_name, chat_name = release_check.expected_asset_names(tag)

    # Build the Agent ZIP from a synthetic fixture.
    source_root = create_skill_fixture(
        root / "skill-src",
        actual_zip_ver,
        include_verifier=include_verifier,
    )
    built_zip = root / "downloads" / f"gra-skill-v{actual_zip_ver}.zip"
    if include_verifier is False and actual_zip_ver.startswith("10."):
        # Bypass build_zip validation to simulate a corrupted uploaded RC ZIP.
        built_zip.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(built_zip, "w") as archive:
            for path in sorted(source_root.rglob("*")):
                if path.is_file():
                    rel = path.relative_to(source_root).as_posix()
                    archive.write(path, f"gra/{rel}")
    else:
        with patch.object(package, "SKILL_ROOT", source_root):
            package.build_zip(actual_zip_ver, built_zip)

    final_zip = root / "downloads" / agent_name
    if built_zip != final_zip:
        final_zip.write_bytes(built_zip.read_bytes())

    chat_path = root / "downloads" / chat_name
    chat_path.parent.mkdir(parents=True, exist_ok=True)
    chat_path.write_text(
        f"# Genealogical Research Assistant v{actual_chat_ver} Skill Edition (Chat)\n\n"
        "Source-bounded chat prompt fixture.\n",
        encoding="utf-8",
    )

    zip_size = final_zip.stat().st_size
    zip_sha = release_check.sha256_file(final_zip)
    chat_size = chat_path.stat().st_size
    chat_sha = release_check.sha256_file(chat_path)

    release: dict[str, object] = {
        "tag_name": tag,
        "draft": False,
        "prerelease": prerelease,
        "body": (
            "## Editions And Checksums\n\n"
            f"- Agent Skill: `{agent_name}` — {zip_size:,} bytes — "
            f"SHA-256 `{zip_sha}`.\n"
            f"- Chat Edition: `{chat_name}` — {chat_size:,} bytes — "
            f"SHA-256 `{chat_sha}`.\n"
        ),
        "assets": [
            {
                "name": agent_name,
                "size": zip_size,
                "digest": f"sha256:{zip_sha}",
                "browser_download_url": f"https://example.invalid/{agent_name}",
            },
            {
                "name": chat_name,
                "size": chat_size,
                "digest": f"sha256:{chat_sha}",
                "browser_download_url": f"https://example.invalid/{chat_name}",
            },
        ],
    }

    docs_root = root / "docs"
    docs_root.mkdir(parents=True, exist_ok=True)
    (docs_root / "README.md").write_text(
        f"Download from https://github.com/example/repo/releases/tag/{tag}\n",
        encoding="utf-8",
    )

    return release, {agent_name: final_zip, chat_name: chat_path}, docs_root


class DownloadCredentialTests(unittest.TestCase):
    @patch.dict(os.environ, {"GITHUB_TOKEN": "unit-test-placeholder"})
    def test_api_credential_is_scoped_to_initial_github_api_request(self) -> None:
        request = release_check.github_api_request(
            "https://api.github.com/repos/example/example"
        )
        self.assertEqual(
            "Bearer unit-test-placeholder", request.get_header("Authorization")
        )
        self.assertNotIn("Authorization", request.headers)
        for bad_url in (
            "https://example.org/",
            "http://api.github.com/repos/example/example",
        ):
            with self.subTest(bad_url=bad_url):
                with self.assertRaises(release_check.ReleaseIntegrityError):
                    release_check.github_api_request(bad_url)

    @patch.dict(os.environ, {"GITHUB_TOKEN": "unit-test-placeholder"})
    @patch.object(release_check, "urlopen")
    def test_public_asset_is_requested_anonymously(self, mock_open) -> None:
        mock_open.return_value = io.BytesIO(b"public fixture")
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "artifact"
            release_check.download_asset(
                "https://github.com/example/example/releases/download/v1/artifact",
                output,
            )
            self.assertEqual(b"public fixture", output.read_bytes())
        request = mock_open.call_args.args[0]
        self.assertFalse(request.has_header("Authorization"))

    def test_non_https_asset_download_url_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaisesRegex(
                release_check.ReleaseIntegrityError, "HTTPS asset download URL"
            ):
                release_check.download_asset(
                    "http://github.com/example/example/releases/download/v1/artifact",
                    Path(temp) / "artifact",
                )


class GraReleaseIntegrityTests(unittest.TestCase):
    # --- Existing v9.2.0 checks preserved ---

    def test_exact_tag_derives_required_asset_names(self) -> None:
        self.assertEqual(
            (ZIP_NAME, CHAT_NAME),
            release_check.expected_asset_names("v9.2.0"),
        )

    def test_latest_alias_is_not_an_exact_gra_tag(self) -> None:
        with self.assertRaisesRegex(
            release_check.ReleaseIntegrityError, "exact form"
        ):
            release_check.expected_asset_names("latest")

    def test_release_note_records_match_metadata(self) -> None:
        release = sample_release()
        names = release_check.expected_asset_names("v9.2.0")
        notes = release_check.release_note_records(release, names)
        metadata = release_check.metadata_records(release, names)
        release_check.compare_records(notes, metadata)
        self.assertEqual(60068, notes[ZIP_NAME].size)
        self.assertEqual(CHAT_DIGEST, notes[CHAT_NAME].sha256)

    def test_release_note_digest_mismatch_is_rejected(self) -> None:
        release = sample_release()
        release["body"] = str(release["body"]).replace(
            ZIP_DIGEST, "3" * 64
        )
        names = release_check.expected_asset_names("v9.2.0")
        notes = release_check.release_note_records(release, names)
        metadata = release_check.metadata_records(release, names)
        with self.assertRaisesRegex(
            release_check.ReleaseIntegrityError,
            "release notes SHA-256",
        ):
            release_check.compare_records(notes, metadata)

    def test_missing_expected_asset_is_rejected(self) -> None:
        release = sample_release()
        release["assets"] = list(release["assets"])[1:]
        with self.assertRaisesRegex(
            release_check.ReleaseIntegrityError,
            "Required release asset is missing",
        ):
            release_check.metadata_records(release, (ZIP_NAME, CHAT_NAME))

    def test_public_latest_release_reference_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            (root / "README.md").write_text(
                "Download from https://github.com/example/repo/releases/latest\n",
                encoding="utf-8",
            )
            findings = release_check.public_latest_release_references(root)
            self.assertEqual(["README.md:1"], findings)
            with self.assertRaisesRegex(
                release_check.ReleaseIntegrityError,
                "must not use /releases/latest",
            ):
                release_check.assert_no_public_latest_release_references(root)

    def test_exact_release_link_is_allowed(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            (root / "README.md").write_text(
                "Download from https://github.com/example/repo/releases/tag/v9.2.0\n",
                encoding="utf-8",
            )
            release_check.assert_no_public_latest_release_references(root)

    def test_zip_path_traversal_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            archive_path = root / "unsafe.zip"
            with zipfile.ZipFile(archive_path, "w") as archive:
                archive.writestr("../outside.txt", "unsafe")
            with self.assertRaisesRegex(
                release_check.ReleaseIntegrityError,
                "Unsafe path",
            ):
                release_check.safely_extract_zip(archive_path, root / "stage")

    def test_zip_symlink_entry_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            archive_path = root / "symlink.zip"
            with zipfile.ZipFile(archive_path, "w") as archive:
                info = zipfile.ZipInfo("gra/link")
                info.create_system = 3
                info.external_attr = (stat.S_IFLNK | 0o777) << 16
                archive.writestr(info, "target")
            with self.assertRaisesRegex(
                release_check.ReleaseIntegrityError,
                "Symbolic link",
            ):
                release_check.safely_extract_zip(archive_path, root / "stage")

    # --- v10.0.0-rc.1 paired release validation & rejected mismatches ---

    def test_rc_tag_derives_exact_paired_asset_names(self) -> None:
        self.assertEqual(
            (RC_ZIP_NAME, RC_CHAT_NAME),
            release_check.expected_asset_names(RC_TAG),
        )

    def test_malformed_rc_or_component_tags_are_rejected(self) -> None:
        for bad_tag in (
            "v10.0.0-rc.0",
            "v10.0.0-rc",
            "v10.0.0-beta.0",
            "v10.0.0-beta.01",
            "v10.0.0-beta",
            "v10.0.0-beta.1-extra",
            "10.0.0-rc.1",
            "gra-agent-packager-v9.2.1",
        ):
            with self.subTest(bad_tag=bad_tag):
                with self.assertRaisesRegex(
                    release_check.ReleaseIntegrityError, "exact form"
                ):
                    release_check.expected_asset_names(bad_tag)

    def test_component_runtime_comparison_includes_changed_bytes(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            _, files, _ = build_offline_paired_release(root, tag="v9.2.0", prerelease=False)
            base = files[ZIP_NAME]
            release_check.compare_runtime_files(base, base, "9.2.0")
            other = root / "component.zip"
            with zipfile.ZipFile(base) as original, zipfile.ZipFile(other, "w") as changed:
                for name in original.namelist():
                    changed.writestr(name, original.read(name) + (b" " if name.endswith("SKILL.md") else b""))
            with self.assertRaisesRegex(release_check.ReleaseIntegrityError, "changed runtime"):
                release_check.compare_runtime_files(other, base, "9.2.0")
            with self.assertRaisesRegex(release_check.ReleaseIntegrityError, "No approved runtime"):
                release_check.check_component("owner/repo", "gra-agent-packager-v9.2.2")

    def test_beta_pair_and_rejected_mixed_or_stable_uploads(self) -> None:
        tag = "v10.0.0-beta.1"
        self.assertEqual(
            ("gra-skill-v10.0.0-beta.1.zip", "research-assistant-v10.0.0-beta.1-chat.md"),
            release_check.expected_asset_names(tag),
        )
        for changes in ({}, {"zip_version": RC_VERSION}, {"chat_version": RC_VERSION},
                        {"prerelease": False}, {"prerelease": "false"}):
            with self.subTest(changes=changes), tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                release, files, docs = build_offline_paired_release(root, tag=tag, **changes)
                args = release, tag, docs, files, root / "expanded"
                if changes:
                    with self.assertRaises(release_check.ReleaseIntegrityError):
                        release_check.verify_paired_release_assets(*args)
                else:
                    self.assertEqual(set(files), set(release_check.verify_paired_release_assets(*args)))

    def test_valid_paired_v10_rc_release_passes_offline_check(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            release, downloaded, docs_root = build_offline_paired_release(root)
            metadata = release_check.verify_paired_release_assets(
                release, RC_TAG, docs_root, downloaded, root / "extracted"
            )
            self.assertEqual({RC_ZIP_NAME, RC_CHAT_NAME}, set(metadata.keys()))

    def test_valid_paired_v9_stable_release_passes_offline_check(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            release, downloaded, docs_root = build_offline_paired_release(
                root, tag="v9.2.0", prerelease=False
            )
            metadata = release_check.verify_paired_release_assets(
                release, "v9.2.0", docs_root, downloaded, root / "extracted"
            )
            self.assertEqual({ZIP_NAME, CHAT_NAME}, set(metadata.keys()))

    def test_rc_release_not_marked_prerelease_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            release, downloaded, docs_root = build_offline_paired_release(
                root, prerelease=False
            )
            with self.assertRaisesRegex(
                release_check.ReleaseIntegrityError, "prerelease=true"
            ):
                release_check.verify_paired_release_assets(
                    release, RC_TAG, docs_root, downloaded, root / "extracted"
                )

    def test_stable_release_marked_prerelease_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            release, downloaded, docs_root = build_offline_paired_release(
                root, tag="v9.2.0", prerelease=True
            )
            with self.assertRaisesRegex(
                release_check.ReleaseIntegrityError, "must not be marked prerelease"
            ):
                release_check.verify_paired_release_assets(
                    release, "v9.2.0", docs_root, downloaded, root / "extracted"
                )

    def test_rc_release_with_mismatched_agent_runtime_version_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            release, downloaded, docs_root = build_offline_paired_release(
                root, zip_version="10.0.0-rc.2"
            )
            with self.assertRaisesRegex(
                release_check.ReleaseIntegrityError,
                "failed runtime validation",
            ):
                release_check.verify_paired_release_assets(
                    release, RC_TAG, docs_root, downloaded, root / "extracted"
                )

    def test_rc_release_missing_v10_verifier_in_zip_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            release, downloaded, docs_root = build_offline_paired_release(
                root, include_verifier=False
            )
            with self.assertRaisesRegex(
                release_check.ReleaseIntegrityError,
                "scripts/verify_evidence.py",
            ):
                release_check.verify_paired_release_assets(
                    release, RC_TAG, docs_root, downloaded, root / "extracted"
                )

    def test_agent_zip_with_harmless_extra_top_level_readme_is_rejected_before_extraction(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            _, downloaded, _ = build_offline_paired_release(root)
            zip_path = downloaded[RC_ZIP_NAME]
            with zipfile.ZipFile(zip_path, "a") as archive:
                archive.writestr("README.md", "Harmless sibling file.\n")
            stage = root / "extracted"
            with self.assertRaisesRegex(
                release_check.ReleaseIntegrityError,
                "unexpected: README.md",
            ):
                release_check.validate_agent_zip(zip_path, RC_VERSION, stage)
            self.assertFalse(stage.exists())

    def test_agent_zip_with_duplicate_member_filename_is_rejected_before_extraction(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            _, downloaded, _ = build_offline_paired_release(root)
            zip_path = downloaded[RC_ZIP_NAME]
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", UserWarning)
                with zipfile.ZipFile(zip_path, "a") as archive:
                    archive.writestr("gra/README.md", "Duplicate member.\n")
            stage = root / "extracted"
            with self.assertRaisesRegex(
                release_check.ReleaseIntegrityError,
                "Duplicate member filename.*gra/README.md",
            ):
                release_check.validate_agent_zip(zip_path, RC_VERSION, stage)
            self.assertFalse(stage.exists())

    def test_v9_agent_zip_with_extra_top_level_readme_is_rejected_before_extraction(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            _, downloaded, _ = build_offline_paired_release(
                root, tag="v9.2.0", prerelease=False
            )
            zip_path = downloaded[ZIP_NAME]
            with zipfile.ZipFile(zip_path, "a") as archive:
                archive.writestr("README.md", "Harmless sibling file.\n")
            stage = root / "extracted"
            with self.assertRaisesRegex(
                release_check.ReleaseIntegrityError,
                "unexpected: README.md",
            ):
                release_check.validate_agent_zip(zip_path, "9.2.0", stage)
            self.assertFalse(stage.exists())

    def test_rc_release_with_mismatched_chat_heading_version_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            release, downloaded, docs_root = build_offline_paired_release(
                root, chat_version="9.2.0"
            )
            with self.assertRaisesRegex(
                release_check.ReleaseIntegrityError,
                "declares version 9.2.0; expected 10.0.0-rc.1",
            ):
                release_check.verify_paired_release_assets(
                    release, RC_TAG, docs_root, downloaded, root / "extracted"
                )

    def test_rc_release_download_byte_tampering_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            release, downloaded, docs_root = build_offline_paired_release(root)
            downloaded[RC_CHAT_NAME].write_text(
                downloaded[RC_CHAT_NAME].read_text(encoding="utf-8") + "tampered\n",
                encoding="utf-8",
            )
            with self.assertRaisesRegex(
                release_check.ReleaseIntegrityError,
                "does not match GitHub metadata",
            ):
                release_check.verify_paired_release_assets(
                    release, RC_TAG, docs_root, downloaded, root / "extracted"
                )


if __name__ == "__main__":
    unittest.main()
