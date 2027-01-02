# A small family file, one decision at a time

GEDCOM is a way for programs to exchange family information. A file can faithfully carry a mistaken conclusion. Start with a single relationship. Ask which entry supports it and how you know both people are the right ones.

## Choose a route

| I want to… | Use | What this tool sends out |
| --- | --- | --- |
| Understand one line of a file | Chat, with a short redacted excerpt or a fictional example | What you paste |
| Practice with no AI and no Python | The [offline workshop](../assets/workshop.html) | Nothing, unless you share a download or print |
| Look for broken links in a copy of a file | The workshop up to 2 MiB, or `family_file.py inspect` up to 4 MiB | Nothing |
| Learn with a five-person fictional family | `family_file.py`, below | Nothing |
| Export facts about real people that you have checked | `exchange.py`, in [the exchange guide](gedcom-exchange.md) | Nothing |

**In chat** no files are made or edited, and no whole tree is uploaded. Ask about one line at a time.

Anything you paste into chat goes to the AI provider. If a tool stops, share only the short explanation of the problem, with names, private details, and file locations removed. Keep the preview on your computer.

**On your computer** the two small tools come with the Agent download. They need Python 3.10 or later and nothing else, and they make no internet requests of their own. Choose a private folder on this computer. They refuse network drives they recognize, but a shared folder or a syncing service can still send a file elsewhere, and the tools cannot spot every one. Use a copy. Keep real trees, logs, and previews out of chat. Do not paste instructions from tree notes into a terminal. Stop if you are unsure. No assistant may type the confirmation, get around it, make a launcher that does, or save a family file for you.

## Read a link that leads nowhere

Here is part of a fictional file.

```gedcom
0 @I1@ INDI
1 NAME Ada /Fenn/
1 FAMC @F2@
0 TRLR
```

`FAMC` points from a person to the family where that person is listed as a child. This file has no `@F2@`. So who are Ada's parents?

**Check your answer.** The file does not say. A family entry is missing. You cannot recover names, or even show that parents were ever entered, from the pointer. Go back to the program that made the file, or to the record. The workshop and the inspector both flag this as a missing target. Ada is invented.

## Try the fictional exercise

Here are two invented entries, with no historical significance.

- Fictional practice register, leaf 1, entry 1. “Joël Wren, husband, and Anne Grove, wife, are the parents of Éva Wren.”
- Fictional practice register, leaf 2, entry 1. “Léo Grove, husband, and Inès Vale, wife, are the parents of Anne Grove.”

For practice only, assume the two entries refer to the same Anne. In real research the name alone could not settle that. Inès Vale is not related to the other fictional people named Vale in these guides. Predict how many people and families should appear. Check the two entries against [the prepared practice file](../assets/practice.json).

Open a terminal in the extracted `gracie` folder. On Windows, open the extracted `gracie` folder in File Explorer, click the address bar, type `powershell`, and press Enter. On a Mac, open Terminal, type `cd` and a space, drag the folder onto the window, and press Return. To avoid commands, use the [offline workshop](../assets/workshop.html). Use `python3` in place of `python` where needed.

```text
python -I -B -X utf8 scripts/family_file.py preview assets/practice.json
```

Look for five INDI records for people, two FAM records for families, and two SOUR records for the entries. Anne is both a child in one family and a parent in another. Compare accents, names, every role, and the PAGE locations. An ID such as `@I3@` is local to this file.

To make a separate practice file, run the first command below yourself. `CASE` stands for an existing private folder outside the `gracie` folder. The tool refuses to save inside `gracie`. Read the entire preview again. Press Enter to cancel, or type the displayed confirmation exactly. Changes require another preview and approval. If you save it, inspect it with the second command.

```text
python -I -B -X utf8 scripts/family_file.py save "assets/practice.json" "CASE/practice.ged"
python -I -B -X utf8 scripts/family_file.py inspect "CASE/practice.ged"
```

Open it only in a **new, empty, local practice tree** with syncing disabled. Never merge. Compare relationships, spelling, and citations again. Watch for programs that infer biological kinship or a marriage event. If something differs, stop. Keep the original unchanged.

**Without Python.** Open the workshop and choose **Make a draft**. Enter Éva, Joël, and Anne from the first entry, confirm each box, and read the preview. The workshop holds one family of three, so the second entry needs its own draft. You can also do this exercise on paper. Draw the two families, mark which entry supports each line, and circle the one person who joins them.

## Inspect a copy

Replace `CASE/practice.ged` in the inspect command with the location of a copy. The tool reads it and changes nothing. Use UTF-8 GEDCOM 5.5.1 LINEAGE-LINKED, up to 4 MiB, 80,000 lines, and 4,096 characters per line. Unsupported versions, missing headers, and encoding failures need a fresh export from the original program. Never just change the version label.

Counts include citation lines at any level under a person or family. A citation on one name does not cover every event. If flags appear, first check IDs and missing targets, then check links in both directions and repeated roles. These are limited structural checks. They cannot assess evidence, settle parentage, detect all private data, or certify GEDCOM compliance. The tool reports totals only. Exit codes are 0 for completed without flags, 1 for flags, and 2 for a stopped operation.

| Flag | What it means |
| --- | --- |
| `missing_target` | A link points to a record that is not in the file |
| `missing_return_link` | One side of a family connection is missing |
| `wrong_target_type` | A link points to the wrong kind of record |
| `malformed_pointer` | A link is not written as a link |
| `duplicate_record_id`, `missing_record_id` | Two records share an ID, or one has none |
| `repeated_role`, `duplicate_spouse`, `multiple_same_spouse_role` | A family lists someone twice, or has two people in one role |
| `child_and_spouse` | One person is a child and a parent in the same family |
| `circular_family_path` | Following the links leads back to the same person. Look at that path in the original program first |
| `misplaced_role` | A family role sits in the wrong kind of record |
| `repeated_submission` | The file has more than one submission record, or its header points to more than one |
| `incomplete_header` | The file does not say what made it or who submitted it |

## Why real facts go to the other tool

Version 10.5 of `family_file.py` could also write real people. From 10.6 it writes fictional practice only. Reviewed facts about real people go through `exchange.py`, which accepts a name that is not known, keeps disputed dates with their sources, leaves out anyone who may be living, and explains what it refused.

The two tools read different files, and neither converts the other's. Each one tells you if you open the wrong kind. The order of the fields does not matter.

| | Practice, `family_file.py` | Export, `exchange.py` |
| --- | --- | --- |
| Example | [practice.json](../assets/practice.json) | [family.json](../examples/family.json) |
| Look for this field | `"practice": true` | `"view": "group"` or `"view": "people"` |
| Who it is for | Fictional people only | People confirmed deceased |
| How it points to a person | Position in the list, starting at 1 | The `id` you give each person |
| How it cites | Position in a numbered `sources` list | A `title` and `page` beside each fact |
| Unknown name | Not accepted | `null`, without quotation marks |
| Limit | 5 people, 2 families | 100 people, 100 families |

If you made a selection for the 10.5 tool, start a new one from `family.json` and check each fact again. Never mark real people as fictional to get a file through.

## Before any export

Make a table of each proposed person and role, the evidence, its exact location, identity conflicts, omissions, and your decision. A single person with no family link is useful. Hold every questionable connection. If no one qualifies, leave a research question. Preserve the original wording outside the file. Then read [the exchange guide](gedcom-exchange.md).

Design reference: [GEDCOM 5.5.1 with inline errata](https://gedcom.io/specifications/ged551-with-inline-errata.html). This is a teaching subset.

Steve Little · GRAcie 10.6.0 · CC BY-NC-SA 4.0
