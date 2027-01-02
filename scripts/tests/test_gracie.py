"""Exercise the GRAcie v10.6.0 release with real builds and offline GitHub metadata."""
import hashlib
import io
import json
from pathlib import Path
import re
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import check_gra_release_integrity as check
import package_gracie as kit


TAG = "v10.6.0"
DOWNLOADS = (kit.AGENT, kit.CHAT, kit.SUITE, kit.WORKSHOP)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def members(data):
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        return {name: z.read(name) for name in z.namelist()}


class GracieTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.tmp = Path(folder.name)
        self.files = kit.build(ROOT)
        self.paths = {name: self.tmp / name for name in self.files}
        self.describe()

    def describe(self):
        assets, lines = [], []
        for name, data in self.files.items():
            self.paths[name].write_bytes(data)
            assets.append(dict(name=name, size=len(data), digest="sha256:" + sha(data)))
            lines.append(f"- {name} · {len(data):,} bytes · SHA-256 {sha(data)}")
        self.release = dict(tag_name=TAG, draft=False, prerelease=False,
                            assets=assets, body="\n".join(lines))

    def verify(self):
        return check.verify_paired_release_assets(
            self.release, TAG, self.tmp, self.paths, self.tmp / "stage"
        )

    def test_reproducible_reviewed_files(self):
        self.assertEqual(self.files, kit.build(ROOT))
        self.assertEqual(set(self.verify()), set(self.files))
        self.assertEqual(check.GRACIE_FILES[TAG], {n: sha(d) for n, d in self.files.items()})

    def test_every_route_shares_the_same_guides(self):
        agent, chat, suite = (members(self.files[n]) for n in DOWNLOADS[:3])
        self.assertEqual((16, 13, 71), (len(agent), len(chat), len(suite)))
        full = "01-full-package/"
        for name in kit.FILES:
            data = agent["gracie/" + name]
            self.assertEqual(data, suite[f"{full}skill/gracie/{name}"])
            self.assertEqual(data, suite[f"{full}plugin/skills/gracie/{name}"])
        for name in kit.SHARED:
            data = agent["gracie/" + name]
            for copy in (chat[name], suite[f"{full}mcp/content/{name}"],
                         suite[f"{full}instruction-set/{name}"]):
                self.assertEqual(data, copy)
        self.assertEqual(self.files[kit.WORKSHOP], agent["gracie/assets/workshop.html"])
        self.assertEqual(chat["GRAcie-Chat.txt"], suite[f"{full}prompt-under-8k/GRAcie-Chat.txt"])
        self.assertTrue(chat["GRAcie-Chat.txt"].endswith(
            b"This is a draft for human verification before use.\n"))

    def test_checksum_file_and_setup_fingerprints(self):
        listed = dict(reversed(line.split("  ")) for line in self.files[kit.SUMS].decode().splitlines())
        self.assertEqual(listed, {n: sha(self.files[n]) for n in DOWNLOADS})
        suite = members(self.files[kit.SUITE])
        rows = re.findall(r"^\| `([^`]+)` \| `([0-9a-f]{64})` \|$", suite["ADOPT.md"].decode(), re.M)
        self.assertEqual(4, len(rows))
        for name, digest in rows:
            self.assertEqual(digest, sha(suite["01-full-package/" + name]))

    def test_versions_and_labels(self):
        for name in DOWNLOADS[:3]:
            for member, data in members(self.files[name]).items():
                with self.subTest(member=member):
                    self.assertNotRegex(data.decode(), r"10\.6\.0-(?:rc|beta)|(?i:free public preview)")
        suite = members(self.files[kit.SUITE])
        plugin = json.loads(suite["01-full-package/plugin/.claude-plugin/plugin.json"])
        self.assertEqual(("gracie", kit.VERSION), (plugin["name"], plugin["version"]))

    def test_links_inside_the_downloads(self):
        for name in DOWNLOADS[:3]:
            files = members(self.files[name])
            for member, data in files.items():
                if not member.endswith(".md"):
                    continue
                text = re.sub(r"```.*?```", "", data.decode(), flags=re.S)
                for link in re.findall(r"\]\(([^)\s#]+)[^)]*\)", text):
                    if link.startswith("http"):
                        continue
                    target = (Path("/") / member).parent / link
                    parts = []
                    for part in target.parts[1:]:
                        parts.pop() if part == ".." else parts.append(part)
                    self.assertIn("/".join(parts), files, f"{member}: {link}")

    def test_notes_and_guide_give_these_checksums(self):
        guide = (ROOT / "GETTING-STARTED.md").read_text("utf-8")
        for name in DOWNLOADS:
            record = check.parse_integrity_record(guide, name)
            self.assertEqual((record.size, record.sha256),
                             (len(self.files[name]), sha(self.files[name])))

    def test_extra_or_missing_asset(self):
        for change in (lambda a: a.append(dict(a[0])), lambda a: a.pop()):
            self.describe()
            change(self.release["assets"])
            with self.assertRaises(check.ReleaseIntegrityError):
                self.verify()

    def test_wrong_tag_or_status(self):
        for key, value in [("draft", True), ("prerelease", True), ("tag_name", "v10.6.1")]:
            with self.subTest(key=key):
                self.describe()
                self.release[key] = value
                with self.assertRaises(check.ReleaseIntegrityError):
                    self.verify()

    def test_corrupt_download(self):
        self.paths[kit.WORKSHOP].write_bytes(b"truncated")
        with self.assertRaises(check.ReleaseIntegrityError):
            self.verify()

    def test_reject_consistent_but_unreviewed_file(self):
        self.files[kit.WORKSHOP] += b"<!-- changed -->"
        self.describe()
        with self.assertRaisesRegex(check.ReleaseIntegrityError, "Unreviewed"):
            self.verify()
