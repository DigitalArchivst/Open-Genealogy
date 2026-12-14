"""End-to-end checks for the reader-facing evidence checker."""
import hashlib
import json
import os
import re
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


VERIFIER = Path(__file__).resolve().parents[2] / "skills/gra/scripts/verify_evidence.py"


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.case = Path(directory.name) / "case"
        self.case.mkdir()
        self.source = self.case / "register.txt"
        self.source.write_bytes(b"\xef\xbb\xbfFictional register\r\nEntry 184  \r\nFirst Street\r\n")
        self.entry = {"claim": "Entry 184 lists First Street.", "source": "register.txt",
                      "locator": "L2-L3", "quote": "Entry 184  \nFirst Street"}
        self.ledger = self.case / "ledger.json"

    def run_checker(self, *entries, **options):
        self.ledger.write_text(json.dumps({"question": "Which entry?", "entries": entries}), encoding="utf-8")
        run = subprocess.run([sys.executable, str(VERIFIER), str(self.case),
                              options.get("ledger", "ledger.json"), "--limit", str(len(entries) or 1)],
                             capture_output=True, text=True, check=False)
        return run.returncode, json.loads(run.stdout)

    def test_verification_requires_positive_limit_even_for_valid_ledger(self):
        self.ledger.write_text(json.dumps({"question": "Who?", "entries": [self.entry]}))
        for args in ([], ["--limit", "0"], ["--limit", "-1"]):
            with self.subTest(args=args):
                self.assertEqual(2, self.run_search("ledger.json", *args)[0])

    def test_failed_open_spends_verification_budget(self):
        missing = dict(self.entry, source="missing.txt")
        self.ledger.write_text(json.dumps({"question": "Which?", "entries": [missing, self.entry]}))
        code, report = self.run_search("ledger.json", "--limit", "1")
        self.assertEqual(1, code)
        self.assertEqual(["missing.txt"], report["attempts"])
        self.assertEqual(["unavailable", "unchecked"], [e["status"] for e in report["entries"]])

    def test_guide_runs_in_five_attempts_and_detects_false_quote(self):
        skill = VERIFIER.parents[1]
        guide = (skill / "README.md").read_text(encoding="utf8")
        companion = (skill / "references/companion-reference.md").read_text(encoding="utf8")
        blocks = re.findall(r"#### ([\w.-]+)\n\n```text\n([^`]+)```", guide)
        self.assertEqual(["index.md", "index-entry.txt", "passengers.txt"], [b[0] for b in blocks])
        for name, body in blocks:
            (self.case / name).write_text(body, encoding="utf8")
        ledger = json.loads(companion.split("### Ledger Example")[1].split("```json")[1].split("```")[0])
        self.ledger.write_text(json.dumps(ledger))
        code, first = self.run_search("--follow", "index.md", "--term", "Morgan", "--limit", "2")
        self.assertEqual(0, code)
        self.assertEqual(["passengers.txt"], [lead["source"] for lead in first["unvisited"]])
        code, second = self.run_search("--follow", "passengers.txt", "--term", "Morgan", "--limit", "1")
        self.assertEqual(0, code)
        code, check = self.run_search("ledger.json", "--limit", "2")
        self.assertEqual(0, code)
        self.assertEqual(2, check["quotes_matched"])
        self.assertEqual(5, sum(len(x["attempts"]) for x in [first, second, check]))
        entry = ledger["entries"][0]
        code, result = self.run_checker(dict(entry, quote="Other wording"), dict(entry, locator="L1"), entry)
        self.assertEqual(1, code)
        self.assertEqual(["failed", "failed", "matched"], [e["status"] for e in result["entries"]])
        self.assertEqual([entry["source"]], result["attempts"])

    def test_multiline_bom_crlf_and_whitespace(self):
        digest = hashlib.sha256(self.source.read_bytes()).hexdigest()
        code, report = self.run_checker(dict(self.entry, source_sha256=digest.upper()))
        self.assertEqual(0, code)
        self.assertEqual([{"entry": 1, "status": "matched", "source_sha256": digest}], report["entries"])
        self.assertEqual(1, report["quotes_matched"])

    def test_rejects_ambiguous_ledger_even_when_last_value_would_pass(self):
        text = json.dumps({"question": "Who paid?", "entries": [self.entry]})
        self.ledger.write_text(text.replace('"entries":', '"entries": [], "entries":'), encoding="utf-8")
        run = subprocess.run([sys.executable, str(VERIFIER), str(self.case), self.ledger.name, "--limit", "1"],
                             check=False, capture_output=True, text=True)
        self.assertEqual(2, run.returncode)
        self.assertIn("error", json.loads(run.stdout))

    def test_bad_record_preserves_other_results_without_echoing_claims(self):
        code, report = self.run_checker(self.entry, dict(self.entry, quote="Private text"))
        self.assertEqual(1, code)
        self.assertEqual(["matched", "failed"], [row["status"] for row in report["entries"]])
        self.assertNotIn("Private text", json.dumps(report))

    def test_reopens_and_checks_raw_source_fingerprint(self):
        code, first = self.run_checker(self.entry)
        self.assertEqual(0, code)
        saved = dict(self.entry, source_sha256=first["entries"][0]["source_sha256"])
        self.source.write_bytes(self.source.read_bytes().replace(b"Fictional", b"Copied"))
        self.assertEqual(1, self.run_checker(saved)[0])

    def test_fails_for_invalid_or_unsupported_inputs(self):
        edits = [{"locator": value} for value in ("2", "L0", "L2-3", "L2-L1", "L4", "L1-L9")]
        edits += [{"source": value} for value in ("../outside.txt", "C:register.txt", "/register.txt",
                  "//server/share/x.txt", "records.txt:stream", "missing.txt", "ledger.json", "CON.txt")]
        edits += [{"claim": ""}, {"quote": "Entry 184\nFirst Street"}, {"source_sha256": None}, {"quote": ""}]
        for edit in edits:
            with self.subTest(edit=edit):
                self.assertEqual(1, self.run_checker(dict(self.entry, **edit))[0])
        self.assertEqual(2, self.run_checker()[0])
        self.assertEqual(2, self.run_checker(self.entry, ledger="../case/ledger.json")[0])
        self.source.write_bytes(b"\xff\x00")
        self.assertEqual(1, self.run_checker(self.entry)[0])

    def test_existing_outside_record_and_symlink_escape(self):
        other = self.case.parent / "other"
        other.mkdir()
        outside = other / "outside.txt"
        outside.write_bytes(self.source.read_bytes())
        self.assertEqual(1, self.run_checker(dict(self.entry, source="../other/outside.txt"))[0])
        link = self.case / "linked"
        try:
            os.symlink(other, link, target_is_directory=True)
        except OSError:
            if os.name != "nt":
                raise
            # A directory junction exercises the same boundary without developer mode.
            subprocess.run(["cmd", "/d", "/c", "mklink", "/J", str(link), str(other)],
                           check=True, capture_output=True)
        self.assertEqual(1, self.run_checker(dict(self.entry, source="linked/outside.txt"))[0])

    def test_ledger_cannot_quote_itself_via_alias(self):
        alias = self.case / "ledger-copy.txt"
        self.run_checker(self.entry)
        os.link(self.ledger, alias)
        code, report = self.run_checker(dict(self.entry, source=alias.name))
        self.assertEqual(1, code)
        self.assertIn("separate", report["entries"][0]["reason"])

    def run_search(self, *options):
        result = subprocess.run([sys.executable, str(VERIFIER), str(self.case), *options],
                                capture_output=True, text=True, check=False)
        return result.returncode, json.loads(result.stdout) if result.stdout else {}

    def test_bounded_search_follows_real_links_logs_errors_and_leaves_the_next_lead(self):
        guide = self.case / "guide.md"
        guide.write_text("missing.txt\n[roll](folder/roll%20book.md#entries)\nregister.txt\n", encoding="utf-8")
        folder = self.case / "folder"
        folder.mkdir()
        (folder / "roll book.md").write_text("Index of members\nMember 184  \n", encoding="utf-8")
        options = ["--follow", "guide.md", "--term", "member", "--limit", "3"]
        code, report = self.run_search(*options)
        self.assertEqual(0, code)
        self.assertEqual(["opened", "unavailable", "opened"], [a["status"] for a in report["attempts"]])
        self.assertEqual(["guide.md", "missing.txt", "folder/roll book.md"], [a["source"] for a in report["attempts"]])
        final = report["attempts"][-1]
        self.assertEqual("L2", final["locator"])
        self.assertEqual({"locator": "L2", "quote": "Member 184  "}, final["matches"][-1])
        self.assertEqual([{"source": "register.txt", "from": "guide.md", "locator": "L3"}], report["unvisited"])
        self.assertEqual("budget", report["stop"])

    def test_local_search_skips_external_links_and_terminates_on_a_cycle(self):
        (self.case / "start.md").write_text(
            'See "member roll.txt" or \x60member roll.txt\x60.\n'
            '[elsewhere](../outside.txt) or [website](https://example.org/remote.txt).\n'
            'https://example.org/?document=register.txt\n',
            encoding="utf-8")
        (self.case / "member roll.txt").write_text("start.md\nmember Ω\n", encoding="utf-8")
        code, report = self.run_search("--follow", "start.md", "--term", "ω", "--limit", "8")
        self.assertEqual(0, code)
        self.assertEqual(["start.md", "member roll.txt"], [a["source"] for a in report["attempts"]])
        self.assertEqual([{"locator": "L2", "quote": "member Ω"}], report["attempts"][1]["matches"])
        self.assertEqual("no more linked records", report["stop"])

    def test_search_requires_a_budget_and_reports_an_inaccessible_start(self):
        self.assertEqual(2, self.run_search("--follow", "register.txt", "--term", "Entry")[0])
        self.assertEqual(2, self.run_search("--follow", "register.txt", "--term", "Entry", "--limit", "0")[0])
        self.assertEqual(2, self.run_search("--follow", "register.txt", "--limit", "1")[0])
        code, report = self.run_search("--follow", "../private.txt", "--term", "Entry", "--limit", "1")
        self.assertEqual(1, code)
        self.assertEqual("unavailable", report["attempts"][0]["status"])

    def test_search_discloses_excerpt_limit_without_changing_records(self):
        self.source.write_text("First Street\n" * 26, encoding="utf-8")
        original = self.source.read_bytes()
        code, report = self.run_search("--follow", self.source.name, "--term", "First", "--term", "other", "--limit", "1")
        self.assertEqual(0, code)
        self.assertEqual(26, report["attempts"][0]["matching_lines"])
        self.assertEqual(25, len(report["attempts"][0]["matches"]))
        self.assertEqual(original, self.source.read_bytes())
