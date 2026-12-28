"""Exercise the Community preview with real builds and offline GitHub metadata."""
import hashlib
import io
from pathlib import Path
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import check_gra_release_integrity as check
import package_gracie_community as kit


TAG = "v10.5.0-rc.3"


class CommunityTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.tmp = Path(folder.name)
        self.zips = kit.build(ROOT)
        self.paths = {name: self.tmp / name for name in self.zips}
        self.describe()

    def describe(self):
        assets, lines = [], []
        for name, data in self.zips.items():
            self.paths[name].write_bytes(data)
            sha = hashlib.sha256(data).hexdigest()
            assets.append(dict(name=name, size=len(data), digest="sha256:" + sha))
            lines.append(f"- {name} · {len(data)} bytes · SHA-256 {sha}")
        self.release = dict(tag_name=TAG, draft=False, prerelease=True,
                            assets=assets, body="\n".join(lines))

    def verify(self):
        return check.verify_paired_release_assets(
            self.release, TAG, self.tmp, self.paths, self.tmp / "stage"
        )

    def test_reproducible_reviewed_archives(self):
        self.assertEqual(self.zips, kit.build(ROOT))
        self.assertEqual((kit.AGENT, kit.CHAT), check.expected_asset_names(TAG))
        self.assertEqual(set(self.verify()), set(self.zips))
        self.assertEqual(check.COMMUNITY_ZIPS[TAG],
                         {n: hashlib.sha256(d).hexdigest() for n, d in self.zips.items()})

    def test_manifest_and_shared_guides(self):
        with zipfile.ZipFile(self.paths[kit.AGENT]) as a, zipfile.ZipFile(self.paths[kit.CHAT]) as c:
            self.assertEqual(sorted("gracie-community/" + f for f in kit.FILES), a.namelist())
            self.assertEqual(sorted(["GRAcie-Chat.txt", "LICENSE", "START-HERE.txt", *kit.GUIDES]),
                             c.namelist())
            self.assertEqual((11, 7), (len(a.namelist()), len(c.namelist())))
            for z in (a, c):
                self.assertIsNone(z.testzip())
                for member in z.infolist():
                    self.assertEqual(member.external_attr >> 16, 0o100644)
                    self.assertFalse(member.extra or member.comment)
            for guide in kit.GUIDES:
                self.assertEqual(a.read("gracie-community/references/" + guide), c.read(guide))
            self.assertEqual(a.read("gracie-community/LICENSE"), c.read("LICENSE"))
            self.assertIn(b"name: gracie-community\n", a.read("gracie-community/SKILL.md"))
            self.assertIn(b"$gracie-community", a.read("gracie-community/agents/openai.yaml"))
            self.assertTrue(c.read("GRAcie-Chat.txt").endswith(
                b"This is a draft for human verification before use.\n"))

    def test_no_extra_assets(self):
        self.release["assets"].append(dict(self.release["assets"][0]))
        with self.assertRaises(check.ReleaseIntegrityError):
            self.verify()

    def test_missing_chat(self):
        self.release["assets"].pop()
        with self.assertRaises(check.ReleaseIntegrityError):
            self.verify()

    def test_wrong_tag_or_status(self):
        for key, value in [("draft", True), ("prerelease", False), ("tag_name", "v10.5.0")]:
            with self.subTest(key=key):
                self.describe()
                self.release[key] = value
                with self.assertRaises(check.ReleaseIntegrityError):
                    self.verify()

    def test_mismatched_notes(self):
        self.release["body"] = self.release["body"].replace(" bytes", "0 bytes")
        with self.assertRaises(check.ReleaseIntegrityError):
            self.verify()

    def test_corrupt_download(self):
        self.paths[kit.AGENT].write_bytes(b"truncated")
        with self.assertRaises(check.ReleaseIntegrityError):
            self.verify()

    def test_reject_consistent_but_unreviewed_archives(self):
        for name, member, data in [
            (kit.AGENT, "../outside", b"unsafe"),
            (kit.AGENT, "gracie-community/SKILL.md", b"wrong version"),
            (kit.CHAT, "field-guide.md", b"guide from another edition"),
        ]:
            with self.subTest(member=member):
                self.zips = kit.build(ROOT)
                with zipfile.ZipFile(io.BytesIO(self.zips[name])) as z:
                    files = {k: z.read(k) for k in z.namelist()}
                files[member] = data
                self.zips[name] = kit.archive(files)
                self.describe()
                with self.assertRaisesRegex(check.ReleaseIntegrityError, "Unreviewed"):
                    self.verify()
                self.assertFalse((self.tmp / "outside").exists())

    def test_no_implicit_future_format(self):
        self.assertEqual(check.expected_asset_names("v10.5.0-rc.4")[1],
                         "research-assistant-v10.5.0-rc.4-chat.md")
