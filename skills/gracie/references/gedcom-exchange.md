# Prepare a small, reviewed GEDCOM file

GEDCOM lets one family tree program hand facts to another. This guide covers a small export of facts you have already checked. It uses `scripts/exchange.py` from the Agent download, and it needs Python 3.10 or later. For practice with an invented family, or to look inside a file you already have, start with [the local file guide](local-files.md).

**Expect a careful review of a small selection.** The tool cannot move a whole tree, judge evidence, confirm that someone has died, or know whether you have permission. It cannot control what another program does with a note.

**What this file cannot carry.** Deaths, marriages, burials, places, residences, approximate dates, and general notes stay in your research record. Decide whether the file is still worth making before you do the work.

## Who does what

GRAcie can explain each field, help you build a selection from a redacted or fictional example, and tell you what the preview screen means. **You run the write step and type the confirmation.** An assistant never does either one, even if you say "I approve, just do it." It also never makes a launcher, shortcut, or script that would do it. It shows you the command and stops. A trusted person may explain the commands while you work. You run the write command and type the confirmation yourself. If you can't, use the offline workshop or enter the facts by hand in an empty practice tree. In the Chat download, open `assets/workshop.html`. In the Agent download, open `gracie/assets/workshop.html`.

A preview of a real selection holds the whole family file. Read it on your own screen and keep it out of chat. Terminals can keep a history, so close yours when you finish.

## The six steps

1. **Purpose.** Write down who the file is for, the program that will open it, and the permission you have. If you don't know how that program treats family roles, export people with no links.
2. **Select.** For each person, birth, and link, set out the evidence, where it is, the conflicts, and your decision. Keep doubts in your notes. An inferred link needs its own decision.
3. **Screen.** Leave out anyone living or possibly living, every family that includes them, sensitive details, DNA data, and media. Read every line yourself. Software misses private details. If nobody qualifies, stop.
4. **Preview.** Read the entire draft. Make your own list of facts the format could not take. The tool cannot report what you never gave it.
5. **Decide.** Cancel, revise, or approve this exact draft. A new audience, purpose, fact, or doubt about permission cancels an earlier approval. If permission is withdrawn, or a relative objects to sharing their line, stop. GRAcie gives no command, file name, or steps for saving or sharing the withdrawn material. Leave it out and preview a revised selection.
6. **Reopen.** Check names, accents, citations, links in both directions, notes, and omissions. Try it only in a new, empty tree that does not sync. If a note vanishes or a marriage appears, stop and write down what changed. Never merge it into your main tree.

## Try the fictional example

Read [the register excerpt](../examples/register.txt). It calls Élin Vale the mother of Ren and, separately, labels her as wife. A ferry list also names an Élin Vale. A school list and a chapel index disagree about the year Ren was born. Élin and Ren have no connection to Kit and Rowan Vale or Inès Vale in the other GRAcie exercises. What would you need before you linked any of them?

This exercise assumes the fictional researcher has since examined each cited item and checked the readings. The companion reference’s exercise stops earlier, with a ferry list known only from someone else’s citation. If that is all you have, keep the reference in your notes and leave that entry out of a reviewed export.

Predict how many people and families belong in the file. Then open a terminal in the extracted `gracie` folder. On Windows, open the extracted `gracie` folder in File Explorer, click the address bar, type `powershell`, and press Enter. On a Mac, open Terminal, type `cd` and a space, drag the folder onto the window, and press Return. To avoid commands, use the [offline workshop](../assets/workshop.html). Use `python3` in place of `python` where needed.

```text
python -I -B -X utf8 scripts/exchange.py preview examples/family.json
```

The screen starts with a plain review.

```text
REVIEW THIS DRAFT
Nothing has been saved.

Deaths, marriages, burials, places, residences, approximate dates, and general notes
stay in your research record. This file cannot carry them.

People in the file: 3
  @I1@  Élin Vale
        Fictional register A. Folio 4, lines 3-4
  @I2@  Élin Vale
        Fictional ferry list C. Page 7, line 6
        Identity unresolved. Not linked to any family.
  @I3@  Ren Vale
        Fictional register A. Folio 4, line 4
        Birth left out. These readings disagree.
          1842: Fictional school list B. Page 2, line 8
          1843: Fictional chapel index D. Card 9

Families in the file: 1
  @F1@  wife Élin Vale (@I1@), child Ren Vale (@I3@)
        Fictional register A. Folio 4, lines 3-4
        Other programs may assume sex, a marriage, or a biological tie. The file states none.
        Use the people view if that could mislead.

Left out of the file
  People not confirmed deceased: 1
  Families: 0

What another program may lose
  Notes, including disputed dates and cautions about roles. Page details in citations.
```

The complete file follows.

```gedcom
0 HEAD
1 SOUR GRACIE
2 VERS 10.6.0
2 NAME GRAcie
1 SUBM @U1@
1 GEDC
2 VERS 5.5.1
2 FORM LINEAGE-LINKED
1 CHAR UTF-8
1 NOTE This is a draft for human verification before use.
0 @U1@ SUBM
1 NAME Private researcher
0 @I1@ INDI
1 NAME Élin /Vale/
2 SOUR @S1@
3 PAGE Folio 4, lines 3-4
1 FAMS @F1@
0 @I2@ INDI
1 NAME Élin /Vale/
2 SOUR @S2@
3 PAGE Page 7, line 6
1 NOTE Unresolved candidate. No family link assigned.
0 @I3@ INDI
1 NAME Ren /Vale/
2 SOUR @S1@
3 PAGE Folio 4, line 4
1 FAMC @F1@
1 NOTE Disputed birth reading 1842. No date chosen.
2 CONT Source: Fictional school list B
2 CONT Place in source: Page 2, line 8
1 NOTE Disputed birth reading 1843. No date chosen.
2 CONT Source: Fictional chapel index D
2 CONT Place in source: Card 9
0 @F1@ FAM
1 WIFE @I1@
1 CHIL @I3@
1 NOTE Recorded or proposed family roles. This file establishes neither marriage nor biological parentage.
1 SOUR @S1@
2 PAGE Folio 4, lines 3-4
0 @S1@ SOUR
1 TITL Fictional register A
0 @S2@ SOUR
1 TITL Fictional ferry list C
0 TRLR
```

**Check your prediction.** Three people, one family, one person left out, and two sources. The two references to an Élin Vale stay separate, and only the register's is linked. Ren has no birth event, because the two readings disagree. No marriage is claimed.

**Now try [the other view](../examples/other-view.json).** It leaves out the Élin in the register and the family link. Ren stays, with his citation to register A. Both views keep his two disputed birth readings and their citations in notes. This view has two people, no families, and two sources.

```text
python -I -B -X utf8 scripts/exchange.py preview examples/other-view.json
```

`@I1@` now means the ferry passenger. In the first file it meant the woman in the register. An ID belongs to one file and one revision. Two matching IDs never show that two people are the same.

## Make your own selection

Copy [family.json](../examples/family.json) to an existing private folder outside `gracie` that does not sync. Name the copy `selection.json`. Wherever a command says `CASE`, use the full location of that private folder. Replace the fictional facts in your copy with facts you have checked. Keep the quotation marks, commas, and braces. An assistant can help you shape the file with fictional names while the real one stays on your computer.

### The top level

Exactly three fields. `view` is `group` to keep reviewed family links, or `people` to leave out every family. `people` lists 1 to 100 entries. `families` lists 0 to 100, and may be empty.

### Each person

| Field | What to write |
| --- | --- |
| `id` | A short label of your own, such as `p1`. Keep names and private details out of it. It does not go into the file. |
| `status` | `deceased`, `living`, or `unknown`. Use `deceased` only when you have confirmed it. Anyone else gets `id` and `status` and nothing more. The tool leaves them out, along with any family that includes them. |
| `given`, `surname` | The name as the record spells it, accents included. If one is not known, write `null` without quotation marks. At least one must be known. Words such as "Unknown" are refused, because other programs would treat them as a name. |
| `source` | `title` and `page`. The title names the record. The page says where in it. |
| `birth` | Optional. A `date` and its own `source`. |
| `conflict` | Optional, in place of `birth`. Two to eight readings, at least two of which cannot both be right, each with a `date` and `source`. `1842` and `1842-03` can both be right. Keep those readings in your research notes and choose the precision you can support. For dates that truly conflict, the file puts each reading and citation in a note and leaves out the birth event. |
| `candidate` | Optional. `true` for a person whose identity is unresolved. That person cannot be linked to a family. |

A woman whose maiden name you don't know looks like this. The entry is fictional.

```json
{
  "id": "p1",
  "status": "deceased",
  "given": "Mary",
  "surname": null,
  "source": {"title": "Fictional chapel register", "page": "Page 12, line 3"}
}
```

**Dates.** Write `"1842"`, `"1842-03"`, or `"1842-03-09"`, from the year 1000 to today. The file keeps exactly the precision you give. Put "about," "before," and any other doubtful date in your notes. The tool treats dates as Gregorian and reminds you to check the calendar for early ones. It also asks you to confirm the death of anyone born within the last 110 years.

**Sources.** Use the same title, spelled the same way, each time you cite the same record. Put the page or line in `page`. That way the other program receives one source with several citations.

### Each family

| Field | What to write |
| --- | --- |
| `wife`, `husb` | The `id` of each parent, one or both. Use `wife` only if the source says "wife," and `husb` only if it says "husband." "Mother" alone does not show that she was a wife. |
| `children` | One or more `id` labels. |
| `source` | The record that states these roles. |
| `inference` | Optional, and only after you have decided to include an inferred link. `confidence` is `Possible` or `Probable`. `next` names the record that would strengthen it. |

GEDCOM 5.5.1 has only these two parent roles, and it assumes a male `husb` and a female `wife`. They fit many families poorly. This tool writes no sex and no marriage, but the other program may still infer either one, or a biological tie, from the link. The tool stops if one person is a `wife` in one family and a `husb` in another. If a role would misrepresent a family, or a link would mislead without its note, leave the link out and export the people on their own. Keep the record's own words in your notes.

## When the tool stops or asks you to check

It stops on a clear problem and names the person, the field, and the rule. It never repeats what you typed. Common causes are a field it does not use, a web or email address or a file location in a citation, a file on a network drive or behind a folder link, DNA data, a link to an unresolved person, and a family loop.

It asks you to check when wording is doubtful, such as a number shaped like a phone number or a lane that may be part of a street address. A deed book often contains both. Keep the words if they belong in the citation. It also asks when a citation names a website. The name of a site, such as FamilySearch.org, can stay. An address cannot.

No list of rules can recognize every private detail. Your own reading is the real check.

## Save and compare

These commands are for you, not an assistant. `CASE` stands for the private folder that holds your `selection.json`, outside the `gracie` folder.

```text
python -I -B -X utf8 scripts/exchange.py preview "CASE/selection.json"
python -I -B -X utf8 scripts/exchange.py write "CASE/selection.json" "CASE/draft.ged"
python -I -B -X utf8 scripts/exchange.py compare "CASE/selection.json" "CASE/draft.ged"
```

`write` shows the draft again and then a short code. Type the code exactly to save, or press Enter to cancel. It never replaces an existing file. If it reports a failure after starting to save, do not use the file.

`compare` tells you whether a file still matches its selection. It does not check the facts, your notes, the people you left out, or anyone's permission. Run `family_file.py inspect` on the saved file for a separate look at its structure, as described in [the local file guide](local-files.md).

**Without Python.** Use the [offline workshop](../assets/workshop.html) for one person or a family of three, or enter the facts by hand in an empty practice tree. Keep the same six steps.

## Record the review

Use the export review form in [the companion](companion-reference.md). Write down what the file lost, what you decided, and what the other program did. If another program drops a note or shows a marriage that no record supports, go back to the people view.

## Credit and standard

Adapted from Steve Little's [GEDCOM Builder](https://github.com/DigitalArchivst/Open-Genealogy/blob/9b5a34fa7bd83c467a178c13d1e26e0c966d390c/assistants/gedcom-builder-v1.md). The format is a small part of [GEDCOM 5.5.1 with inline errata](https://gedcom.io/specifications/ged551-with-inline-errata.html). No program's acceptance is promised.

Steve Little · GRAcie 10.6.0 · CC BY-NC-SA 4.0
