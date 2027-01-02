<!-- markdownlint-disable MD033 -->

# Open-Genealogy

[![License: CC BY-NC-SA 4.0](https://img.shields.io/badge/License-CC%20BY--NC--SA%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by-nc-sa/4.0/)
[![GitHub last commit](https://img.shields.io/github/last-commit/DigitalArchivst/Open-Genealogy)](https://github.com/DigitalArchivst/Open-Genealogy/commits/main)
[![GitHub repo size](https://img.shields.io/github/repo-size/DigitalArchivst/Open-Genealogy)](https://github.com/DigitalArchivst/Open-Genealogy)

A toolkit of **AI prompts and utilities for genealogical research**, designed to
follow the Genealogical Proof Standard (GPS). For genealogists at every level — from
hobbyists exploring their first census record to credentialed professionals
managing client work.

## Start here: GRAcie v10.6.0

**GRAcie is a free research assistant for family historians.** It is the current version of Steve Little's Genealogical Research Assistant (GRA). You don't need to be a programmer, and you don't need a GitHub account.

**Two people share a last name and a household. Are they related?** Try a three-line census puzzle before you trust an AI answer.

| I want to… | Get this |
| --- | --- |
| **Practice reading a record, with no AI** | [Download the Workshop page](https://github.com/DigitalArchivst/Open-Genealogy/releases/download/v10.6.0/GRAcie-10.6.0-Workshop.html), then double-click it to open it in your browser. [Steps](GETTING-STARTED.md#offline-workshop) |
| **Use ChatGPT, Claude, Gemini, or another AI chat** | [Open the instructions to copy](https://github.com/DigitalArchivst/Open-Genealogy/blob/v10.6.0/research/gracie/GRAcie-Chat.txt), or [download the Chat ZIP](https://github.com/DigitalArchivst/Open-Genealogy/releases/download/v10.6.0/GRAcie-10.6.0-Chat-Knowledge.zip) with five guides. [Steps](GETTING-STARTED.md#chat) |
| **Add it to an app that installs skills**, such as Claude Code or Codex | [Download the Agent ZIP](https://github.com/DigitalArchivst/Open-Genealogy/releases/download/v10.6.0/GRAcie-10.6.0-Agent.zip). [Steps](GETTING-STARTED.md#agent-skill) |

**Not sure?** Start with the Workshop. The [Getting Started guide](GETTING-STARTED.md) explains each step in plain language.

**Before you share a record with an AI service,** use fictional examples or permitted excerpts about people you know are deceased. Leave out private details, and never upload a family tree file. Check every citation against the record yourself.

[What has been tested](GETTING-STARTED.md#what-has-been-tested) · [Release notes and known issues](https://github.com/DigitalArchivst/Open-Genealogy/releases/tag/v10.6.0) · [Two public records to try](GETTING-STARTED.md#try-it-with-two-public-records)

<a id="start-with-gra-v920"></a>

### Used an older version?

**v10.6.0 replaces v9.2 and the v10.5 preview.** [How to move](GETTING-STARTED.md#moving-from-an-older-version) · [Every earlier version and its downloads](GETTING-STARTED.md#earlier-versions)

Your older copy still works, and no older release has been removed.

## What's Here

- **[GRAcie v10.6.0](GETTING-STARTED.md#start-with-gracie-v106)** · The current Genealogical Research Assistant, with an offline Workshop, Chat, and an Agent Skill
- **[Trifecta Complete Reference](reference/trifecta/)**
  - Description: Full guide to one genealogist, two AI assistants, one folder, and GRA v9.2, the version current when it was written
  - Start Here: [Reference guide and chatbot-accessible Markdown](reference/trifecta/README.md)
- **[Genealogy AI Starter Workspace](genealogy-ai-starter-workspace/)**
  - Description: Project-folder starter kit for Codex, Claude Code, and Cowork
  - Start Here: [README.md](genealogy-ai-starter-workspace/README.md)
- **[Research](research/)**
  - Description: GRAcie Chat instructions, plus every earlier research prompt
  - Start Here: [Research folder guide](research/README.md)
- **[Transcription](transcription/)**
  - Description: Diplomatic transcription for handwritten documents
  - Start Here: [ocr-htr-v08.md](transcription/ocr-htr-v08.md)
- **[Image Analysis](image-analysis/)**
  - Description: Forensic image interpretation for historical photographs
  - Start Here: [deep-look-v2.md](image-analysis/deep-look-v2.md)
- **[Hebrew Headstones](hebrew-headstones/)**
  - Description: Jewish cemetery headstone analysis with gematria dating
  - Start Here:
    [hebrew-headstone-helper-v9.md](hebrew-headstones/hebrew-headstone-helper-v9.md)
- **[Photo Restoration](photo-restoration/)**
  - Description: Historical photograph restoration
  - Start Here: [restoration-v2.md](photo-restoration/restoration-v2.md)
- **[Writing Tools](writing-tools/)**
  - Description: Narrative writing, web briefing, fact extraction, language
    advising, editing
  - Start Here:
    [narrative-assistant-v3.md](writing-tools/narrative-assistant-v3.md)
- **[Assistants](assistants/)**
  - Description: AI personas, GEDCOM creation and analysis
  - Start Here: [gedcom-builder-v1.md](assistants/gedcom-builder-v1.md)
- **[GPT Configs](gpt-configs/)**
  - Description: Custom GPT system prompts for OpenAI deployments
  - Start Here: [README.md](gpt-configs/README.md)
- **[Skills](skills/)**
  - Description: Agent Skills for compatible clients, with supporting files
  - Start Here: [skills/](skills/)
- **[Scripts](scripts/)**
  - Description: Privacy-aware batch and long-audio transcription utilities
  - Start Here: [batch_transcribe_v2.py](scripts/batch_transcribe_v2.py)
- **[Media](media/)**
  - Description: Audio explainers and supporting media
  - Start Here: [README.md](media/README.md)
- **[Benchmark](benchmark/)**
  - Description: AI research evaluation framework
  - Start Here: [README.md](benchmark/README.md)

**Full catalog:** [INDEX.md](INDEX.md) | **Detailed guide:**
[GETTING-STARTED.md](GETTING-STARTED.md) | **Historical v8 guide:**
[GETTING-STARTED-v8-legacy.md](GETTING-STARTED-v8-legacy.md) | **Guided tour:**
[TOUR-REPORT.md](TOUR-REPORT.md)

## Quick Start

1. Read the note above about sharing records.
2. Choose the Workshop, Chat, or the Agent ZIP.
3. Follow the matching steps in the [Getting Started guide](GETTING-STARTED.md).
4. Share only material you are comfortable sending to that service.
5. Check the answer against the records.

New here? The [Getting Started guide](GETTING-STARTED.md) walks through setup,
first use, and common workflows.

## Featured: GPS Research Methodology

The **research/** folder contains prompts designed to follow the
[Genealogical Proof Standard](https://bcgcertification.org/ethics-standards)—the
professional methodology for evidence-based genealogical conclusions.

Key features:

- **Evidence Analysis Process Map**: Classifies sources
  (Original/Derivative/Authored), information (Primary/Secondary), and evidence
  (Direct/Indirect/Negative)
- **Epistemic transparency**: Separates what sources state from inference from
  uncertainty
- **Conflict resolution**: Explicit protocols for handling contradictory
  evidence

Aligned with the methodology described in:

- Mills, _Evidence Explained_, 4th ed. (2024)
- BCG, _Genealogy Standards_, 2nd ed. revised (2021)

## Benchmark

The **benchmark/** folder preserves four historical model outputs and a teaching
rubric for close reading. The retained evidence does not support a reproducible
model ranking; read the benchmark's current methodology notice before using it.

## Notice

This toolkit applies widely recognized genealogical research principles. It is
not published by, endorsed by, or affiliated with Elizabeth Shown Mills, the
Board for Certification of Genealogists, or any certifying body. References to
published standards indicate methodological alignment, not authorization or
derivation.

## License

[Creative Commons BY-NC-SA 4.0](LICENSE) covers Steve-authored content within
its stated scope. It does not automatically cover third-party, historical, or
limited-permission media included in the repository. Read [RIGHTS.md](RIGHTS.md)
and the [Rights and License Matrix](docs/RIGHTS-AND-LICENSE-MATRIX.md) before
reusing an image, audio file, captured model output, quotation, or other
material that may have separate rights.

## Help and feedback

For an installation problem, [open an issue](https://github.com/DigitalArchivst/Open-Genealogy/issues/new/choose) with your app, edition, and the step that failed. Describe the problem without including private family details. For privacy or removal requests, [contact Steve privately](https://aigenealogyinsights.com/contact/) with the page link only. For software vulnerabilities, use the [private reporting route](SECURITY.md).

## Author

**Steve Little** ([@DigitalArchivst](https://github.com/DigitalArchivst))
