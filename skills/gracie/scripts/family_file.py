"""Inspect a GEDCOM 5.5.1 copy, or practice with a fictional family. Python 3.10+, standard library only."""
import argparse
from collections import Counter, defaultdict, deque
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import unicodedata

LIMIT = 4 * 1024 * 1024
PTR = r"@[^@\s\x00-\x1f]+@"
LINE = re.compile(r"([0-9]{1,2}) (?:(" + PTR + r") )?([A-Za-z0-9_]+)(?: (.*))?")
TYPE = {"FAMC":"FAM", "FAMS":"FAM", "HUSB":"INDI", "WIFE":"INDI", "CHIL":"INDI",
        "ALIA":"INDI", "ASSO":"INDI", "ANCI":"SUBM", "DESI":"SUBM",
        "SUBM":"SUBM", "SUBN":"SUBN", "REPO":"REPO", "NOTE":"NOTE", "SOUR":"SOUR", "OBJE":"OBJE"}
RESERVED = re.compile(r"(?i)\s*(?:con|prn|aux|nul|conin\$|conout\$|com[0-9¹²³]|lpt[0-9¹²³])\s*(?:\..*)?")
PLACEHOLDERS = {"unknown","unk","unnamed","notknown","noname","nn","lnu","fnu"}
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
ROLES = {"HUSB", "WIFE", "CHIL", "FAMC", "FAMS"}

class Stop(ValueError):
    pass

FIELDS = "Check the fields against the example. Nothing saved."

def require(condition, message=FIELDS):
    if not condition:
        raise Stop(message)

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
        require(not p.startswith(("\\\\", "//")), "Choose a file on this computer, not on a network or shared folder.")
    require(not RESERVED.fullmatch(path.name), "Choose an ordinary filename.")
    if os.name == "nt":
        for follow in (os.path.abspath, os.path.realpath):    # the drive first, then the links, then the result
            if follow is os.path.realpath:
                check_links(path)
            p = follow(path)
            require(not p.startswith("\\\\") and drive_type(os.path.splitdrive(p)[0] + "\\") != 4,
                 "Choose a file on this computer, not on a network drive.")

def load(path, limit=LIMIT):
    check_location(path)
    require(path.is_file(), "Select an existing local file.")
    with path.open("rb") as f:
        data = f.read(limit+1)
    require(0 < len(data) <= limit, "Empty or oversized file.")
    return data

def inspect(data):
    """Aggregate only, no input values or paths are returned."""
    require(0 < len(data) <= LIMIT, "Use a nonempty file of at most 4 MiB.")
    text = data.decode("utf-8-sig")
    require(not re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", text), "Unsupported control character.")
    text = text.replace("\r\n","\n").replace("\r","\n")
    lines = text.rstrip("\n").split("\n")
    require(text.count("\n")<=80000 and len(lines)<=80000 and lines[0]=="0 HEAD" and lines[-1]=="0 TRLR",
            "Expected HEAD, TRLR, and at most 80,000 lines.")
    ids, refs, links, seen = {}, [], set(), set()
    totals, issues = Counter(), Counter()
    header, spouses, children = defaultdict(list), defaultdict(set), defaultdict(set)
    roles, cited = set(), set()
    chain = []
    for n,line in enumerate(lines,1):
        require(len(line)<=4096, "Line exceeds the inspector limit.")
        m = LINE.fullmatch(line)
        require(m, f"Unreadable structure on line {n}.")
        level,x,tag,val = m.groups()
        tag,level = tag.upper(),int(level)
        require(level<=len(chain) and (not x or level==0), f"Unexpected level on line {n}.")
        chain[level:] = [tag]
        if not level:
            root, ident = tag,x
            require(tag not in ("HEAD","TRLR") or n in (1,len(lines)), "Repeated header or trailer.")
            totals[tag]+=1
            if x:
                if x in ids: issues["duplicate_record_id"]+=1
                ids[x]=tag
            elif tag in ("INDI","FAM","SOUR","SUBM","SUBN"): issues["missing_record_id"]+=1
            continue
        if root=="HEAD":
            header[tuple(chain[1:])].append(val)
        pointer = bool(val and re.fullmatch(PTR,val))
        if pointer:
            refs.append((val,TYPE.get(tag)))
        # Under an event, HUSB and WIFE are headings for an age and point nowhere.
        elif (tag in ROLES and (level==1 or val or tag not in ("HUSB","WIFE"))) or tag in ("SUBM","SUBN","ALIA","ASSO","ANCI","DESI") or (tag=="REPO" and val) or (val and val.startswith("@") and not val.startswith(("@@","@#"))):
            issues["malformed_pointer"]+=1
        if tag=="SOUR" and root in ("INDI","FAM") and (pointer or val):
            if ident: cited.add(ident)
            totals["citation_lines"]+=1
        if level!=1 or tag not in ROLES or not pointer or not ident:
            continue
        person = tag in ("FAMC","FAMS")
        if root!=("INDI" if person else "FAM"):
            issues["misplaced_role"]+=1
            continue
        if (ident,tag,val) in seen: issues["repeated_role"]+=1
        seen.add((ident,tag,val))
        if tag in ("HUSB","WIFE"):
            if (ident,tag) in roles: issues["multiple_same_spouse_role"]+=1
            if val in spouses[ident]: issues["duplicate_spouse"]+=1
            roles.add((ident,tag))
            spouses[ident].add(val)
        if tag=="CHIL": children[ident].add(val)
        i,f = (ident,val) if person else (val,ident)
        links.add((i,f,tag in ("CHIL","FAMC"),person))
    require(header["GEDC",]==[None] and header["GEDC","VERS"]==["5.5.1"] and
            header["GEDC","FORM"]==["LINEAGE-LINKED"] and
            header["CHAR",]==["UTF-8"], "Expected UTF-8, LINEAGE-LINKED GEDCOM 5.5.1.")
    require(totals["INDI"]+totals["FAM"]+totals["SOUR"]>0, "No recognizable people, families, or source records.")
    made_by=header["SOUR",]
    if len(made_by)!=1 or not (made_by[0] or "").strip() or len(header["SUBM",])!=1: issues["incomplete_header"]+=1
    if len(header["SUBN",])>1 or totals["SUBN"]>1: issues["repeated_submission"]+=1
    for ref,kind in refs:
        if ref not in ids: issues["missing_target"]+=1
        elif kind and ids[ref]!=kind: issues["wrong_target_type"]+=1
    for i,f,child,side in links:
        if (i,f,child,not side) not in links: issues["missing_return_link"]+=1
        if child and (i,f,False,side) in links: issues["child_and_spouse"]+=1
    # Use family nodes to keep traversal linear even on malformed, very large families.
    edges, degree = defaultdict(set), Counter()
    for f in children.keys() | spouses.keys():
        for i in spouses[f]: edges["I"+i].add("F"+f)
        for i in children[f]: edges["F"+f].add("I"+i)
    for node, targets in edges.items():
        degree[node]+=0
        for other in targets: degree[other]+=1
    q = deque(k for k in degree if degree[k]==0)
    while q:
        for dest in edges.get(q.popleft(),()):
            degree[dest]-=1
            if degree[dest]==0: q.append(dest)
    if any(degree.values()): issues["circular_family_path"]+=1
    return dict(people=totals["INDI"], families=totals["FAM"], sources=totals["SOUR"],
                citation_lines=totals["citation_lines"],
                people_without_source_lines=sum(k=="INDI" and i not in cited for i,k in ids.items()),
                families_without_source_lines=sum(k=="FAM" and i not in cited for i,k in ids.items()),
                flags=dict(sorted(issues.items())))

def unique(pairs):
    require(len(dict(pairs))==len(pairs), "Repeated input field.")
    return dict(pairs)

def screening_copy(text):
    """Fold look-alike characters and every kind of digit, and the Turkish i, for the rules only. The citation itself never changes."""
    return "".join(str(unicodedata.decimal(ch, ch)) for ch in re.sub("[İı]", "i", unicodedata.normalize("NFKC", text)))

def web_shape(text):
    """Treat an accented letter as a plain one, for the web rules only. The citation itself never changes."""
    return "".join("x" if not ch.isascii() and ch.isalnum() else ch for ch in text)

def check_text(value, name=False):
    limit=85 if name else 180
    require(type(value) is str and value, "Enter some text.")
    require(value==value.strip(), "Remove the space at the start or end.")
    require(len(value.encode("utf8","surrogatepass"))<=limit, f"Shorten it. The limit is {limit} bytes, about {limit} plain letters.")
    require(not any(unicodedata.category(ch)[0]=="C" or ch in "\u2028\u2029" for ch in value), "Remove hidden characters and line breaks.")
    text=screening_copy(value)
    folded=" ".join(re.sub(r"[\W_]+"," ",text).casefold().split())
    if name:
        require(folded.replace(" ","") not in PLACEHOLDERS, "Use an invented name, not a word such as Unknown.")
    else:
        require(not re.search(MARKED,web_shape(text),re.I) and not re.search(DNA+"|"+KIT+"|"+MATCH,text,re.I) and not re.search(DNA,folded) and not re.search(r"\d\s*cMs?\b",text),
                "It contains DNA kit or match data. Leave it out.")
        require(not re.search(r"://|\bwww\.|\b(?:https?|ftp|mailto):|\bdata:(?:;[a-z0-9_.-]+=[^;,\s]+)*(?:;base64)?,(?=\s*\S)|\bdata:(?:text|image|audio|video|font|application|message|model|multipart)/[^,\s]*,|\S@\S",text,re.I) and not re.search(WEB,web_shape(text),re.I),
                "It contains a web or email address. Leave it out. If this is only an abbreviation, put a space after its period.")
        require(not re.search(PLACE,text,re.I), "It contains a file location. Leave it out.")
    for ch in value:
        require(unicodedata.category(ch)[0] in ("L","M") or ch in " ’'-." or
                (not name and (ch.isdecimal() or ch in ",;#():[]&–—/")))
    require(any(ch.isalpha() for ch in value) or (not name and any(ch.isdecimal() for ch in value)))
    return value

def render(data):
    obj=json.loads(data.decode("utf-8-sig"),object_pairs_hook=unique)
    require(type(obj) is dict)
    require("view" not in obj, "This file uses the export format. Open it with exchange.py.")
    require(set(obj)=={"practice","people","families","sources"})
    require(obj["practice"] is True, "This tool now writes fictional practice only. "
            "For reviewed facts about real people, make a new selection for exchange.py. See references/gedcom-exchange.md.")
    people,families,sources=(obj[k] for k in ("people","families","sources"))
    require(type(people) is list and type(sources) is list)
    require(1<=len(sources)<=5 and 1<=len(people)<=5 and type(families) is list and len(families)<=2)
    used=set()
    def cite(lvl,k):
        require(type(k) is int and 1<=k<=len(sources))
        used.add(k)
        return [f"{lvl} SOUR @S{k}@",f"{lvl+1} PAGE "+sources[k-1]["page"]]
    for n,s in enumerate(sources,1):
        require(type(s) is dict and set(s)=={"title","page","checked"} and s["checked"] is True,
                f"Source {n} needs a title, a page, and checked set to true.")
        for field in ("title","page"):
            try: check_text(s[field])
            except Stop as e:
                why=str(e)
                if why==FIELDS: why="Use a short printed citation, with ordinary letters, numbers, and punctuation."
                raise Stop(f"Source {n}, {field}. {why}") from None
    couples,children,roles=set(),set(),{}
    for fam in families:
        require(type(fam) is dict and set(fam)=={"husband","wife","children","source","explicitRoles","noConflict"})
        require(fam["explicitRoles"] is True and fam["noConflict"] is True)
        kids=fam["children"]
        require(type(kids) is list and 1<=len(kids)<=3)
        members=[fam["husband"],fam["wife"]]+kids
        require(all(type(i) is int and 1<=i<=len(people) for i in members) and len(set(members))==len(members))
        pair=tuple(sorted(members[:2]))
        require(pair not in couples and children.isdisjoint(kids))
        for role in ("husband","wife"):
            require(roles.setdefault(fam[role],role)==role)
        couples.add(pair)
        children.update(kids)
    lines=["0 HEAD","1 SOUR GRACIE","2 VERS 10.6.0","2 NAME GRAcie",
           "1 SUBM @U1@","1 GEDC","2 VERS 5.5.1","2 FORM LINEAGE-LINKED","1 CHAR UTF-8",
           "1 NOTE FICTIONAL PRACTICE. Never merge. This is a draft for human verification before use.",
           "0 @U1@ SUBM","1 NAME Private researcher"]
    names=set()
    for i,p in enumerate(people,1):
        require(type(p) is dict and set(p)=={"given","surname","source","status","cleared"},
                f"Person {i} needs given, surname, source, status, and cleared, and nothing else.")
        require(p["status"]=="fictional" and p["cleared"] is True,
                f"Person {i} needs status \"fictional\" and cleared true. Use this tool only for invented people. "
                "Never relabel real people. For real facts, see references/gedcom-exchange.md.")
        parts=[]
        for field,label in (("given","given name"),("surname","surname")):
            try: parts.append(check_text(p[field],True))
            except Stop as e:
                why=str(e)
                if why==FIELDS: why="Use letters, spaces, apostrophes, periods, and hyphens only."
                raise Stop(f"Person {i}, {label}. {why}") from None
        g,s=parts
        name="".join(c for c in unicodedata.normalize("NFKC",g+s).casefold() if c not in " .’ʼ'-")
        require(name not in names, f"Person {i} repeats an earlier name. Keep ambiguous identities separate.")
        require(len((g+" /"+s+"/").encode())<=120, f"Person {i}, full name. Shorten it. The limit for both names together is 117 bytes.")
        names.add(name)
        lines.extend([f"0 @I{i}@ INDI",f"1 NAME {g} /{s}/",f"2 GIVN {g}",f"2 SURN {s}"])
        lines+=cite(2,p["source"])
        for j,fam in enumerate(families,1):
            if i in fam["children"]: lines.append(f"1 FAMC @F{j}@")
            if i in (fam["husband"],fam["wife"]): lines.append(f"1 FAMS @F{j}@")
        lines+=cite(1,p["source"])
    for j,fam in enumerate(families,1):
        lines+=[f"0 @F{j}@ FAM",f'1 HUSB @I{fam["husband"]}@',f'1 WIFE @I{fam["wife"]}@']
        lines.extend(f"1 CHIL @I{i}@" for i in fam["children"])
        lines+=["1 NOTE Roles as recorded. No biological status or marriage date asserted."]
        lines+=cite(1,fam["source"])
    require(len(used)==len(sources), "Remove unused citations.")
    for i,s in enumerate(sources,1):
        lines.extend([f"0 @S{i}@ SOUR","1 TITL "+s["title"]])
    lines.append("0 TRLR")
    out=("\r\n".join(lines)+"\r\n").encode("utf-8")
    require(all(len(line)<=248 for line in out.splitlines()) and not inspect(out)["flags"])
    return out

def check_target(path):
    require(path.suffix.lower()==".ged" and ":" not in path.name, "Choose a new .ged filename.")
    check_location(path)
    require(path.parent.is_dir(), "Choose a folder that already exists.")
    require(not path.exists() and not path.is_symlink(), "That file already exists. Nothing was changed.")
    require(Path(__file__).resolve().parents[1] not in path.resolve().parents,
            "Choose a private folder outside the GRAcie folder.")

def run(action,path,target=None):
    if action=="inspect":
        summary=inspect(load(path))
        print(json.dumps(summary,indent=2))
        print("Structure only. These counts cannot establish a relationship or validate a citation.")
        return 1 if summary["flags"] else 0
    data=load(path,16384)
    body=render(data)
    if action=="save":
        require(sys.stdin.isatty() and sys.stdout.isatty(), "Save requires an interactive terminal. Nothing saved.")
        check_target(target)
    print(body.decode().replace("\r\n","\n"),end="")
    if re.search(r"(?mi)^\d (?:TITL|PAGE) .*"+PUBLISHER,web_shape(screening_copy(body.decode()))):
        print("Please check. A source names a website. Keep only the name of the site.",file=sys.stderr)
    if action=="preview": return 0
    check_target(target)
    token="SAVE "+hashlib.sha256(body).hexdigest()[:12]
    print("Check the names, roles, sources, and locators against the two fictional entries.")
    require(input(f"To approve this exact draft type {token} or press Enter to cancel. ").strip()==token,
            "Cancelled. Nothing saved.")
    require(load(path,16384)==data, "The input changed. Start again.")
    check_target(target)
    with target.open("xb") as f:
        f.write(body)
        f.flush()
        os.fsync(f.fileno())
    require(target.read_bytes()==body, "The saved file does not match the draft. Do not use it.")
    print("New practice file written. Reopen in a blank tree and compare with the records.")
    return 0

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    args=parser.add_subparsers(dest="action",required=True)
    for cmd in ("inspect","preview","save"):
        sub=args.add_parser(cmd)
        sub.add_argument("path",type=Path)
        if cmd=="save": sub.add_argument("target",type=Path)
    a=parser.parse_args()
    for stream in (sys.stdout,sys.stderr):
        if hasattr(stream,"reconfigure"): stream.reconfigure(encoding="utf-8",errors="backslashreplace")
    try:
        return run(a.action,a.path,getattr(a,"target",None))
    except Stop as e:
        print(str(e),file=sys.stderr)
    except (ValueError,UnicodeError,OSError,EOFError,RecursionError,KeyboardInterrupt):
        print("Stopped. Check local files, permissions, encoding, and input format. If interrupted during writing, inspect for a partial output.",file=sys.stderr)
    return 2

if __name__=="__main__":
    sys.exit(main())
