"""Prepare a small, reviewed GEDCOM 5.5.1 file. The reader runs this, not an assistant.

Python 3.10+, standard library only. It makes no internet requests.
  preview SELECTION         show the draft, save nothing
  write SELECTION FILE      show the draft again, ask, then save a new file
  compare SELECTION FILE    check that a saved file still matches its selection
"""
import argparse
import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import unicodedata

VERSION = "10.6.0"
NOTICE = "This is a draft for human verification before use."
MAX_INPUT = 500_000
LIMITS = {"name": 52, "title": 150, "page": 100, "next": 130, "line": 240}
MONTHS = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()
RECENT_YEARS = 110
CANNOT_CARRY = ("Deaths, marriages, burials, places, residences, approximate dates, and general "
                "notes\nstay in your research record. This file cannot carry them.")
PLACEHOLDERS = {"unknown", "unk", "unnamed", "not known", "no name", "nn", "n n", "lnu", "l n u",
                "fnu", "f n u"}
RESERVED = re.compile(r"(?i)\s*(?:con|prn|aux|nul|conin\$|conout\$|com[0-9¹²³]|lpt[0-9¹²³])\s*(?:\..*)?")

DNA = (r"\b(?:gedmatch|ancestry ?dna|23 ?and ?me|ftdna|family ?tree ?dna|my ?heritage ?dna|haplogroups?|haplotypes?|"
       r"centimorgans?|(?:x|y|mt|at)? ?dna|autosomal|chromosomes?|snps?\d*|rs\d{4,})\b|\bd\.n\.a\b|"
       r"\b(?:shared match(?:es)?|match list)\b")
# "Kit" is also a given name, so a bare year after it is not a kit number. A number sign or "no." always makes one.
YEAR = r"(?:1\d{3}|20[0-2]\d)s?\b"
JOIN = r"[\s:_=(\[{\u2013\u2014-]*"
LOOSE = r"[\s:_=(\[{\"'.;|*/\u2013\u2014\u2018\u2019\u201c\u201d-]*"
K = r"\bkits?" + JOIN
ARCH = r"(?:fhl|dgs|gs|lds|mss?|rg)"
KIT = (K + r"(?:id|number)\b|" +
       K + r"(?:no\.|#|n\xb0)[\s:#_=(\[{\u2013\u2014-]*(?:[a-z]{1,3}[\s:_=(\[{\u2013\u2014-]*|[a-z]{4,6}[_\u2013\u2014-]?)?\d|" +
       K + r"no(?![a-z])[\s:#_=(\[{\u2013\u2014-]*(?:[a-z]{0,6}[_\u2013\u2014-]?\d|[a-z]{1,2}[\s\u2013\u2014-]+(?!" + YEAR + r")\d)|" +
       K + r"(?!(?:ca?|[bdm]|[a-z]{3})?[\u2013\u2014-]?" + YEAR + r"|" + ARCH + r"[\u2013\u2014-])[a-z]{0,3}[\u2013\u2014-]?\d{3,}[a-z]{0,3}\b|" +
       K + r"[a-z][\s_\u2013\u2014-]+(?!" + YEAR + r")\d{4}\b|" +
       r"\bkits?" + LOOSE + r"(?!" + ARCH + r"\b|s\s+(?:1[5-9]|20)\d\d[01]\d[0-3]\d\b)[a-z]{0,3}[\s._\u2013\u2014-]*\d{5,}|" +
       r"\bkits?\s*,\s*(?:(?:#|no\.?|id)[\s#(\[]*[a-z]{0,6}[\s_\u2013\u2014-]*\d{5,}|(?!(?:1[5-9]|20)\d\d[01]\d[0-3]\d\b|" + ARCH + r"\b)(?:[a-z]{1,3}[\s_\u2013\u2014-]?)?\d{6,})")
# The same mark with other punctuation around the letter or number. Checked with accented letters made plain.
MARKED = (r"\bkits?(?:\s*[(/]s\b\)?|[\W_]+(?:codes?|refs|references|match(?:es)?|compared)\b|['\u2019]s[\W_]+ids?\b|\s*:(?=\s*[a-z]{4,6}\d{5,}))[\W_]*(?:[a-z][\W_]*){0,6}(?:\d[\W_]?){4,}|"
          # A letter and six or seven digits is the usual form of a kit number.
          r"\bkits?\b[^\d,;]{0,40}(?<![a-z\d])(?!ms)[a-z]{1,2}-?\d{6,7}\b|"
          r"\bkits?(?:['\u2019]s[\W_]*(?:ids?|i\.d|no|nos|num|nr|numbers?|n\xb0|#|code|ref)|[^\w,]*ref)(?![a-z])[\W_]*(?:[a-z][\W_]*){0,3}(?:\d[\W_]?){5,}|"
          r"\bkits?[\W_]*(?:(?:ids|numbers|nos|n\.o|i\.d|num|nr|code)\b|no\b(?:\s+\.|\s*[,;/=\u2010-\u2015\u2018-\u201d\x22\x27-]))[\W_]*(?:[a-z][\W_]*){0,6}\d|"
          r"\bkits?(?:[\W_]*#|[\W_]*no\b(?=\s*(?:[:#(\[]|(?!(?:by|in)\s+\d{4}\b)[a-z](?:[\W_]*[a-z]){0,2}[\W_]*\d|"
          r"[a-z](?:[\W_]*[a-z]){3,5}[\W_]*\d{5,}))|(?:[^\w,]|_)*(?:no\.|n\xb0|number\b)|[\W_]*id\b|"
          r"[\W_]*,[\W_]*(?:no\.|no\b(?=\s*[:#\d])|n\xb0|number\b)"
          # "Kit, No. 4 of 7," "No. 4 in the bundle," and "No. 4 Mill Lane" are ordinary references.
          r"(?!\s*(?:\d{1,3}\s+(?:of\s+\d+\b(?!\s+kits?\b)|in\s+(?:the\s+)?(?:bundle|box|series|folder|volume|book)\b)|"
          r"\d{1,5}\s+(?:(?:[a-z.'\u2019-]+|\d+(?:st|nd|rd|th))\s+){1,3}(?:street|road|avenue|lane|drive|boulevard|court|way|blvd|st|rd|ave|ln|dr|ct)\b)))"
          r"[\W_]*(?:[a-z][\W_]*){0,6}\d|\bkits?[\W_]+[a-z][\])]\s*\d{5,}|"
          # A number of matches or testers says what the kit is.
          r"\bkits?\b.*\d\s+(?:(?:total|people|persons|individuals|close|closer|distant|new|shared|high|strong|possible|likely|top|genetic|autosomal|dna)\s+){0,3}(?:matches(?!\s+the\b)|tested|testers?)\b")
# An address has a path, a port, or three parts. "FamilySearch.org" and "nationalarchives.gov.uk" alone name a publisher.
SITE = r"(?:com|org|net|gov|edu|info|io|us|uk|ca|au|nz|ie|de|fr|nl|eu|invalid|example)"
# "No.", "pt." and "ch." are also printed abbreviations, so a number after one of those is not enough.
MORE = r"(?:se|dk|fi|is|es|it|pl|cz|at|be|lu|hu|gr|il|in|jp|za|br|mx|ar|cl|family|museum|online|app|site|wiki|scot|wales|quebec)"
ABBR = (r"(?:vol|bk|pt|ch|fol|no|pp?|pg|sec|ser|lib|ed|st|ste|mt|ft|co|twp|par|dist|rev|dr|mrs?|capt|col|sgt|hon|"
        r"lt|lieut|maj|gen|fhl|soc|mass|bapt|wm|jas|thos|chas|edw|geo|jno|robt|benj|saml|so)s?\.")
START = r"(?<![\w.-])"
# "Reg.No:80" and "Vol.II.pt:443" are printed references, not ports.
PRINTED = r"(?!(?:(?:reg|(?:fhl\.)?film|cert|entry)\.no|(?:vol|bk)\.(?:[ivxlcdm]+|\d+)\.(?:no|pt|ch)):\d+(?![\w/?#]))"
TWO = r"[a-z0-9-]+\.(?:co|com|org|net|gov|govt|gob|gouv|go|gc|ac|edu)\.[a-z]{2}\b"
HOST = r"(?:[a-z0-9-]+\.)*[a-z0-9-]{2,}\.[a-z]{2,}"
WEB = (r"\b(?:[a-z0-9-]+\.)+" + SITE + r"(?::\d+\b|[/?#])|" +
       START + r"(?:[a-z0-9-]+\.)+(?:" + MORE + r"(?::\d{1,5}\b|[/?]|#[a-z])|co(?::\d{1,5}\b|[/?#])|(?:no|pt|ch)(?:(?::\d{1,5})?[/?]|#)[a-z])|" +
       START + PRINTED + r"(?:[a-z0-9-]+\.)+(?:no|pt|ch|co)(?::\d{1,5}\b|/\d[^/\s]*/(?=\S*[a-z])\S|/\d{5,}\b)|" +
       START + r"(?:[a-z0-9-]+\.)+[a-z0-9-]{2,}\.(?:co|com|org|net|gov|gob|ac|edu)\.(?:uk|jp|za|br|mx|au|nz|kr|tr|th)\b|" +
       START + r"(?:[a-z0-9-]+\.)+[a-z]{2,}:\d{1,5}/(?=\S*[a-z])[^/\s]+/\S|" +
       START + r"[agt]\.(?:co|me)/\S|" +
       START + r"(?!" + ABBR + r"[^.\s/]+/)" + HOST + r"/|" +
       START + PRINTED + r"(?!" + ABBR + r")" + HOST + r"(?::(?:80|443|\d{4,5})\b|:\d{1,5}/[a-z]|\?\w|#[a-z])|"
       r"\b(?!" + TWO + r"|" + ABBR + r"[a-z-]+\.[a-z]{2}\b(?![/:?#]|\." + SITE + r"\b))(?:[a-z0-9-]+\.)+[a-z0-9-]{2,}\." + SITE + r"\b|" +
       START + r"(?!" + ABBR + r"|" + TWO + r")(?:m|[a-z0-9-]{2,})\.(?:[a-z0-9-]{2,}\.)+[a-z]{2,}\b")
PUBLISHER = (START + PRINTED + r"(?!" + ABBR + r")(?:[a-z0-9-]+\.)*[a-z0-9-]{2,}\.(?:" + SITE +
             r"|no|pt|ch|co|" + MORE + r")\b")
KIND = r"\.(?:ged|gedcom|ftmb?|rmtree|rmgc|json|csv|rtf|pdf|jpe?g|png|heic|webp|tiff?|txt|docx?|xlsx?|html?|zip)\b"
PLACE = (r"\\|(?:^|[\s\"'(\[,;:=])(?:[a-z]:/|[a-z]:[^/\s:\"<>|?*]*" + KIND + r"|~/|//\S|\.{1,2}/\S|(?:\$(?:home|env:\w+)|%\w+%)/|/[^\s/]+/\S|"
         r"/[^\s/]+/.*" + KIND + r"|(?:[a-z]:(?=\S)|/(?!/))[^/:\"<>|?*]*" + KIND + r")|\bfile:/|\S/[^/:\"<>|?*]*" + KIND)
MATCH = r"(?=.*\d\s*cms?\b)(?=.*\b(?:match(?:es)?|shared|segments?)\b)"
# Clear cases stop the draft. Doubtful wording is shown to the reader, who decides.
REFUSE = (
    (r"://|\bwww\.|\b(?:https?|ftp|mailto):|\bdata:(?:;[a-z0-9_.-]+=[^;,\s]+)*(?:;base64)?,(?=\s*\S)|\bdata:(?:text|image|audio|video|font|application|message|model|multipart)/[^,\s]*,|\S@\S", "contains a web or email address. Keep it in your research notes"),
    (r"[@<>\\]", "contains a character this file cannot hold (@ < > \\). Use square brackets for a note such as [torn]"),
    (DNA, "looks like DNA kit or match data. Leave DNA data out of this file"),
)
REFUSE_AS_TYPED = (
    (KIT + "|" + MATCH, "looks like DNA kit or match data. Leave DNA data out of this file"),
    (WEB, "contains a web or email address. Keep it in your research notes. If this is only an abbreviation, "
          "put a space after its period"),
    (PLACE, "contains a file location. Keep it in your research notes"),
)
WARN = (
    (r"\b(?:address|phone|telephone|username|email)\b", "mentions contact details"),
    (r"\b\d{3}[ -]\d{3}[ -]\d{4}\b", "has a number shaped like a phone number"),
    (r"\b\d{3}-\d{2}-\d{4}\b", "has a number shaped like a Social Security number"),
    (r"\b[\w-]+\.[a-z]{2,}/\S", "may hold a web address"),
    (PUBLISHER, "names a website. Keep only the name of the site, not an address"),
    (r"\b\d+[a-z]? (?:[\w'.-]+ ){1,3}(?:street|road|avenue|lane|boulevard|blvd|drive)\b", "may hold a street address"),
    (r"\b(?:testers?\d*|matches|segments?|genetic|kit|k-?id|chr ?\d{1,2}|rs\d{1,3})\b", "uses a word that sometimes describes DNA results"),
)


class Stop(ValueError):
    """A problem the reader can fix. Messages name a position and field, never a value."""


def need(ok, message):
    if not ok:
        raise Stop(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def unique(pairs):
    need(len(pairs) == len(dict(pairs)), "The selection repeats a field name. Remove the duplicate.")
    return dict(pairs)


def fields(row, where, required, optional=()):
    need(type(row) is dict, f"{where} should be a group of fields in braces.")
    missing = [k for k in required if k not in row]
    need(not missing, f"{where} is missing {', '.join(missing)}.")
    need(set(row) <= set(required) | set(optional),
         f"{where} has a field this tool does not use. Allowed: {', '.join([*required, *optional])}.")


def plain(value, where, limit):
    need(type(value) is str and value, f"{where} is empty or is not text.")
    need(value == value.strip(), f"{where} starts or ends with a space.")
    need(len(value.encode("utf-8", "surrogatepass")) <= limit,
         f"{where} is too long (limit {limit} bytes). Do not shorten it if that changes the meaning.")
    need(not any(unicodedata.category(c)[0] == "C" or c in "\u2028\u2029\ufffd" for c in value),
         f"{where} contains a line break, a hidden character, or damaged text. Check the original.")
    return value


def screening_copy(text):
    """Fold look-alike characters and every kind of digit, and the Turkish i, for the rules only. The citation itself never changes."""
    return "".join(str(unicodedata.decimal(ch, ch)) for ch in re.sub("[İı]", "i", unicodedata.normalize("NFKC", text)))


def web_shape(text):
    """Treat an accented letter as a plain one, for the web rules only. The citation itself never changes."""
    return "".join("x" if not ch.isascii() and ch.isalnum() else ch for ch in text)


def screened(value, where, limit, warnings):
    """Check free text. Returns it unchanged."""
    plain(value, where, limit)
    text = screening_copy(value)
    shape = web_shape(text)
    folded = " ".join(re.sub(r"[\W_]+", " ", text).casefold().split())
    for pattern, reason in REFUSE:
        need(not re.search(pattern, text, re.I) and not re.search(pattern, folded), f"{where} {reason}.")
    need(not re.search(MARKED, shape, re.I), f"{where} looks like DNA kit or match data. Leave DNA data out of this file.")
    for pattern, reason in REFUSE_AS_TYPED:
        need(not re.search(pattern, shape if pattern == WEB else text, re.I), f"{where} {reason}.")
    need(not re.search(r"\d\s*cMs?\b", text), f"{where} looks like DNA kit or match data. Leave DNA data out of this file.")
    for pattern, reason in WARN:
        if re.search(pattern, shape if pattern == PUBLISHER else text, re.I):
            warnings.append(f"{where} {reason}. Keep it only if it belongs in the citation.")
    return value


def name_part(value, where):
    if value is None:
        return None
    plain(value, where, LIMITS["name"])
    text = unicodedata.normalize("NFKC", value)
    bare = " ".join(re.sub(r"[^\w]+", " ", text).casefold().split())
    need(bare not in PLACEHOLDERS,
         f"{where} is a placeholder word. Write null, without quotation marks, when the name is not known.")
    need(any(c.isalpha() for c in text)
         and all(c.isalpha() or unicodedata.category(c)[0] == "M" or c in " .-'’ʼ·" for c in text),
         f"{where} accepts letters, accents, spaces, periods, hyphens, and apostrophes. "
         "Keep a doubtful reading in your notes.")
    return value


def read_date(value, where, warnings, today):
    need(type(value) is str and re.fullmatch(r"[1-9][0-9]{3}(?:-[0-9]{2}(?:-[0-9]{2})?)?", value),
         f"{where} should be a year, a year and month (1842-03), or a full date (1842-03-09), in quotation marks. "
         "Keep an approximate date in your notes.")
    parts = [int(x) for x in value.split("-")]
    try:
        first = datetime.date(*(parts + [1, 1])[:3])
    except ValueError:
        raise Stop(f"{where} is not a real calendar date.") from None
    need(first <= today, f"{where} is in the future.")
    if parts[0] >= today.year - RECENT_YEARS:
        warnings.append(f"{where} falls within the last {RECENT_YEARS} years. "
                        "Confirm that a record documents this person's death.")
    if len(parts) > 1 and parts[0] < 1753:
        warnings.append(f"{where} is before 1753. This file treats it as a Gregorian date. "
                        "Check which calendar the record used.")
    if len(parts) == 1:
        return value
    return " ".join(([str(parts[2])] if len(parts) == 3 else []) + [MONTHS[parts[1] - 1], str(parts[0])])


def disagree(a, b):
    """1842 and 1842-03 can both be right. 1842 and 1843 cannot."""
    return a != b and not a.startswith(b + "-") and not b.startswith(a + "-")


def source(value, where, warnings):
    fields(value, where, ("title", "page"))
    return (screened(value["title"], f"{where} title", LIMITS["title"], warnings),
            screened(value["page"], f"{where} page", LIMITS["page"], warnings))


def local_id(value, where):
    need(type(value) is str and re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{0,25}", value),
         f"{where} should start with a letter and use up to 26 plain letters, digits, hyphens, or underscores.")
    return value


def full_name(person):
    return " ".join(x for x in (person["given"] or "[given name not known]",
                                person["surname"] or "[surname not known]"))


def check_people(rows, warnings, today):
    need(type(rows) is list and 1 <= len(rows) <= 100, "List between 1 and 100 people.")
    people = {}
    for n, row in enumerate(rows, 1):
        where = f"Person {n}"
        need(type(row) is dict and "status" in row, f"{where} needs a status.")
        need(row["status"] in ("deceased", "living", "unknown"),
             f"{where} status should be deceased, living, or unknown.")
        if row["status"] != "deceased":
            need(set(row) == {"id", "status"},
                 f"{where} is not confirmed deceased. Keep only id and status, and remove every other field.")
            person = None
        else:
            fields(row, where, ("id", "status", "given", "surname", "source"), ("birth", "conflict", "candidate"))
            person = dict(given=name_part(row["given"], f"{where} given name"),
                          surname=name_part(row["surname"], f"{where} surname"),
                          source=source(row["source"], f"{where} source", warnings),
                          candidate=row.get("candidate", False), birth=None, conflict=[])
            need(person["given"] or person["surname"], f"{where} has no name. Keep this entry in your notes.")
            need(type(person["candidate"]) is bool, f"{where} candidate should be true or false.")
            need(not ("birth" in row and "conflict" in row),
                 f"{where} has both birth and conflict. Choose one. Use conflict while the readings disagree.")
            if "birth" in row:
                fields(row["birth"], f"{where} birth", ("date", "source"))
                person["birth"] = (read_date(row["birth"]["date"], f"{where} birth date", warnings, today),
                                   source(row["birth"]["source"], f"{where} birth source", warnings))
            if "conflict" in row:
                readings = row["conflict"]
                need(type(readings) is list and 2 <= len(readings) <= 8,
                     f"{where} conflict needs two to eight readings.")
                for m, item in enumerate(readings, 1):
                    fields(item, f"{where} reading {m}", ("date", "source"))
                    person["conflict"].append(
                        (read_date(item["date"], f"{where} reading {m} date", warnings, today),
                         source(item["source"], f"{where} reading {m} source", warnings)))
                dates = [item["date"] for item in readings]
                need(len(set(dates)) > 1, f"{where} conflict needs at least two different dates.")
                need(any(disagree(a, b) for a in dates for b in dates),
                     f"{where} has dates that agree but give different detail, such as 1842 and 1842-03. "
                     "That is not a conflict. Keep every reading in your notes and choose the detail the records support.")
        ident = local_id(row.get("id"), f"{where} id")
        need(ident not in people, f"{where} repeats an id used earlier.")
        people[ident] = person
    need(any(people.values()), "No one in this selection is confirmed deceased. There is nothing to export.")
    return people


def check_families(rows, people, warnings):
    need(type(rows) is list and len(rows) <= 100, "List at most 100 families.")
    families, pairs, edges = [], set(), {k: set() for k in people}
    for n, row in enumerate(rows, 1):
        where = f"Family {n}"
        fields(row, where, ("children", "source"), ("wife", "husb", "inference"))
        parents = {role: local_id(row[role], f"{where} {role}") for role in ("husb", "wife") if role in row}
        need(parents, f"{where} needs a wife, a husb, or both.")
        need(type(row["children"]) is list and row["children"], f"{where} needs at least one child.")
        children = [local_id(c, f"{where} child {i}") for i, c in enumerate(row["children"], 1)]
        members = [*parents.values(), *children]
        need(all(m in people for m in members), f"{where} names an id that is not in the people list.")
        need(len(set(members)) == len(members), f"{where} uses the same person twice.")
        need(not any(people[m] and people[m]["candidate"] for m in members),
             f"{where} links an unresolved candidate. Settle the identity first or remove the link.")
        for p in parents.values():
            for c in children:
                need((p, c) not in pairs, f"{where} repeats a parent and child link.")
                pairs.add((p, c))
                edges[p].add(c)
        cited = source(row["source"], f"{where} source", warnings)
        inference = None
        if "inference" in row:
            fields(row["inference"], f"{where} inference", ("confidence", "next"))
            need(row["inference"]["confidence"] in ("Possible", "Probable"),
                 f"{where} inference confidence should be Possible or Probable.")
            inference = (row["inference"]["confidence"],
                         screened(row["inference"]["next"], f"{where} inference next", LIMITS["next"], warnings))
        families.append(dict(parents=parents, children=children, source=cited, inference=inference))
    waiting = {k: 0 for k in people}
    for targets in edges.values():
        for t in targets:
            waiting[t] += 1
    queue = [k for k, count in waiting.items() if not count]
    for k in queue:
        for t in edges[k]:
            waiting[t] -= 1
            if not waiting[t]:
                queue.append(t)
    need(len(queue) == len(people), "The family links form a loop. Someone is listed as their own ancestor.")
    return families


def build(data, today=None):
    """Return the document as text and a description for the review screen."""
    today = today or datetime.date.today()
    warnings = []
    fields(data, "The selection", ("view", "people", "families"))
    need(data["view"] in ("group", "people"), "view should be group or people.")
    people = check_people(data["people"], warnings, today)
    families = check_families(data["families"], people, warnings)
    kept = {k: f"@I{i}@" for i, k in enumerate((k for k, p in people.items() if p), 1)}
    shown = [f for f in families if data["view"] == "group"
             and all(m in kept for m in [*f["parents"].values(), *f["children"]])]
    roles = {}
    for n, f in enumerate(families, 1):
        for role, p in f["parents"].items() if f in shown else ():
            need(roles.setdefault(p, role) == role,
                 f"Family {n} makes someone a husb who is a wife in another family, or the reverse. Other programs read "
                 "these roles as male and female. Check the records, or use the people view.")
    titles = {}

    def cite(level, item):
        ref = titles.setdefault(item[0], f"@S{len(titles) + 1}@")
        return [f"{level} SOUR {ref}", f"{level + 1} PAGE {item[1]}"]

    links = {k: [] for k in kept}
    for i, f in enumerate(shown, 1):
        f["ref"] = f"@F{i}@"
        for p in f["parents"].values():
            links[p].append(f"1 FAMS {f['ref']}")
        for c in f["children"]:
            links[c].append(f"1 FAMC {f['ref']}")
    out = ["0 HEAD", "1 SOUR GRACIE", f"2 VERS {VERSION}", "2 NAME GRAcie", "1 SUBM @U1@", "1 GEDC",
           "2 VERS 5.5.1", "2 FORM LINEAGE-LINKED", "1 CHAR UTF-8", f"1 NOTE {NOTICE}",
           "0 @U1@ SUBM", "1 NAME Private researcher"]
    for k, ref in kept.items():
        p = people[k]
        name = " ".join(x for x in (p["given"], f"/{p['surname']}/" if p["surname"] else None) if x)
        out += [f"0 {ref} INDI", f"1 NAME {name}", *cite(2, p["source"])]
        if p["birth"]:
            out += ["1 BIRT", f"2 DATE {p['birth'][0]}", *cite(2, p["birth"][1])]
        out += sorted(links[k])
        if p["candidate"]:
            out.append("1 NOTE Unresolved candidate. No family link assigned.")
        for date, (title, page) in p["conflict"]:
            # 5.5.1 allows no source beneath an inline note, so the citation is part of its text.
            out += [f"1 NOTE Disputed birth reading {date}. No date chosen.",
                    f"2 CONT Source: {title}", f"2 CONT Place in source: {page}"]
    for f in shown:
        out += [f"0 {f['ref']} FAM", *(f"1 {role.upper()} {kept[p]}" for role, p in f["parents"].items()),
                *(f"1 CHIL {kept[c]}" for c in f["children"]),
                "1 NOTE Recorded or proposed family roles. This file establishes neither marriage nor biological parentage."]
        if f["inference"]:
            out.append(f"1 NOTE Inferred link. {f['inference'][0]}. To strengthen it, {f['inference'][1]}")
        out += cite(1, f["source"])
    for title, ref in titles.items():
        out += [f"0 {ref} SOUR", f"1 TITL {title}"]
    out.append("0 TRLR")
    need(all(len(x.encode("utf-8")) <= LIMITS["line"] for x in out), "A line is too long for this file.")
    similar = {}
    for title in titles:
        similar.setdefault(" ".join(title.casefold().split()), []).append(title)
    if any(len(v) > 1 for v in similar.values()):
        warnings.append("Two source titles differ only in capitals or spacing. They will become separate sources.")
    info = dict(version=VERSION, view=data["view"], people=len(kept), families=len(shown), sources=len(titles),
                left_out_people=len(people) - len(kept), left_out_families=len(families) - len(shown),
                warnings=warnings)
    return "\r\n".join(out) + "\r\n", info, describe(people, kept, shown, info)


def describe(people, kept, shown, info):
    """The plain-language review screen."""
    lines = ["REVIEW THIS DRAFT", "Nothing has been saved.", "", CANNOT_CARRY, "",
             f"People in the file: {info['people']}"]
    for k, ref in kept.items():
        p = people[k]
        lines += [f"  {ref}  {full_name(p)}", f"        {p['source'][0]}. {p['source'][1]}"]
        if p["birth"]:
            lines += [f"        Born {p['birth'][0]}", f"        {p['birth'][1][0]}. {p['birth'][1][1]}"]
        if p["conflict"]:
            lines.append("        Birth left out. " + ("These readings disagree." if len(p["conflict"]) == 2
                                                       else "At least two of these readings disagree."))
            lines += [f"          {d}: {t}. {pg}" for d, (t, pg) in p["conflict"]]
        if p["candidate"]:
            lines.append("        Identity unresolved. Not linked to any family.")
    lines += ["", f"Families in the file: {info['families']}"]
    for f in shown:
        who = [f"{'wife' if r == 'wife' else 'husband'} {full_name(people[p])} ({kept[p]})" for r, p in f["parents"].items()]
        who += [f"child {full_name(people[c])} ({kept[c]})" for c in f["children"]]
        lines += [f"  {f['ref']}  " + ", ".join(who), f"        {f['source'][0]}. {f['source'][1]}"]
        if f["inference"]:
            lines.append(f"        Inferred, {f['inference'][0]}. To strengthen it, {f['inference'][1]}")
    if shown:
        lines += ["        Other programs may assume sex, a marriage, or a biological tie. The file states none.",
                  "        Use the people view if that could mislead."]
    lines += ["", "Left out of the file",
              f"  People not confirmed deceased: {info['left_out_people']}",
              f"  Families: {info['left_out_families']}"
              + (" (the people view leaves out every family)" if info["view"] == "people" and info["left_out_families"]
                 else " (each includes someone left out)" if info["left_out_families"] else ""),
              "", "What another program may lose",
              "  Notes, including disputed dates and cautions about roles. Page details in citations."]
    if info["warnings"]:
        lines += ["", "PLEASE CHECK", *(f"  - {w}" for w in info["warnings"])]
    return "\n".join(lines)


def drive_type(root):
    """Windows says 4 for a drive that lives on another computer."""
    import ctypes
    return ctypes.windll.kernel32.GetDriveTypeW(root)


def check_links(path):
    """Look at each folder on the way without following it. A link could lead to another computer."""
    last = Path(os.path.abspath(path))
    for part in (*reversed(last.parents), last):
        try:
            tag = getattr(os.lstat(part), "st_reparse_tag", 0)
        except FileNotFoundError:
            return
        except OSError:
            raise Stop("That location could not be checked. Choose an ordinary folder on this computer.") from None
        if tag & 0x20000000:    # Windows marks links and junctions this way, but not files kept in step by a cloud service
            raise Stop("That location goes through a link to another folder. Choose the real folder on this computer.")


def check_location(path):
    """Look at the name before the system opens anything."""
    for p in (str(path), os.path.abspath(path)):
        need(not p.startswith(("\\\\", "//")), "Choose a file on this computer, not on a network or shared folder.")
    need(not RESERVED.fullmatch(path.name), "Choose an ordinary filename.")
    if os.name == "nt":
        for follow in (os.path.abspath, os.path.realpath):    # the drive first, then the links, then the result
            if follow is os.path.realpath:
                check_links(path)
            p = follow(path)
            need(not p.startswith("\\\\") and drive_type(os.path.splitdrive(p)[0] + "\\") != 4,
                 "Choose a file on this computer, not on a network drive.")


def load(path):
    check_location(path)
    need(path.is_file(), "Choose an existing selection file.")
    with path.open("rb") as f:
        raw = f.read(MAX_INPUT + 1)
    need(len(raw) <= MAX_INPUT, "The selection file is larger than 500,000 bytes.")
    return raw


def prepare(raw, today=None):
    try:
        data = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique)
    except Stop:
        raise
    except (ValueError, RecursionError) as e:
        line = f" near line {e.lineno}" if isinstance(e, json.JSONDecodeError) else ""
        raise Stop(f"The selection is not readable JSON text{line}. Compare it with examples/family.json.") from None
    if type(data) is dict and "practice" in data:
        raise Stop("This file uses the practice format. Open it with family_file.py, or start from examples/family.json.")
    return build(data, today)


def check_target(path):
    need(path.suffix.lower() == ".ged", "Choose a new filename ending in .ged.")
    need(":" not in path.name, "Choose an ordinary filename.")
    check_location(path)
    need(path.parent.is_dir(), "Choose a folder that already exists.")
    need(not path.exists() and not path.is_symlink(), "That file already exists. Nothing was changed.")
    need(Path(__file__).resolve().parents[1] not in path.resolve().parents,
         "Choose a private folder outside the GRAcie folder.")


def screen(text, info, review):
    bar = "-" * 60
    return "\n".join([review, "", bar, "THE COMPLETE FILE", bar, text.replace("\r\n", "\n").rstrip("\n"), bar])


def write(selection, target):
    raw = load(selection)
    text, info, review = prepare(raw)
    check_target(target)
    need(sys.stdin.isatty() and sys.stdout.isatty(),
         "Saving needs a person at an interactive terminal. Nothing saved.")
    print(screen(text, info, review))
    body = text.encode("utf-8")
    code = "WRITE " + sha(sha(raw).encode() + sha(body).encode() + VERSION.encode())[:8]
    print("\nCheck every name, link, and citation against the records. Check permission and purpose.")
    answer = input(f"To save this exact draft, type {code}. To cancel, press Enter. ")
    need(answer.strip() == code, "Cancelled. Nothing saved.")
    need(load(selection) == raw, "The selection changed while you were reading. Nothing saved. Start again.")
    check_target(target)
    try:
        with target.open("xb") as f:
            f.write(body)
            f.flush()
            os.fsync(f.fileno())
        good = target.read_bytes() == body
    except FileExistsError:
        raise Stop("That file already exists. Nothing was changed.") from None
    except OSError:
        raise Stop("Saving failed. If a file appeared, it is incomplete. Do not use it.") from None
    need(good, "The saved file does not match the draft. Do not use it.")
    print("Saved. Check it in a new, empty practice tree that does not sync. Never merge it into your main tree.")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    actions = parser.add_subparsers(dest="action", required=True)
    for name in ("preview", "write", "compare"):
        sub = actions.add_parser(name)
        sub.add_argument("selection", type=Path)
        if name == "preview":
            sub.add_argument("--json", action="store_true", help="machine-readable output for tests")
        else:
            sub.add_argument("file", type=Path)
    args = parser.parse_args(argv)
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="backslashreplace")
    try:
        if args.action == "write":
            write(args.selection, args.file)
            return 0
        text, info, review = prepare(load(args.selection))
        if args.action == "preview":
            print(json.dumps(dict(info, document=text), ensure_ascii=False, indent=2) if args.json
                  else screen(text, info, review))
            return 0
        check_location(args.file)
        need(args.file.is_file(), "Choose an existing .ged file to compare.")
        body = text.encode("utf-8")
        if args.file.stat().st_size == len(body) and args.file.read_bytes() == body:
            print("This selection produces exactly the saved file. That does not check the facts, your notes, the people "
                  "left out, or anyone's permission.")
            return 0
        print("The file does not match this selection. It was changed, or the selection was.")
        return 1
    except Stop as e:
        print(f"Stopped. {e}", file=sys.stderr)
    except (OSError, EOFError, KeyboardInterrupt):
        print("Stopped. Check the file location and permissions. Do not use a partly written file.", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
