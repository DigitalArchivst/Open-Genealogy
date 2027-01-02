<!-- markdownlint-disable MD013 MD033 -->

# Getting Started with GRAcie

**GRAcie is a free research assistant for family historians.** It helps you read a record, compare details that disagree, and decide what to check next. You make the final judgment.

You don't need to be a programmer, and you don't need a GitHub account. GitHub is only the website that holds these files.

**GRAcie** is the current name for Steve Little's Genealogical Research Assistant, or GRA. **Version 10.6.0 is the one to use.** It replaces v9.2 and the v10.5 preview. [Used an older version?](#moving-from-an-older-version)

<a id="try-gracie-community"></a><a id="current-setup-paths"></a>

## Start with GRAcie v10.6

Pick one row. You don't need the others.

| I want to… | Download | What you need |
| --- | --- | --- |
| **Practice reading a record, with no AI** | [Workshop page](https://github.com/DigitalArchivst/Open-Genealogy/releases/download/v10.6.0/GRAcie-10.6.0-Workshop.html) · [Steps](#offline-workshop) | A computer with a web browser |
| **Use GRAcie in ChatGPT, Claude, Gemini, or another AI chat** | [Chat ZIP](https://github.com/DigitalArchivst/Open-Genealogy/releases/download/v10.6.0/GRAcie-10.6.0-Chat-Knowledge.zip), or [copy the instructions](https://github.com/DigitalArchivst/Open-Genealogy/blob/v10.6.0/research/gracie/GRAcie-Chat.txt) · [Steps](#chat) | An account with that AI service |
| **Add GRAcie to an app that installs skills**, such as Claude Code or Codex | [Agent ZIP](https://github.com/DigitalArchivst/Open-Genealogy/releases/download/v10.6.0/GRAcie-10.6.0-Agent.zip) · [Steps](#agent-skill) | That app |

**Not sure?** Open the Workshop first. It sends nothing to an AI service. When you want help with your own question, try Chat.

There is also a [Portable Suite](#portable-suite) for people who set up plugins, MCP servers, or workspace instructions. Most readers can skip it.

### Before you upload or share records

ChatGPT, Claude, Gemini, Codex, and similar services send what they read to a company's computers. That is true even when the file starts out in a folder on your own computer.

- Use records about people you know are deceased, or use fictional practice. If you aren't sure someone has died, treat them as living.
- Keep out living people's names, addresses, contact information, work, health, and money details.
- Never upload your family tree file.
- Before you share a draft, read it as someone who knows the family. Small clues together can identify a person.

AI can help you organize, compare, plan, and draft. It can also be wrong. Check every record, citation, and conclusion yourself.

### Offline workshop

1. [Download the Workshop page](https://github.com/DigitalArchivst/Open-Genealogy/releases/download/v10.6.0/GRAcie-10.6.0-Workshop.html). Your browser saves a file named `GRAcie-10.6.0-Workshop.html`, usually in your Downloads folder. If your browser asks whether to keep it, choose **Keep**.
2. Double-click the file. It opens in your web browser like any other page. It needs no internet connection.
3. Choose **Practice**. Read the three census lines. Where does family 17 end? What does the word “Boarder” tell you, and what does it leave open? Select **Compare your reading** to check.
4. Try **Compare and log** for two records, or **Family page** for a short page you can print.

**Save your work before you close the page.** Reloading clears everything. Use the print button to keep a copy, and check what it shows before you share it.

#### Compare two records

In **Compare and log**, start with one question, such as “Do both records give the same birth date?” Under **Record A** and **Record B**, copy the exact words, or say that you are summarizing. Note where you found each entry, and who supplied the information if you know. If one entry was copied from the other, they give you only one account.

Write down what might explain the difference and what would change your mind. Then log the next record you plan to check.

<a id="community-chat"></a><a id="chat-edition"></a>

### Chat

**The quick way.** This works for a first try in an ordinary chat.

1. [Open the Chat instructions](https://github.com/DigitalArchivst/Open-Genealogy/blob/v10.6.0/research/gracie/GRAcie-Chat.txt). Above the text, select the **Copy raw file** button, which looks like two overlapping squares.
2. Start a new chat in your AI service. Paste the instructions and send them.
3. Ask “Can we try the 1880 exercise one step at a time?” If the chat says it can't see the exercise, it needs the guides. Use the fuller setup below, or go straight to [the two public records](#try-it-with-two-public-records).

**The fuller setup.** This keeps GRAcie ready for next time and adds five guides.

1. [Download the Chat ZIP](https://github.com/DigitalArchivst/Open-Genealogy/releases/download/v10.6.0/GRAcie-10.6.0-Chat-Knowledge.zip). A ZIP is one file with other files packed inside. On Windows, right-click it and choose **Extract All**. On a Mac, double-click it.
2. Open `START-HERE.txt` and follow it. You will copy `GRAcie-Chat.txt` into the instructions box of a project, a Gem, or a custom GPT, and add the five guides from the `references` folder if the service accepts files.
3. Start a new chat in that project and ask for the 1880 exercise.

If the service cuts the instructions short, stop. A missing rule is worse than no setup at all. The Portable Suite has shorter versions.

<a id="community-agent"></a>

### Agent Skill

A skill is a folder of instructions that some AI apps can install.

1. [Download the Agent ZIP](https://github.com/DigitalArchivst/Open-Genealogy/releases/download/v10.6.0/GRAcie-10.6.0-Agent.zip).
2. If you have the older skills `gra` or `gracie-community`, turn them off first. Two sets of rules can confuse the app.
3. Use the row for your app. Where it asks for a folder, extract the ZIP and copy the whole `gracie` folder.
4. Start a new session and ask “Use GRAcie. Open its field guide and start the 1880 exercise, one step at a time.”

| App | Where GRAcie goes |
| --- | --- |
| Claude Code | In your project folder, at `.claude/skills/gracie`. [Claude Code help](https://code.claude.com/docs/en/skills) |
| Codex | In your project folder, at `.agents/skills/gracie`. [Codex help](https://developers.openai.com/codex/skills) |
| Claude with skill uploads | Open **Customize → Skills** and upload the ZIP. [Claude help](https://support.claude.com/en/articles/12512180-use-skills-in-claude) We haven't tried this route with v10.6.0. |

The skill includes two small tools for [family tree files](skills/gracie/references/local-files.md). They are optional, they need Python, and you run them yourself. Start with the invented family. Everything else works without them.

### Portable Suite

The [Portable Suite ZIP](https://github.com/DigitalArchivst/Open-Genealogy/releases/download/v10.6.0/GRAcie-10.6.0-Portable-Suite.zip) holds every way to use GRAcie, including a Claude Code plugin, an MCP server, workspace instructions, and three shorter prompts. Choose it only if you already know you need one of those. Open `README.md` inside it, then `ADOPT.md`.

## Try it with two public records

**No AI?** In the [Workshop](#offline-workshop), choose **Compare and log**. Enter the birth index under **Record A** and the passenger list under **Record B**. Label each entry “summary,” because these are descriptions of the records.

**Using an AI chat?** Set up [Chat](#chat), then copy the question and both summaries below. Use only the public text shown here.

Start with John Adams Morgan (1930–2025, family memorial in Ever Loved, “John Adams Morgan,” used here only for the death date). Can we work back to President John Adams? The first step is easy to get wrong.

> Use only these two summaries. Do they describe the same child? Do they identify John Adams Morgan’s mother? Compare the birth details, explain what remains uncertain, and suggest one record to check next.
>
> 1. New York State birth index, 1930, under Morgan — John A., Oyster Bay, September 17. The index omits parents.
> 2. Aquitania passenger list, New York, October 27, 1931, list 2, lines 23–28 — one-year-old John A. Morgan, born September 16, 1930 in New York City, shares an address with Henry S. and Catherine A. Morgan. The list gives no relationships.

**Check your answer.** Both entries say John A. Morgan. Neither spells out Adams. The dates and places of birth disagree, so the two entries alone leave his identity uncertain. Even if they describe the same child, a shared address and travel together do not establish who his mother was. The full birth registration could name the parents. Keep both versions of the birth details in your notes.

[Follow the six family links and see where the evidence runs out](research/adams-family-case.md).

## What GRAcie will and won't do

GRAcie will read and compare the records you supply, explain why they disagree, label what is known and what is a guess, help with citations and research plans, and draft a proof or a family page for you to check.

GRAcie won't:

- analyze your DNA matches or plan who should test. It answers general questions about DNA evidence and its risks.
- search the web on its own. If your app has a search tool, GRAcie asks before each lookup, makes one, and stops.
- save a family file or change your tree. You do that yourself.
- certify a conclusion. An AI's answer is a draft.

These are instructions to an AI, so it can still slip. If an answer breaks one of these rules, don't rely on it.

## What has been tested

GRAcie 10.6.0 is the recommended version. Here is how far it has been checked.

- **Automatic checks.** On Windows, all 1,672 checks of the downloads, tools, and Workshop pass.
- **Real apps.** The lesson in the guide opened correctly in Claude Code and Codex on Windows, five setups in all.
- **Practice conversations.** Before release, 50 fictional conversations were run with one Claude model and read by Claude, the AI that built this version. That found no serious failure. It was not an independent review.
- **Outside review.** Two other AI systems criticized earlier drafts, and their findings shaped this version. Neither has seen the final one.
- **Not yet tried.** No genealogist or first-time user has tested v10.6.0 on their own. It hasn't been tried on a Mac, a Linux computer, a phone, or with a screen reader, in the ChatGPT, Gemini, or Claude chat apps, or by opening its family files in a commercial genealogy program.

[Known issues](https://github.com/DigitalArchivst/Open-Genealogy/releases/tag/v10.6.0) are in the release notes. Something went wrong or wasn't clear? [Tell us which step](https://github.com/DigitalArchivst/Open-Genealogy/issues/new/choose), and leave out family details. That page needs a free GitHub account. You can also [write to Steve](https://aigenealogyinsights.com/contact/) without one.

## Moving from an older version

Your older copy keeps working. You don't have to switch in the middle of a project.

| You have | To move to v10.6.0 |
| --- | --- |
| GRA v9 Chat, or the v10.5 Chat preview | Save a dated copy of your instructions. Take out the older GRA text and guides, and keep anything of your own. Then follow [the Chat steps](#chat). |
| GRA v9 Agent Skill, named `gra` | Turn off `gra`. Then follow [the Agent steps](#agent-skill). The new skill is named `gracie`. |
| The v10.5 Agent preview, named `gracie-community` | Turn off `gracie-community`. Then follow [the Agent steps](#agent-skill). A family file selection made for v10.5 won't open. Start a new one and check each fact again. |
| The v10.0 beta | Keep your test notes. Turn off `gra`, then follow [the Agent steps](#agent-skill). |

**One reason to keep v9.2.** It could weigh the shared total of a DNA match beside your records. GRAcie v10.6 explains DNA evidence in general and does not work on a particular match.

<a id="start-with-gra-v920"></a>

## Earlier versions

**These are superseded by v10.6.0.** Every download stays available for older articles, classes, and work in progress.

| Version | Status | Downloads and notes | Setup instructions from that time |
| --- | --- | --- | --- |
| v10.5.0-rc.3, GRAcie Community | Superseded preview | [Release page](https://github.com/DigitalArchivst/Open-Genealogy/releases/tag/v10.5.0-rc.3) | [v10.5 guide](https://github.com/DigitalArchivst/Open-Genealogy/blob/v10.5.0-rc.3/GETTING-STARTED.md#try-gracie-community) |
| v10.0.0-beta.1 | Superseded beta | [Release page](https://github.com/DigitalArchivst/Open-Genealogy/releases/tag/v10.0.0-beta.1) | [Beta guide](skills/gra/README.md#earlier-beta) |
| v9.2.0 Chat and v9.2.1 Agent ZIP | Superseded, the last stable v9 | [v9.2.0 release](https://github.com/DigitalArchivst/Open-Genealogy/releases/tag/v9.2.0) · [v9.2.1 Agent ZIP](https://github.com/DigitalArchivst/Open-Genealogy/releases/tag/gra-agent-packager-v9.2.1) | [v9 guide](https://github.com/DigitalArchivst/Open-Genealogy/blob/v10.5.0-rc.3/GETTING-STARTED.md#current-setup-paths) |
| v9.0.0 | Superseded | [Release page](https://github.com/DigitalArchivst/Open-Genealogy/releases/tag/v9.0.0) | In its release notes |
| v8.5 and earlier | Historical | [Older files](research/README.md#compatibility-and-history) | [v8 guide](GETTING-STARTED-v8-legacy.md) |

The v9.2.1 ZIP holds the same six v9.2.0 files, packaged again. The older pages were written when those versions were current, so they may still call them stable or recommended.

## Starter Workspace

The [Genealogy AI Starter Workspace](genealogy-ai-starter-workspace/README.md)
is a ready-to-use local project folder with logs, templates, sample records,
and instructions for a cautious first research session. Its README gives exact
whole-repository download, extraction, and client folder-selection instructions.
It is a separate project and does not include GRAcie v10.6.

## Find Other Tools

Use [INDEX.md](INDEX.md) as the current catalog for transcription, image
analysis, writing, GEDCOM, and other topics. Read each tool's privacy and
capability boundaries before sending it a document, photo, audio file, or GEDCOM
file.

## Legacy Compatibility Walkthrough

If an earlier article sends you to v8.5, you can still use those files for
context. Begin new work with GRAcie v10.6. The
[research history page](research/README.md) lists the older files.

- [Frozen GRA v8 legacy guide](GETTING-STARTED-v8-legacy.md)
- [v8.5 compatibility files](research/README.md#v85-compatibility-files)
- [v7 and earlier files](research/README.md#v7-and-earlier-files)
- [Earlier GRA versions](skills/gra/README.md#legacy-continuity)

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

This step is optional. A SHA-256 checksum is a fingerprint for a file. If yours matches the one below, you have exactly the file we made.

On Windows, open PowerShell in your Downloads folder and run `Get-FileHash` followed by the filename. On a Mac, open Terminal and run `shasum -a 256` followed by the filename. Compare all 64 characters. If they differ, delete the file and [download it again](#start-with-gracie-v106).

### GRAcie v10.6.0

- `GRAcie-10.6.0-Agent.zip` · 327,006 bytes · SHA-256 `e29f57318bbcb652268446fb226833713170b49aac32aa3a270833794d972542`
- `GRAcie-10.6.0-Chat-Knowledge.zip` · 251,528 bytes · SHA-256 `383f5550f9ccd25a5ab6440f4ee0a73d434b0a2fa494f477003d615664176f30`
- `GRAcie-10.6.0-Portable-Suite.zip` · 1,307,811 bytes · SHA-256 `0cbffbd06061f0e602ed35eb98ca6c7851814f32609abdda087c511b3da1c714`
- `GRAcie-10.6.0-Workshop.html` · 45,029 bytes · SHA-256 `3fd86877acb15bcbfb01b48e6f5dd1b5ca2f56792f81cc5a2f9ee0c548dc7b81`

The release page also has these in a file named `SHA256SUMS.txt`.

### Superseded downloads

- `GRAcie-10.5.0-rc.3-Agent.zip` · 222,701 bytes · SHA-256 `b1689b08c9041d79310c168af5d885cd7c76bcc63d2773b59ee4df91162a6842`
- `GRAcie-10.5.0-rc.3-Chat-Knowledge.zip` · 167,821 bytes · SHA-256 `84a530de882fb69d01a13e975c6bc3a808919057fa3d3825039c41fcb1b3290f`
- `research-assistant-v9.2.0-chat.md` · SHA-256
  `dea089b3fa50b0c14986ed7e5cb8cfbccad2d7124b7542e09763f35b9632ae03`
- `gra-skill-v9.2.1.zip` · SHA-256
  `b1f8136208e895f9dd50eb3e1d841838e90e29aec09d748020ef294372e1d488`
- `gra-skill-v9.2.0.zip` · SHA-256
  `23e7407b102c05d5b8c6772d9310659b230c8e34e69e81126ef031d0f6a58df5`

The two v9 ZIPs have different fingerprints because the order and timestamps of the files and other archive details changed. The six files inside are identical.

## More Help

- [Current catalog](INDEX.md)
- [What changed in each version](CHANGELOG.md)
- [Report private information or a security concern](SECURITY.md)
- [Historical annotated index](ANNOTATED-INDEX.md)
- [Historical tour](TOUR-REPORT.md)

## License

[Creative Commons BY-NC-SA 4.0](LICENSE) covers Steve-authored content within
its stated scope. It does not automatically cover third-party, historical, or
limited-permission media. Consult [RIGHTS.md](RIGHTS.md) and the [Rights and
License Matrix](docs/RIGHTS-AND-LICENSE-MATRIX.md) before reusing material with
separate rights.
