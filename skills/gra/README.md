<!-- markdownlint-disable MD013 -->

# Genealogical Research Assistant

**[GRAcie Community v10.5.0-rc.3 · Free public preview](https://github.com/DigitalArchivst/Open-Genealogy/blob/main/GETTING-STARTED.md#try-gracie-community)**

Want to compare two records? [Try the offline workshop](../../GETTING-STARTED.md#offline-workshop). You can use it without installing a skill or uploading a record.

- [Community Chat and Knowledge ZIP](https://github.com/DigitalArchivst/Open-Genealogy/releases/download/v10.5.0-rc.3/GRAcie-10.5.0-rc.3-Chat-Knowledge.zip) · [Chat setup](../../GETTING-STARTED.md#community-chat)
- [Community Agent ZIP](https://github.com/DigitalArchivst/Open-Genealogy/releases/download/v10.5.0-rc.3/GRAcie-10.5.0-rc.3-Agent.zip) · [Agent setup](../../GETTING-STARTED.md#community-agent)
- [Community source and guides](../gracie-community/README.md) · [Preview notes](https://github.com/DigitalArchivst/Open-Genealogy/releases/tag/v10.5.0-rc.3)
- [Stable GRA v9 downloads for everyday research](../../GETTING-STARTED.md#start-with-gra-v920)

For Community, select `gracie-community`. The `gra` source files in this directory belong to the earlier beta. Keep private material out of AI tools and check every conclusion yourself.

## Earlier beta

v10.0.0-beta.1 is a beta retained for people reproducing the earlier experiment. The instructions below apply to that version and its stable v9 alternatives only. Its local lead-following and self-verification tools are outside Community.

- **Current stable downloads (recommended for everyday research):**
  - **Stable Agent Skill ZIP:** Download [gra-skill-v9.2.1.zip](https://github.com/DigitalArchivst/Open-Genealogy/releases/download/gra-agent-packager-v9.2.1/gra-skill-v9.2.1.zip) from the [v9.2.1 packager release](https://github.com/DigitalArchivst/Open-Genealogy/releases/tag/gra-agent-packager-v9.2.1) (reproducible package containing the stable v9.2.0 runtime).
  - **Stable Chat Edition:** Download [research-assistant-v9.2.0-chat.md](https://github.com/DigitalArchivst/Open-Genealogy/releases/download/v9.2.0/research-assistant-v9.2.0-chat.md) or view the [immutable v9.2.0 Chat file](https://github.com/DigitalArchivst/Open-Genealogy/blob/v9.2.0/research/research-assistant-v9.2.0-chat.md) from the [v9.2.0 release](https://github.com/DigitalArchivst/Open-Genealogy/releases/tag/v9.2.0).
- **What the earlier beta tested:**
  - **Bounded auto-research:** Follow local text leads with a lookup limit and a log you can resume.
  - **Self-verification:** Structured checking of claims against supplied evidence, paired in the Agent Skill package with the seventh allowlisted runtime file, `scripts/verify_evidence.py`.
- **Historical continuity:** The [v9.2.0 release](https://github.com/DigitalArchivst/Open-Genealogy/releases/tag/v9.2.0), [v9.0.0 release](https://github.com/DigitalArchivst/Open-Genealogy/releases/tag/v9.0.0), and retained v8.5 historical links remain unchanged.

## Choose An Edition

GRA v10.0.0-beta.1 continues the paired two-edition design: its [Agent Edition](SKILL.md) is the source of truth, and the paired Chat Edition is generated from it.

| Choose | Use it when | Beta artifact (`v10.0.0-beta.1`) | Stable artifact (production use) |
| --- | --- | --- | --- |
| **Agent Skill** | Your app supports Agent Skills ZIP upload or a local skills folder with bundled references and the local Python helper | [gra-skill-v10.0.0-beta.1.zip](https://github.com/DigitalArchivst/Open-Genealogy/releases/download/v10.0.0-beta.1/gra-skill-v10.0.0-beta.1.zip) (seven-file beta package) | [gra-skill-v9.2.1.zip](https://github.com/DigitalArchivst/Open-Genealogy/releases/download/gra-agent-packager-v9.2.1/gra-skill-v9.2.1.zip) |
| **Chat Edition (plain or tool-enabled chat)** | You use ChatGPT, Claude, Gemini, a Custom GPT, a Gem, or a browser/desktop chat project without an Agent Skills folder | [research-assistant-v10.0.0-beta.1-chat.md](https://github.com/DigitalArchivst/Open-Genealogy/releases/download/v10.0.0-beta.1/research-assistant-v10.0.0-beta.1-chat.md) (generated beta prompt) | [research-assistant-v9.2.0-chat.md](https://github.com/DigitalArchivst/Open-Genealogy/releases/download/v9.2.0/research-assistant-v9.2.0-chat.md) |

Both editions share the same GPS-aligned methodology and anti-fabrication
rules, but available capabilities depend on your client:

- **Plain chat with supplied materials:** You paste or upload your own
  transcriptions, abstracts, and research questions into a chat window that has
  no live web/archive search or local script runner. GRA analyzes only the
  supplied text, produces research plans marked for verification, and performs
  manual self-checks without running `scripts/verify_evidence.py`.
- **If your chat offers browsing or code execution**, leave those tools off for this beta. Supply public text about deceased people only.
- **Agent Skills clients:** Clients with a local skills directory load the
  bundled `references/` files and can invoke the local stdlib helper
  `scripts/verify_evidence.py` when permissions allow.

## Beginner Installation Instructions

You do **not** need Git or Python to install a downloaded GRA ZIP or use the
Chat Edition.

### Option 1: Install the Agent Skill (ZIP or Folder)

1. Download the Agent Skill ZIP for the version you intend to use (`gra-skill-v9.2.1.zip` for stable research, or `gra-skill-v10.0.0-beta.1.zip` when evaluating the beta).
2. Install it using the row for your app:

| App | Beginner install steps |
| --- | --- |
| **Claude Desktop / Cowork** | Open **Customize > Skills**, upload the downloaded ZIP file directly, and enable **Genealogical Research Assistant**. |
| **Claude Code** | Extract the downloaded ZIP in your file manager and copy the whole `gra` folder into `.claude/skills/` inside your project (or `$HOME/.claude/skills/` for all projects) so `gra/SKILL.md` sits at `.claude/skills/gra/SKILL.md`. Restart Claude Code. |
| **OpenAI Codex** | Extract the downloaded ZIP in your file manager and copy the whole `gra` folder into `.agents/skills/` inside your project (or `$HOME/.agents/skills/` for your user) so `gra/SKILL.md` sits at `.agents/skills/gra/SKILL.md`. Start or reload Codex. |
| **Other Agent Skills clients** | Check your client's skill-folder documentation before assuming it accepts a ZIP upload directly. |

After installing, start a new session. All editions can compare the Adams summaries below. Only the beta Agent includes the local search helper. Keep private family material out of the exercise.

### Option 2: Use the Plain Chat Edition (No Install Needed)

1. Open or download the Chat Edition `.md` file (`research-assistant-v9.2.0-chat.md` for stable use, or `research-assistant-v10.0.0-beta.1-chat.md` for beta evaluation).
2. Copy the complete text and paste it into your chat platform's custom
   instructions / system prompt field (or at the start of a new conversation).
3. Paste only transcriptions or questions you are comfortable sharing with that
   hosted service, and verify every output against the underlying records.

## Seven-File Runtime Package (`v10.0.0-beta.1`)

The v10 Agent Skill ZIP uses an explicit seven-file allowlist (extending the
six-file v9 allowlist with one standard-library Python helper):

1. `gra/SKILL.md` — Compact Agent Edition instructions
2. `gra/README.md` — Guide included at release. See the [current web guide](https://github.com/DigitalArchivst/Open-Genealogy/blob/main/skills/gra/README.md) for updated links and setup instructions.
3. `gra/LICENSE` — CC BY-NC-SA 4.0 license text
4. `gra/agents/openai.yaml` — OpenAI Codex skill UI metadata
5. `gra/references/research-assistant-full.md` — Full methodology reference
6. `gra/references/companion-reference.md` — Expanded templates, schemas, and decision trees
7. `gra/scripts/verify_evidence.py` — Standard-library helper for bounded local record lookup and ledger quote checking (v10+ only)

Developer fixtures, test runners, and legacy v8.5 files remain in the
repository and are excluded from the installable runtime ZIP.

## Two Modes of `scripts/verify_evidence.py`

In v10 Agent Skill clients that allow running local Python scripts,
`scripts/verify_evidence.py` provides two offline, read-only modes (no network
access and no writes to your source files):

1. **Bounded local lookup (`--follow`):**
   `python scripts/verify_evidence.py CASE --follow START --term TEXT --limit N`
   Starts at one case-relative `.txt` or `.md` file (`START`), follows explicit
   local `.txt`/`.md` record references found in those files, repeats `--term`
   for name or spelling variants, and stops mechanically after `N` total
   attempts (charging unavailable files to the limit). It prints JSON listing
   every attempt, exact matching line locators (`L#`) and quotes, each opened
   file's `source_sha256` fingerprint, and the remaining `unvisited` leads.
2. **Evidence-ledger quote verification (`LEDGER`):**
   `python scripts/verify_evidence.py CASE LEDGER --limit N`
   Reads a case-relative JSON ledger (`question` plus `entries` containing
   `claim`, `source`, `locator` such as `L2` or `L2-L4`, `quote`, and optional
   `source_sha256`), reopens each separate local `.txt` or `.md` record, and
   verifies that the cited lines match verbatim (and match `source_sha256` when
   supplied).

Both commands require a positive limit. You supervise the total across commands. For a strict file-access limit, run the local lookup yourself, review its
report for private details, then paste just the report into a chat that has
no access to the case folder. Ask which claims the quoted lines support and
which lead remains. A client with direct folder access can open more records
outside the command.

### First case with public records

Use public material about deceased people only. [Choose an edition](#choose-an-edition) before starting. In beta Chat, leave browsing and other tools off. The local search commands below require the beta Agent and Python 3.10 or newer.

Start with John Adams Morgan (1930–2025, family memorial in Ever Loved, “John Adams Morgan,” used here only for the death date). Can we work back to President John Adams? The first step is easy to get wrong. Read these two summaries of real records. Try the question in either edition, even if you cannot open the images.

> Use only these two summaries. Do they describe the same child? Do they identify John Adams Morgan’s mother? Compare the birth details, explain what remains uncertain and suggest one record to check next.
>
> 1. New York State birth index, 1930, under Morgan — John A., Oyster Bay, September 17. The index omits parents.
> 2. Aquitania passenger list, New York, October 27, 1931, list 2, lines 23–28 — one-year-old John A. Morgan, born September 16, 1930 in New York City, shares an address with Henry S. and Catherine A. Morgan. The list gives no relationships.

**Check your answer.** Both entries say John A. Morgan. Neither spells out Adams. The dates and places of birth disagree, so the two entries alone leave his identity uncertain. Even if they describe the same child, a shared address and travel together do not establish who his mother was. The full birth registration could name the parents. Keep both versions of the birth details in your notes.

### Try it with three files

If you use Chat or the stable Agent, paste the question and summaries above and stop here.

**Beta Agent only.** Save each block as UTF-8 text with the indicated filename under a new `adams-case` folder. These are teaching summaries. Matching them checks the local wording only. The index below is a reading list you create.

#### index.md

```text
Morgan records
index-entry.txt
passengers.txt
```

#### index-entry.txt

```text
Abstract of the New York State birth index, 1930, Morgan group
John A. Morgan | Oyster Bay | September 17, 1930
```

#### passengers.txt

```text
Abstract of Aquitania arrivals, New York, October 27, 1931, list 2, lines 23–28
John A. Morgan | New York City | September 16, 1930
Henry S. and Catherine A. Morgan share the address. No relationship is stated.
```

From the project root with Python 3.10 or newer, try this in Claude Code. For Codex replace `.claude` with `.agents` in every command.

```text
python .claude/skills/gra/scripts/verify_evidence.py adams-case --follow index.md --term Morgan --limit 2
```

The first two attempts cover the reading list and birth index summary. The passenger list is still unopened. Save the report. If you agreed to five total reads, three remain. Spend one on the outstanding lead and two checking the quotations. Save the [example ledger](references/companion-reference.md#ledger-example-ledgerjson) as `adams-case/ledger.json` before the final command.

```text
python .claude/skills/gra/scripts/verify_evidence.py adams-case --follow passengers.txt --term Morgan --limit 1
python .claude/skills/gra/scripts/verify_evidence.py adams-case ledger.json --limit 2
```

Expect two matches. They confirm the conflicting statements in your summaries. Neither establishes maternity. If either quotation fails, compare the cited line and the saved text before using the claim.

## Limits of Auto-Research and Evidence Verification

Read these boundaries before relying on v10's auto-research or self-verification
features:

- **Mechanically bounded local pass vs. model-led research:**
  - **Local `--follow` pass (`scripts/verify_evidence.py`):** Enforces a hard,
    deterministic attempt cap (`--limit N`) per invocation over local `.txt`
    and `.md` files only, with zero network calls and no source writes.
  - **Scope of this beta.** Use supervised local files for Agent and supplied text for Chat. Leave web searches, other folders and living people out. Each command has its own limit. Subtract all prior attempts, including failed opens and rechecks, before resuming.
  - **Plain chat (pasted records):** Supports bounded review of records you
    paste, with a visible log of what was checked versus still needed, without
    browsing or running `scripts/verify_evidence.py`.
- **What `scripts/verify_evidence.py` cannot prove:** A passing quote match or
  lookup proves verbatim text fidelity to a local file revision only. It does
  **not** connect to archives, confirm that a cited record exists, verify
  historical truth, authenticate documents, resolve identity conflicts, or
  certify compliance with the Genealogical Proof Standard (GPS).
- **No invented searches or GPS certification:** Never assume universal tool
  enforcement. If a search was not actually executed in the session, GRA must
  state that it was **not executed** rather than fabricating hits, citations,
  URLs, or Negative Evidence. GRA is GPS-aligned; it never certifies GPS
  compliance or replaces human genealogical judgment.

## Safety Before Uploading Records

Using a local folder does not make a hosted AI model local. Standard Codex,
Claude Code, Claude Cowork, ChatGPT, and Gemini workflows may process the text
or files they read with a cloud model. Do not upload or grant access to
living-person addresses, contact information, employment, medical, financial,
or other sensitive details. If material is too sensitive for the chosen
service, keep it out of that service. A human genealogist remains responsible
for every research conclusion.

## Platform Support and Verification Honesty

| Platform | Support status | Verification note |
| --- | --- | --- |
| Claude Desktop / Cowork | Native skill workflow | v10.0.0-beta.1 package schema is structurally validated offline; interactive beta upload tests are outside the Community preview. |
| Claude Code | Native directory skill workflow | Seven-file layout validated offline; interactive beta session tests are outside the Community preview. |
| OpenAI Codex | Native skill-directory support | Includes `agents/openai.yaml`; interactive beta session tests are outside the Community preview. |
| Other Agent Skills clients | Expected standards-based compatibility | Follow the client's documented install steps; do not assume universal ZIP upload support. |
| Plain chat with supplied materials | Copy-paste / uploaded text without live tools | Uses the generated Chat Edition strictly on materials you supply; no web search or local `scripts/verify_evidence.py` execution. |
| Chat with optional tools | Text only for this beta | Leave browsing and file tools off. |

## Legacy Continuity

Earlier releases and article-linked paths remain available for reference and
compatibility. They are historical material, not v10 substitutes:

- [research/research-assistant-v8.5-compact.md](https://github.com/DigitalArchivst/Open-Genealogy/blob/main/research/research-assistant-v8.5-compact.md) (v8.5.2c canonical compatibility prompt)
- [research/research-assistant-v8.5-compact-unwrapped.md](https://github.com/DigitalArchivst/Open-Genealogy/blob/main/research/research-assistant-v8.5-compact-unwrapped.md) (exact alias)
- [skills/gra/research-assistant-v8.5-full.md](https://github.com/DigitalArchivst/Open-Genealogy/blob/main/skills/gra/research-assistant-v8.5-full.md) (restored v8.5 article path)
- [skills/gra/companion-reference.md](https://github.com/DigitalArchivst/Open-Genealogy/blob/main/skills/gra/companion-reference.md) (restored v8.5 companion path)
- [skills/gra/references/research-assistant-v8.5-full.md](https://github.com/DigitalArchivst/Open-Genealogy/blob/main/skills/gra/references/research-assistant-v8.5-full.md) (v8.5.3 continuity reference)
- Historical releases: [v8.5.1c](https://github.com/DigitalArchivst/Open-Genealogy/releases/tag/v8.5.1c), [v8.5.2](https://github.com/DigitalArchivst/Open-Genealogy/releases/tag/v8.5.2), [v8.5.3](https://github.com/DigitalArchivst/Open-Genealogy/releases/tag/v8.5.3), [v9.0.0](https://github.com/DigitalArchivst/Open-Genealogy/releases/tag/v9.0.0), [v9.2.0](https://github.com/DigitalArchivst/Open-Genealogy/releases/tag/v9.2.0), and [gra-agent-packager-v9.2.1](https://github.com/DigitalArchivst/Open-Genealogy/releases/tag/gra-agent-packager-v9.2.1).

## Disclosing AI Assistance

When publishing work produced with GRA's help, identify the tool and retain
human responsibility. A starting form is:

> Portions of this work were prepared with the assistance of the Genealogical
> Research Assistant (GRA) v10.0.0-beta.1 Skill Edition, an AI research aid. All
> sources, citations, and conclusions were independently verified by [author's
> full name] on [date]. The author takes professional responsibility for every
> conclusion.

## License

[Creative Commons BY-NC-SA 4.0](LICENSE)

## Author

**Steve Little** ([@DigitalArchivst](https://github.com/DigitalArchivst))
AI Program Director, National Genealogical Society
