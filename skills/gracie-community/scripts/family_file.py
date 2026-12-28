"""Small local GEDCOM 5.5.1 teaching tool. Python 3.10+, standard library only."""
import argparse
from collections import Counter, defaultdict, deque
import hashlib
import json
from pathlib import Path
import re
import sys
import unicodedata

LIMIT = 4 * 1024 * 1024
PTR = r"@[^@\s\x00-\x1f]+@"
LINE = re.compile(r"([0-9]{1,2}) (?:(" + PTR + r") )?([A-Za-z0-9_]+)(?: (.*))?")
TYPE = {"FAMC":"FAM", "FAMS":"FAM", "HUSB":"INDI", "WIFE":"INDI", "CHIL":"INDI",
        "SUBM":"SUBM", "REPO":"REPO", "NOTE":"NOTE", "SOUR":"SOUR", "OBJE":"OBJE"}
ROLES = {"HUSB", "WIFE", "CHIL", "FAMC", "FAMS"}

class Stop(ValueError):
    pass

def require(condition, message="Check the fields against the example. Nothing saved."):
    if not condition:
        raise Stop(message)

def load(path, limit=LIMIT):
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
    lines = text.replace("\r\n","\n").replace("\r","\n").rstrip("\n").split("\n")
    require(len(lines)<=80000 and lines[0]=="0 HEAD" and lines[-1]=="0 TRLR",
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
            elif tag in ("INDI","FAM","SOUR","SUBM"): issues["missing_record_id"]+=1
            continue
        if root=="HEAD":
            header[tuple(chain[1:])].append(val)
        pointer = bool(val and re.fullmatch(PTR,val))
        if pointer:
            refs.append((val,TYPE.get(tag)))
        elif tag in ROLES or tag=="SUBM" or (val and val.startswith("@") and not val.startswith(("@@","@#"))):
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
    if not header["SOUR",] or not header["SUBM",]: issues["incomplete_header"]+=1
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

def check_text(value, name=False):
    require(type(value) is str and value==value.strip() and value and
            len(value.encode("utf8")) <= (85 if name else 180))
    for ch in value:
        require(unicodedata.category(ch)[0] in ("L","M") or ch in " ’'-." or
                (not name and (ch.isdecimal() or ch in ",():[]&–—")))
    require(any(ch.isalpha() for ch in value) or (not name and any(ch.isdecimal() for ch in value)))
    return value

def render(data):
    obj=json.loads(data.decode("utf-8-sig"),object_pairs_hook=unique)
    require(type(obj) is dict and set(obj)=={"practice","people","families","sources"})
    demo,people,families,sources=(obj[k] for k in ("practice","people","families","sources"))
    require(type(demo) is bool and type(people) is list and type(sources) is list)
    require(1<=len(sources)<=5 and 1<=len(people)<=5 and type(families) is list and len(families)<=2)
    used=set()
    def cite(lvl,k):
        require(type(k) is int and 1<=k<=len(sources))
        used.add(k)
        return [f"{lvl} SOUR @S{k}@",f"{lvl+1} PAGE "+sources[k-1]["page"]]
    for s in sources:
        require(type(s) is dict and set(s)=={"title","page","checked"} and s["checked"] is True)
        check_text(s["title"])
        check_text(s["page"])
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
    lines=["0 HEAD","1 SOUR GRACIE","2 VERS 10.5.0-rc.3","2 NAME GRAcie Community",
           "1 SUBM @U1@","1 GEDC","2 VERS 5.5.1","2 FORM LINEAGE-LINKED","1 CHAR UTF-8",
           "1 NOTE "+("FICTIONAL PRACTICE. Never merge." if demo else "Private draft for human review."),
           "0 @U1@ SUBM","1 NAME Private researcher"]
    names=set()
    for i,p in enumerate(people,1):
        require(type(p) is dict and set(p)=={"given","surname","source","status","cleared"})
        require(p["status"]==("fictional" if demo else "deceased") and p["cleared"] is True)
        g,s=check_text(p["given"],True),check_text(p["surname"],True)
        name="".join(c for c in unicodedata.normalize("NFKC",g+s).casefold() if c not in " .’ʼ'-")
        require(name not in names and len((g+" /"+s+"/").encode())<=120,
                "Repeated or too long name. Keep ambiguous identities separate.")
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

def run(action,path,target=None):
    if action=="inspect":
        summary=inspect(load(path))
        print(json.dumps(summary,indent=2))
        print("Structure only. These counts cannot establish a relationship or validate a citation.")
        return 1 if summary["flags"] else 0
    data=load(path,16384)
    body=render(data)
    print(body.decode().replace("\r\n","\n"),end="")
    if action=="preview": return 0
    require(action=="save" and target.suffix.lower()==".ged" and not target.exists()
            and not target.is_symlink() and ":" not in target.name and not target.is_reserved(),
            "Choose a new .ged filename.")
    require(sys.stdin.isatty() and sys.stdout.isatty(), "Save requires an interactive terminal.")
    token="SAVE "+hashlib.sha256(body).hexdigest()[:12]
    print("Check all names, roles, permissions, sources, and locators against the records.")
    require(input(f"To approve this exact draft type {token} or press Enter to cancel. ")==token,
            "Cancelled. Nothing saved.")
    require(load(path,16384)==data, "The input changed. Start again.")
    with target.open("xb") as f: f.write(body)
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
    try:
        return run(a.action,a.path,getattr(a,"target",None))
    except Stop as e:
        print(str(e),file=sys.stderr)
    except (ValueError,UnicodeError,OSError,EOFError,RecursionError,KeyboardInterrupt):
        print("Stopped. Check local files, permissions, encoding, and input format. If interrupted during writing, inspect for a partial output.",file=sys.stderr)
    return 2

if __name__=="__main__":
    sys.exit(main())
