"""Find evidence in a bounded set of linked case records or check ledger quotations."""

import argparse
import hashlib
import json
import re
from collections import deque
from pathlib import Path, PureWindowsPath
from urllib.parse import unquote


def unique_fields(pairs):
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError("duplicate ledger field")
    return fields


def case_file(root, name):
    if not isinstance(name, str) or not name or "\x00" in name:
        raise ValueError("invalid case-relative path")
    # Use the same case-relative path rules on every supported platform.
    path = PureWindowsPath(name)
    if path.anchor or ".." in path.parts or any(
        ":" in part or part.endswith((" ", ".")) or PureWindowsPath(part).is_reserved()
        for part in path.parts
    ):
        raise ValueError("invalid case-relative path")
    resolved = root.joinpath(*path.parts).resolve(strict=True)
    if not resolved.is_relative_to(root) or not resolved.is_file():
        raise ValueError("path must be a regular file inside the case")
    return resolved


def read_source(path):
    data = path.read_bytes()
    text = data.decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")
    lines = text.split("\n")
    if lines[-1] == "":
        lines.pop()  # A final newline does not create a new source line.
    return hashlib.sha256(data).hexdigest(), lines


RECORD_RE = re.compile(
    r'\b[A-Za-z][A-Za-z0-9+.-]*://[^\s<>"]+'
    r'|\[[^]\n]*\]\((?P<link>[^)\n]+)\)|\x60(?P<code>[^\x60\n]+)\x60|"(?P<quoted>[^"\n]+)"'
    r'|(?<![\w./\\:@%~-])(?P<bare>[\w-]+(?:[./\\][\w-]+)*\.(?:md|txt))(?=$|[\s,;:!?.)\]])',
    re.IGNORECASE,
)


def record_references(line, parent):
    for match in RECORD_RE.finditer(line):
        if match.lastgroup is None:  # An external URL may contain a filename in its query.
            continue
        name = match[match.lastgroup]
        if match.lastgroup == "link":
            name = unquote(name.partition("#")[0].strip("<>"))
        relative = PureWindowsPath(name)
        if relative.anchor or ":" in name or ".." in relative.parts:
            continue
        if relative.suffix.lower() in {".md", ".txt"}:
            yield (parent / relative).as_posix()


def follow_records(case, start, terms, limit):
    """Open each discovered text record once and charge every attempt to the limit."""
    root = Path(case).resolve(strict=True)
    if not root.is_dir() or limit < 1 or not terms or not all(t.strip() for t in terms):
        raise ValueError("need a case directory, a positive lookup limit and nonempty search terms")
    leads = deque([{"source": start}])
    seen = {Path(PureWindowsPath(start).as_posix())}
    folded_terms = [term.casefold() for term in terms]
    attempts = []
    while leads and len(attempts) < limit:
        lead = leads.popleft()
        attempt = {**lead, "attempt": len(attempts) + 1}
        attempts.append(attempt)
        try:
            path = case_file(root, lead["source"])
            if path.suffix.lower() not in {".md", ".txt"}:
                raise ValueError("unsupported record type")
            digest, lines = read_source(path)
        except (OSError, ValueError, RuntimeError):
            attempt["status"] = "unavailable"
            continue
        attempt.update(status="opened", source_sha256=digest, matches=[], matching_lines=0)
        parent = PureWindowsPath(lead["source"]).parent
        for number, line in enumerate(lines, 1):
            locator = f"L{number}"
            folded_line = line.casefold()
            if any(term in folded_line for term in folded_terms):
                attempt["matching_lines"] += 1
                if len(attempt["matches"]) < 25:
                    attempt["matches"].append({"locator": locator, "quote": line})
            for name in record_references(line, parent):
                key = Path(name)
                if key not in seen:
                    seen.add(key)
                    leads.append({"source": name, "from": lead["source"], "locator": locator})
    return {"limit": limit, "terms": terms, "attempts": attempts, "unvisited": list(leads),
            "stop": "budget" if leads else "no more linked records", "max_excerpts_per_record": 25}


def check_entry(entry, root, ledger, cache, attempts, limit):
    if not isinstance(entry, dict) or not all(
        isinstance(entry.get(key), str) and entry[key].strip()
        for key in ("claim", "source", "locator", "quote")
    ):
        raise ValueError("entry needs a claim, source, locator and nonempty quote")
    match = re.fullmatch(r"L([1-9][0-9]*)(?:-L([1-9][0-9]*))?", entry["locator"])
    if not match:
        raise ValueError("invalid line locator")
    start, end = int(match[1]), int(match[2] or match[1])
    name = entry["source"]
    key = Path(PureWindowsPath(name).as_posix())
    if key not in cache:
        if len(attempts) >= limit:
            return None
        attempts.append(name)
        source = case_file(root, name)
        if source.suffix.lower() not in {".md", ".txt"} or source.samefile(ledger):
            raise ValueError("source must be a separate Markdown or text record")
        cache[key] = read_source(source)
    digest, lines = cache[key]
    if "source_sha256" in entry:
        expected = entry["source_sha256"]
        if not isinstance(expected, str) or not re.fullmatch("[0-9a-fA-F]{64}", expected):
            raise ValueError("invalid expected SHA-256")
        if expected.lower() != digest:
            raise ValueError("source SHA-256 mismatch")
    if end < start or end > len(lines):
        raise ValueError("line range outside source")
    if "\n".join(lines[start - 1:end]) != entry["quote"].replace("\r\n", "\n").replace("\r", "\n"):
        raise ValueError("quote mismatch")
    return digest


def verify(case, ledger_name, limit):
    root = Path(case).resolve(strict=True)
    ledger = case_file(root, ledger_name)
    document = json.loads(ledger.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_fields)
    question = document.get("question") if isinstance(document, dict) else None
    if not isinstance(question, str) or not question.strip():
        raise ValueError("ledger needs a research question")
    entries = document.get("entries")
    if not isinstance(entries, list) or not entries:
        raise ValueError("ledger needs at least one evidence entry")
    results = []
    cache = {}
    # Charge failed attempts too. Only successful reads can be reused.
    attempts = []
    for index, entry in enumerate(entries, 1):
        try:
            digest = check_entry(entry, root, ledger, cache, attempts, limit)
            if digest is None:
                results.append({"entry": index, "status": "unchecked", "reason": "budget exhausted"})
                continue
            results.append({"entry": index, "status": "matched", "source_sha256": digest})
        except (OSError, UnicodeError, RuntimeError):
            results.append({"entry": index, "status": "unavailable"})
        except ValueError as error:
            results.append({"entry": index, "status": "failed", "reason": str(error)})
    return results, attempts


def main():
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog=(
            "For local research, --follow starts at a record and follows relative filenames "
            "in plain text, backticks, double quotes or Markdown links. --term is a literal "
            "case-insensitive match. The report includes up to 25 matching lines per record, "
            "all attempted records and remaining leads. It never searches the network. "
            "The JSON ledger needs a question and an entries list. Each entry has a "
            "claim, source (a case-relative .txt or .md file), locator (L2 or L2-L4), "
            "and quote (the full cited lines). To check the same source revision on "
            "a later run, save the returned source_sha256 in its ledger entry. "
            "A match verifies quoted text. The researcher evaluates what it proves."
        ),
    )
    parser.add_argument("case", help="case directory")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("ledger", nargs="?", help="JSON ledger path relative to the case directory")
    mode.add_argument("--follow", metavar="START", help="start a local search at this relative .txt or .md file")
    parser.add_argument("--term", action="append", help="literal search term for --follow; repeat for variants")
    parser.add_argument("--limit", type=int, help="maximum attempt count for this search or ledger check")
    args = parser.parse_args()
    if args.follow is not None:
        if not args.term or args.limit is None:
            parser.error("--follow requires --term and an explicit --limit")
        try:
            report = follow_records(args.case, args.follow, args.term, args.limit)
        except (OSError, ValueError, RuntimeError):
            parser.error("expected a readable case directory, a positive --limit and nonempty --term")
        print(json.dumps(report))
        return 0 if any(a["status"] == "opened" for a in report["attempts"]) else 1
    if args.term or args.limit is None or args.limit < 1:
        parser.error("ledger checks require a positive --limit and no --term")
    try:
        results, attempts = verify(args.case, args.ledger, args.limit)
    except (OSError, ValueError, RuntimeError):
        print(json.dumps({"error": "Could not read a valid case-local evidence ledger."}))
        return 2
    matched = sum(row["status"] == "matched" for row in results)
    print(json.dumps({"quotes_matched": matched, "entries": results, "attempts": attempts}))
    return 0 if matched == len(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
