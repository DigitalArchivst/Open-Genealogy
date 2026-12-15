<!-- markdownlint-disable MD013 -->

# Getting Started with Open-Genealogy

Open-Genealogy is a public collection of AI-assisted genealogy workflows,
prompts, and supporting files. The current research route is GRA v9.2.0,
available as a v9.2.1 Agent ZIP or a v9.2.0 Chat text file. Both use v9.2.0 research instructions.

## Before You Upload Or Share Records

Standard Codex, Claude, ChatGPT, Gemini, and other hosted AI workflows process
the content they read with a cloud model. A local folder is not the same thing
as a local model. Do not upload or grant access to a living person's address,
contact information, employment, medical, financial, or other sensitive
details. If a record is too sensitive for the chosen service, keep it out of
that service.

Before sharing a draft, read it as someone who knows the family. In tests,
GRA sometimes suggested including a living person's line of work or town.
Those two clues together can identify someone. Remove identifying details
from the copy you share. If a reply includes a private list of real names
and their substitutes, keep that list in your private notes.

AI can help organize, extract, compare, plan, and draft. It does not certify a
genealogical conclusion. Verify every record, citation, inference, and final
conclusion yourself.

## Start With GRA v9.2.0

Choose one route. A first-time reader reaches either current edition directly
from this page.

| Choose | When it fits | Start here |
| --- | --- | --- |
| **GRA Agent ZIP v9.2.1** | Your app supports installing a skill from a ZIP or local folder | [Download the v9.2.1 Agent ZIP](https://github.com/DigitalArchivst/Open-Genealogy/releases/download/gra-agent-packager-v9.2.1/gra-skill-v9.2.1.zip) |
| **GRA v9.2.0 Chat Edition** | You want a self-contained prompt for ordinary chat, a Custom GPT, a Gem, or a project | [Read in your browser](https://github.com/DigitalArchivst/Open-Genealogy/blob/v9.2.0/research/research-assistant-v9.2.0-chat.md) or [download the text](https://github.com/DigitalArchivst/Open-Genealogy/releases/download/v9.2.0/research-assistant-v9.2.0-chat.md) |

**Why does GitHub say Latest v9.2.0?** That is the stable version of the research instructions. The newer v9.2.1 ZIP packages the same six Agent files in a repeatable way. If you already use v9.2.0, your research instructions are up to date. [Check your download](#check-your-download) if you want to verify the file.

The Agent Skill and Chat Edition share one GPS-aligned methodology. The Agent
Skill adds client-dependent file and reference features. The Chat Edition is the
copy-paste form. The [GRA page](skills/gra/README.md) contains direct immutable
source links, installation guidance, and a platform matrix that separates
documented native support from expected compatibility.

## Current Setup Paths

### Chat Edition

1. [Read Chat v9.2.0 in your browser](https://github.com/DigitalArchivst/Open-Genealogy/blob/v9.2.0/research/research-assistant-v9.2.0-chat.md) or [download the text file](https://github.com/DigitalArchivst/Open-Genealogy/releases/download/v9.2.0/research-assistant-v9.2.0-chat.md).
2. Copy all the instructions and paste them into a new chat. On a phone, use Back to return to this page after copying.
3. [Go to the two public records](#try-it-with-two-public-records). Paste the question and both summaries into that same chat.
4. Compare the answer with the records. Did the app preserve both birth dates and explain the disagreement?

This exercise uses only the two summaries. Later, if you want to search online, check whether your app has web access. Ask it to list the records it actually opened separately from the text you supplied and the leads it suggests. Open each cited record yourself.

### Agent Skill

1. [Download the Agent ZIP v9.2.1](https://github.com/DigitalArchivst/Open-Genealogy/releases/download/gra-agent-packager-v9.2.1/gra-skill-v9.2.1.zip). Your browser saves `gra-skill-v9.2.1.zip`.
2. Use the row for your app. For the two folder-based options, extract the ZIP in your file manager and copy the whole `gra` folder. Its `SKILL.md` file identifies the runtime as v9.2.0.
3. Open a new session in the project and ask it to use the Genealogical Research Assistant on the public records below. The [packager release notes](https://github.com/DigitalArchivst/Open-Genealogy/releases/tag/gra-agent-packager-v9.2.1) give the archive checksum.

| App | Where the skill goes |
| --- | --- |
| Claude with skill uploads enabled | Open **Customize → Skills**, upload the downloaded ZIP, and enable the skill. [Claude help](https://support.claude.com/en/articles/12512180-use-skills-in-claude) |
| Claude Code | Inside your project folder, place the skill at `.claude/skills/gra/SKILL.md`, with its supporting files alongside it. [Claude Code skill locations](https://code.claude.com/docs/en/skills) |
| Codex | Inside your project folder, place the skill at `.agents/skills/gra/SKILL.md`, with its supporting files alongside it. [Codex skill locations](https://developers.openai.com/codex/skills) |

Do not assume that an Agent Skills-compatible ZIP has a universal installer.
The package was release-validated, but interactive installation was not
rechecked for every named client.

## Try it with two public records

**Starting here?** [Set up Chat v9.2.0](#chat-edition) first. Paste the complete instructions into a new conversation, then copy the question and both summaries below. Use only the public text shown here. Keep private information out of chat.

Start with John Adams Morgan (1930–2025, family memorial in Ever Loved, “John Adams Morgan,” used here only for the death date). Can we work back to President John Adams? The first step is easy to get wrong. Read these two summaries of real records. Try the question in either edition, even if you cannot open the images.

> Use only these two summaries. Do they describe the same child? Do they identify John Adams Morgan’s mother? Compare the birth details, explain what remains uncertain and suggest one record to check next.
>
> 1. New York State birth index, 1930, under Morgan — John A., Oyster Bay, September 17. The index omits parents.
> 2. Aquitania passenger list, New York, October 27, 1931, list 2, lines 23–28 — one-year-old John A. Morgan, born September 16, 1930 in New York City, shares an address with Henry S. and Catherine A. Morgan. The list gives no relationships.

**Check your answer.** Both entries say John A. Morgan. Neither spells out Adams. The dates and places of birth disagree, so the two entries alone leave his identity uncertain. Even if they describe the same child, a shared address and travel together do not establish who his mother was. The full birth registration could name the parents. Keep both versions of the birth details in your notes.

[Follow the six family links and see where the evidence runs out](research/adams-family-case.md). The optional [beta exercise](skills/gra/README.md#first-case-with-public-records) adds a local search and quotation check for the **beta Agent only**. It requires Python 3.10 or newer.

## Starter Workspace

The [Genealogy AI Starter Workspace](genealogy-ai-starter-workspace/README.md)
is a ready-to-use local project folder with logs, templates, sample records,
and instructions for a cautious first research session. Its README gives exact
whole-repository download, extraction, and client folder-selection instructions.

## Find Other Tools

Use [INDEX.md](INDEX.md) as the current catalog for transcription, image
analysis, writing, GEDCOM, and other topics. Read each tool's privacy and
capability boundaries before sending it a document, photo, audio file, or GEDCOM
file.

## Legacy Compatibility Walkthrough

The earlier long GRA v8 walkthrough has been replaced by this v9.2.0-first
guide. Its v8 and v7 action steps are no longer current recommendations. The
frozen historical walkthrough remains available for article links, prior
teaching materials, and comparison:

- [Frozen GRA v8 legacy guide](GETTING-STARTED-v8-legacy.md)

- [v8.5 compatibility files](research/README.md#v85-compatibility-files)
- [v7 and earlier files](research/README.md#v7-and-earlier-files)
- [Earlier GRA versions](skills/gra/README.md#legacy-continuity)

If an earlier article directs you to v8.5, you may use that preserved artifact
for context or continuity, but begin a new workflow with GRA v9. The
[research history page](research/README.md) identifies the exact alias pairs
and the canonical navigation entry for each pair.

## Downloading the Repository

For the starter workspace or several related tools, download the whole
repository rather than trying to download a single GitHub folder:

1. Visit [Open-Genealogy on GitHub](https://github.com/DigitalArchivst/Open-Genealogy), select **Code**, then **Download ZIP**; or use the direct [whole-repository ZIP](https://github.com/DigitalArchivst/Open-Genealogy/archive/refs/heads/main.zip).
2. Download the ZIP archive.
3. Extract the downloaded archive.
4. Open the needed subfolder inside the extracted `Open-Genealogy-main` folder,
   such as `genealogy-ai-starter-workspace`.

The audited releases include GRA runtime packages, not a separately verified
starter-workspace ZIP. The whole-repository download is the documented path for
the starter workspace.

## Method Boundary

Open-Genealogy tools are GPS-aligned or designed to follow genealogical method.
They do not enforce, guarantee, or certify the Genealogical Proof Standard. The
genealogist, not the AI, owns the conclusion.

## Check your download

A SHA-256 checksum is a fingerprint for a file. Calculate it on your device before opening the download and compare all 64 characters with the line for your filename. If they differ, stop and download the file again from the [stable downloads](#start-with-gra-v920).

- `research-assistant-v9.2.0-chat.md`
  `dea089b3fa50b0c14986ed7e5cb8cfbccad2d7124b7542e09763f35b9632ae03`
- `gra-skill-v9.2.1.zip`
  `b1f8136208e895f9dd50eb3e1d841838e90e29aec09d748020ef294372e1d488`
- Earlier `gra-skill-v9.2.0.zip`
  `23e7407b102c05d5b8c6772d9310659b230c8e34e69e81126ef031d0f6a58df5`

The two ZIPs have different fingerprints because the order and timestamps of the files and other archive details changed. The six files inside are identical.

## More Help

- [Current catalog](INDEX.md)
- [Current GRA v9.2.0 Agent Skill and Chat Edition](https://github.com/DigitalArchivst/Open-Genealogy/tree/v9.2.0/skills/gra)
- [Historical annotated index](ANNOTATED-INDEX.md)
- [Historical tour](TOUR-REPORT.md)

## License

[Creative Commons BY-NC-SA 4.0](LICENSE) covers Steve-authored content within
its stated scope. It does not automatically cover third-party, historical, or
limited-permission media. Consult [RIGHTS.md](RIGHTS.md) and the [Rights and
License Matrix](docs/RIGHTS-AND-LICENSE-MATRIX.md) before reusing material with
separate rights.
