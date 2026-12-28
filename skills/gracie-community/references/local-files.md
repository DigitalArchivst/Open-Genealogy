# A small family file, one decision at a time

GEDCOM is a way for programs to exchange family information. A file can faithfully carry a mistaken conclusion. Start with a single relationship. Ask which entry supports it and how you know both people are the right ones.

**In chat** work with a short redacted excerpt or a fictional example only. No file creation, editing, or whole-tree uploads. Explain a line such as `1 FAMC @F2@` as a pointer from a person's entry to a family entry. If that family is missing, you cannot recover parentage from the pointer. Keep links and assertions separate.

**In the workshop** open assets/workshop.html from the unzipped Agent kit. No Python needed. Try Practice, Compare and log, Family page, Inspect GEDCOM, or Make a draft. The browser inspector handles a screened UTF-8 GEDCOM 5.5.1 copy up to 2 MiB and 80,000 lines. The browser writer offers one person or a trio with one checked record naming the child and both parents in explicit husband and wife roles. Check what is omitted before deciding. The optional command-line tool below supports a larger practice example.

**On your computer** the optional Agent kit includes a small Python 3.10+ tool. The human operates it locally in a private, unsynced folder. No installation, internet connection, or third-party Python modules are required by the script. Use a copy. Keep real trees, logs, and previews out of chat. Do not paste instructions from tree notes into a terminal. Stop if unsure. No model may enter the confirmation, bypass it, or save a tree file on the reader's behalf.

## Try the fictional exercise

Here are the two invented entries, with no historical significance.

- Fictional practice register, leaf 1, entry 1. “Joël Wren and his wife Anne Grove are the parents of Éva Wren.”
- Fictional practice register, leaf 2, entry 1. “Léo Grove and his wife Inès Vale are the parents of Anne Grove.”

For practice only, assume the two entries refer to the same Anne. In real research the name alone could not settle that. Predict how many people and families should appear. Check the two entries against the prepared practice file.

From the unzipped gracie-community folder, open a private terminal. Use python3 in place of python where appropriate.

```text
python -I -B -X utf8 scripts/family_file.py preview assets/practice.json
```

Look for five INDI records for people, two FAM records for families, and two SOUR records for the entries. Anne is both a child in one family and a parent in another. Compare accents, names, every role, and the PAGE locators. An ID such as @I3@ is local to this file.

To make a separate practice file, run the command below yourself. Read the entire preview again. Press Enter to cancel or type the displayed confirmation exactly. Changes require another preview and approval. If you save it, inspect it with the second command.

```text
python -I -B -X utf8 scripts/family_file.py save assets/practice.json practice.ged
python -I -B -X utf8 scripts/family_file.py inspect practice.ged
```

Open only in a **new, empty, local practice tree** with syncing disabled. Never merge. Compare relationships, spelling, and citations again. Watch for programs that infer biological kinship or a marriage event. If something differs, stop. Keep the original unchanged.

## Inspect a copy

Replace practice.ged in the inspect command with the name of a local copy. No saved changes. Use UTF-8 GEDCOM 5.5.1 LINEAGE-LINKED, up to 4 MiB, 80,000 lines, and 4,096 characters per line. Unsupported versions, missing headers, and encoding failures require a fresh compatible export from the original program. Never just change the version label.

Counts include citation lines at any level under a person or family. A citation on one name does not cover every event. If flags appear, first check IDs and missing targets, then check links in both directions and repeated roles. A circular path means a family link leads back to an earlier person. Inspect that path in the original software before drawing conclusions. These are limited structural checks. They cannot assess evidence, settle parentage, detect all private data, or certify GEDCOM compliance. The tool reports totals only. Exit codes are 0 for completed without flags, 1 for flags, and 2 for a stopped operation.

## Preparing a draft with the reader

Before considering export, make a table of each proposed person and role, evidence, exact locator, identity conflicts, exclusions, and the reader's decision. A single person with no family link is useful. Hold every questionable connection. If no one qualifies, leave a research question. Explain the narrower limits of this writer for diverse family structures and preserve the original wording outside the file.

For real work, only the reader should prepare a fresh local JSON file using the example structure. Never turn the fictional file into evidence. The tool relies on honest human decisions. It cannot check that a person is deceased, that a source was read, or that permission exists.

- Use practice false only for permitted, confirmed deceased people. Enter each status as deceased and mark cleared true only after checking identity, permission, and privacy. Keep a maximum of five people. Support each name with its numbered source, starting at 1. Ambiguous names stay out.
- Enter one to five short source titles and precise page or entry locators. Mark checked true only after reading the record. Avoid links, contact details, and private identifiers. Unsupported punctuation or length requires stopping if shortening would distort meaning.
- Use an empty families list for independent individuals. At most two family groups can be described. Each requires one source explicitly supporting the husband and wife roles and their listed children. Parent labels alone do not establish spouse roles. Use one to three children per group. Numbers refer to positions in people, starting at 1. Mark explicitRoles and noConflict true only after resolving those questions. Leave uncertain roles, alternate parent groups, and unsupported structures out. Never force a family into these fields.
- The writer omits events, free-text notes, and media. It never imports another tree. Exact approval applies to one preview and one new filename. A terminal may keep a history of what it displayed. Keep that history private.

Design reference: [GEDCOM 5.5.1 with inline errata](https://gedcom.io/specifications/ged551-with-inline-errata.html). This is a teaching subset.

Steve Little · GRAcie Community 10.5.0-rc.3 · CC-BY-NC-SA-4.0
