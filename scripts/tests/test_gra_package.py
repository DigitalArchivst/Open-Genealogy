"""Offline tests for the v9 and v10 GRA runtime package contracts."""

from __future__ import annotations

import os
import stat
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch


SCRIPTS = Path(__file__).resolve().parents[1]
REPO = SCRIPTS.parent
sys.path.insert(0, str(SCRIPTS))

import package_gra_skill as package  # noqa: E402
import validate_gra_skill_zip as validator  # noqa: E402


SAMPLE_VERIFIER_SOURCE = (
    '#!/usr/bin/env python3\n'
    '"""Minimal stdlib verifier fixture for offline packaging tests."""\n\n'
    'def verify() -> bool:\n'
    '    return True\n'
)


def create_skill_fixture(
    root: Path,
    version: str,
    *,
    include_verifier: bool | None = None,
    readme_status_line: str | None = None,
    marker_prefix: str = "v9",
    crlf: bool = False,
    mtime: int | None = None,
    readonly: bool = False,
) -> Path:
    """Create a self-contained synthetic GRA runtime tree for offline tests."""
    is_v10 = validator.is_valid_version_token(version) and validator.major_version(version) >= 10
    if include_verifier is None:
        include_verifier = is_v10
    if readme_status_line is None:
        if "-beta." in version:
            readme_status_line = f"v{version} is a beta (prerelease)."
        elif validator.is_prerelease_version(version):
            readme_status_line = f"v{version} is a release candidate (prerelease)."
        else:
            readme_status_line = f"v{version} is the current release."

    files: dict[str, str] = {
        "SKILL.md": (
            "---\n"
            "name: gra\n"
            "description: Synthetic test fixture for GRA packaging.\n"
            "metadata:\n"
            f'  version: "v{version} Skill Edition"\n'
            "---\n\n"
            f"# Genealogical Research Assistant v{version} Skill Edition\n\n"
            f"<!-- {marker_prefix}:body:start -->\n"
            "Source-bounded test body.\n"
            f"<!-- {marker_prefix}:agent-only:start -->\n"
            "Agent-only section.\n"
            f"<!-- {marker_prefix}:agent-only:end -->\n"
            f"<!-- {marker_prefix}:body:end -->\n"
        ),
        "README.md": (
            f"# Genealogical Research Assistant v{version} Agent Skill\n\n"
            "## Release Status\n\n"
            f"{readme_status_line}\n\n"
            "See [SKILL.md](SKILL.md) and [LICENSE](LICENSE).\n"
        ),
        "LICENSE": "Creative Commons Attribution-NonCommercial-ShareAlike 4.0\n",
        "agents/openai.yaml": (
            f"# GRA v{version} Skill Edition\n"
            "interface:\n"
            '  display_name: "Genealogical Research Assistant"\n'
            '  short_description: "GPS-aligned genealogy assistant."\n'
            '  default_prompt: "Analyze this record."\n'
        ),
        "references/research-assistant-full.md": (
            f"# Genealogical Research Assistant v{version} Skill Edition\n\n"
            "Full reference body.\n"
        ),
        "references/companion-reference.md": (
            f"# GRA v{version} Skill Edition — Companion Reference\n\n"
            "Companion reference body.\n"
        ),
    }
    if include_verifier:
        files["scripts/verify_evidence.py"] = SAMPLE_VERIFIER_SOURCE

    stage = root / "gra"
    for relative, text in files.items():
        data = text.encode("utf-8")
        if crlf:
            data = data.replace(b"\n", b"\r\n")
        destination = stage / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(data)
        if mtime is not None:
            os.utime(destination, (mtime, mtime))
        if readonly:
            destination.chmod(stat.S_IREAD)
    return stage


def make_writable_tree(root: Path) -> None:
    """Restore write permissions before TemporaryDirectory cleanup on Windows."""
    for path in root.rglob("*"):
        if path.is_file():
            try:
                path.chmod(stat.S_IWRITE | stat.S_IREAD)
            except OSError:
                pass


class GraPackageTests(unittest.TestCase):
    def assert_canonical_zip(
        self, zip_path: Path, expected_files: set[str]
    ) -> None:
        expected_names = [
            (Path("gra") / relative).as_posix()
            for relative in sorted(expected_files)
        ]
        with zipfile.ZipFile(zip_path) as archive:
            self.assertEqual(expected_names, archive.namelist())
            self.assertEqual(b"", archive.comment)
            for info in archive.infolist():
                with self.subTest(path=info.filename):
                    mode = info.external_attr >> 16
                    self.assertEqual(package.ZIP_DATE_TIME, info.date_time)
                    self.assertEqual(
                        package.ZIP_CREATE_SYSTEM, info.create_system
                    )
                    self.assertEqual(stat.S_IFREG, stat.S_IFMT(mode))
                    self.assertEqual(0o644, stat.S_IMODE(mode))
                    self.assertEqual(
                        package.ZIP_COMPRESSION, info.compress_type
                    )
                    self.assertEqual(b"", info.extra)
                    self.assertEqual(b"", info.comment)
                    self.assertNotIn(b"\r", archive.read(info))

    # --- Stable v9.2.0 schema preservation (6 files) ---

    def test_v9_exact_six_file_manifest_is_valid(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            stage = create_skill_fixture(Path(temp_dir), "9.2.0")
            self.assertEqual([], validator.validate(stage, "9.2.0"))

    def test_v9_rejects_extra_runtime_file_including_v10_verifier(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            stage = create_skill_fixture(
                Path(temp_dir), "9.2.0", include_verifier=True
            )
            errors = validator.validate(stage, "9.2.0")
            self.assertIn(
                "Unexpected runtime file: scripts/verify_evidence.py", errors
            )

    def test_v9_mismatched_runtime_version_surface_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            stage = create_skill_fixture(Path(temp_dir), "9.2.0")
            openai = stage / "agents" / "openai.yaml"
            text = openai.read_text(encoding="utf-8")
            openai.write_text(
                text.replace("v9.2.0", "v9.9.0", 1), encoding="utf-8"
            )
            errors = validator.validate(stage, "9.2.0")
            self.assertTrue(
                any("Version mismatch" in error for error in errors), errors
            )

    def test_v9_built_zip_is_canonical_and_reproducible(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            try:
                first_source = create_skill_fixture(
                    root / "first", "9.2.0", crlf=False, mtime=946684800
                )
                second_source = create_skill_fixture(
                    root / "second",
                    "9.2.0",
                    crlf=True,
                    mtime=1735689600,
                    readonly=True,
                )
                first_zip = root / "out-a" / "gra-skill-v9.2.0.zip"
                second_zip = root / "out-b" / "gra-skill-v9.2.0.zip"

                with patch.object(package, "SKILL_ROOT", first_source):
                    package.build_zip("9.2.0", first_zip)
                with patch.object(package, "SKILL_ROOT", second_source):
                    package.build_zip("9.2.0", second_zip)

                self.assertEqual(
                    first_zip.read_bytes(), second_zip.read_bytes()
                )
                self.assert_canonical_zip(
                    first_zip, validator.V9_EXPECTED_FILES
                )
            finally:
                make_writable_tree(root)

    # --- v10.0.0-rc.1 schema & RC token support (7 files) ---

    def test_v10_rc_default_version_parses_exact_rc_token(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            source = create_skill_fixture(Path(temp_dir), "10.0.0-rc.1")
            with patch.object(package, "SKILL_ROOT", source):
                self.assertEqual("10.0.0-rc.1", package.read_default_version())

    def test_v10_rc_exact_seven_file_manifest_is_valid(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            stage = create_skill_fixture(Path(temp_dir), "10.0.0-rc.1")
            self.assertEqual([], validator.validate(stage, "10.0.0-rc.1"))

    def test_v10_rc_supports_v10_edition_markers(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            stage = create_skill_fixture(
                Path(temp_dir), "10.0.0-rc.1", marker_prefix="v10"
            )
            self.assertEqual([], validator.validate(stage, "10.0.0-rc.1"))

    def test_v10_rc_missing_verify_evidence_script_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            stage = create_skill_fixture(
                Path(temp_dir), "10.0.0-rc.1", include_verifier=False
            )
            errors = validator.validate(stage, "10.0.0-rc.1")
            self.assertIn(
                "Missing required file: scripts/verify_evidence.py", errors
            )

    def test_v10_rc_invalid_python_syntax_in_verifier_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            stage = create_skill_fixture(Path(temp_dir), "10.0.0-rc.1")
            (stage / "scripts" / "verify_evidence.py").write_text(
                "def broken(:\n    pass\n", encoding="utf-8"
            )
            errors = validator.validate(stage, "10.0.0-rc.1")
            self.assertTrue(
                any("invalid Python syntax" in error for error in errors),
                errors,
            )

    def test_v10_rc_extra_eighth_file_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            stage = create_skill_fixture(Path(temp_dir), "10.0.0-rc.1")
            extra = stage / "scripts" / "unexpected.py"
            extra.write_text("print('no')\n", encoding="utf-8")
            errors = validator.validate(stage, "10.0.0-rc.1")
            self.assertIn(
                "Unexpected runtime file: scripts/unexpected.py", errors
            )

    def test_v10_rc_claiming_current_release_in_readme_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            stage = create_skill_fixture(
                Path(temp_dir),
                "10.0.0-rc.1",
                readme_status_line="v10.0.0-rc.1 is the current release.",
            )
            errors = validator.validate(stage, "10.0.0-rc.1")
            self.assertTrue(
                any("release candidate" in error for error in errors), errors
            )

    def test_v10_rc_rejects_mismatched_version_or_filename(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            source = create_skill_fixture(root, "10.0.0-rc.1")
            with patch.object(package, "SKILL_ROOT", source):
                with self.assertRaisesRegex(SystemExit, "Mismatched --version"):
                    package.build_zip(
                        "10.0.0", root / "gra-skill-v10.0.0.zip"
                    )
                with self.assertRaisesRegex(SystemExit, "must be"):
                    package.build_zip(
                        "10.0.0-rc.1", root / "gra-skill-v10.0.0.zip"
                    )
                for bad_version in ("99", "10.0.0-rc.0", "10.0.0-beta.01", "v10.0.0-rc.1"):
                    with self.subTest(bad_version=bad_version):
                        with self.assertRaisesRegex(SystemExit, "Invalid --version"):
                            package.build_zip(
                                bad_version,
                                root / f"gra-skill-v{bad_version}.zip",
                            )

    def test_v10_rc_build_is_canonical_and_reproducible_across_timestamps(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            try:
                first_source = create_skill_fixture(
                    root / "first", "10.0.0-rc.1", crlf=False, mtime=946684800
                )
                second_source = create_skill_fixture(
                    root / "second",
                    "10.0.0-rc.1",
                    crlf=True,
                    mtime=1735689600,
                    readonly=True,
                )
                first_zip = root / "out-a" / "gra-skill-v10.0.0-rc.1.zip"
                second_zip = root / "out-b" / "gra-skill-v10.0.0-rc.1.zip"

                with patch.object(package, "SKILL_ROOT", first_source):
                    package.build_zip("10.0.0-rc.1", first_zip)
                with patch.object(package, "SKILL_ROOT", second_source):
                    package.build_zip("10.0.0-rc.1", second_zip)

                self.assertEqual(
                    first_zip.read_bytes(), second_zip.read_bytes()
                )
                self.assert_canonical_zip(
                    first_zip, validator.V10_EXPECTED_FILES
                )

                # Extract built RC ZIP and verify all 7 members validate cleanly.
                extracted = root / "extracted"
                with zipfile.ZipFile(first_zip) as archive:
                    archive.extractall(extracted)
                self.assertEqual(
                    [], validator.validate(extracted / "gra", "10.0.0-rc.1")
                )
            finally:
                make_writable_tree(root)

    # --- Live candidate README & Codex metadata checks ---

    def test_candidate_readme_and_openai_yaml_match_beta_contract(self) -> None:
        readme_path = REPO / "skills" / "gra" / "README.md"
        openai_path = REPO / "skills" / "gra" / "agents" / "openai.yaml"

        readme_text = readme_path.read_text(encoding="utf-8")
        openai_text = openai_path.read_text(encoding="utf-8")

        self.assertEqual(
            [],
            validator.validate_readme_release_declaration(
                readme_text, "10.0.0-beta.1"
            ),
        )
        self.assertNotIn("/releases/latest", readme_text.lower())

        _, openai_re = validator.VERSION_SURFACES["agents/openai.yaml heading"]
        match = openai_re.search(openai_text)
        self.assertIsNotNone(match)
        self.assertEqual("10.0.0-beta.1", match.group("version"))


if __name__ == "__main__":
    unittest.main()
