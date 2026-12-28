# Open-Genealogy

[![License: CC BY-NC-SA 4.0](https://img.shields.io/badge/License-CC%20BY--NC--SA%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by-nc-sa/4.0/)
[![GitHub last commit](https://img.shields.io/github/last-commit/DigitalArchivst/Open-Genealogy)](https://github.com/DigitalArchivst/Open-Genealogy/commits/main)
[![GitHub repo size](https://img.shields.io/github/repo-size/DigitalArchivst/Open-Genealogy)](https://github.com/DigitalArchivst/Open-Genealogy)

A toolkit of **AI prompts and utilities for genealogical research**, designed to
follow the Genealogical Proof Standard (GPS). For genealogists at every level — from
hobbyists exploring their first census record to credentialed professionals
managing client work.

## Get started with the Genealogical Research Assistant

### GRAcie Community v10.5.0-rc.3 · Free public preview

**Two people share a last name and a household. Are they related?** Try a three-line census puzzle before you trust an AI answer. You can start without a GitHub account, an AI subscription, or a family tree.

1. **[Try the offline workshop](GETTING-STARTED.md#offline-workshop)** to solve the puzzle and compare your reading. No AI required.
2. **[Use Chat and Knowledge](GETTING-STARTED.md#community-chat)** with ChatGPT, Claude, or Gemini. Get instructions and four guides.
3. **[Install the Agent Skill](GETTING-STARTED.md#community-agent)** for the full kit, including the workshop and optional local family file tools.

[Compare the preview downloads](GETTING-STARTED.md#try-gracie-community) · [Preview notes and checksums](https://github.com/DigitalArchivst/Open-Genealogy/releases/tag/v10.5.0-rc.3) · [Stable downloads](#start-with-gra-v920)

You choose the records and check the conclusions. Use fictional examples or permitted excerpts about people known to be deceased. Keep private details and trees out of hosted AI services. Check every citation against the record yourself.

### Start With GRA v9.2.0

**Prefer a stable version for everyday work? Start with Chat v9.2.0.** [Open the Chat instructions](https://github.com/DigitalArchivst/Open-Genealogy/blob/v9.2.0/research/research-assistant-v9.2.0-chat.md) or [download them as text](https://github.com/DigitalArchivst/Open-Genealogy/releases/download/v9.2.0/research-assistant-v9.2.0-chat.md). Copy all the instructions and paste them into a new conversation.

**Does your app support Agent Skills?** [Download the Agent ZIP v9.2.1](https://github.com/DigitalArchivst/Open-Genealogy/releases/download/gra-agent-packager-v9.2.1/gra-skill-v9.2.1.zip) and [follow the installation steps](GETTING-STARTED.md#agent-skill). Seeing v9.2.0 inside the ZIP is expected. GitHub marks v9.2.0 as Latest because v9.2.1 changed only the packaging. [Compare checksums by filename](GETTING-STARTED.md#check-your-download) or [check the release notes](https://github.com/DigitalArchivst/Open-Genealogy/releases/tag/gra-agent-packager-v9.2.1).

**Try it with two public records.** Once you have set up Chat or Agent, [compare a birth index and a passenger list](GETTING-STARTED.md#try-it-with-two-public-records). Do both entries refer to the same child? What can they tell you about his mother?

**Looking for an older experiment?** The [v10.0.0-beta.1 guide](skills/gra/README.md#earlier-beta) covers supervised local searches and quotation checks. Community takes a different approach. You direct the research and verify the results.

GRA v8.5, v8, and v7 remain available under the documented
[compatibility and history route](research/README.md#compatibility-and-history).

## What's Here

- **[GRAcie Community v10.5.0-rc.3](GETTING-STARTED.md#try-gracie-community)** · Free preview with a workshop, Chat, and an Agent Skill
- **[Trifecta Complete Reference](reference/trifecta/)**
  - Description: Full guide to one genealogist, two AI assistants, one folder, and GRA v9.2
  - Start Here: [Reference guide and chatbot-accessible Markdown](reference/trifecta/README.md)
- **[Genealogy AI Starter Workspace](genealogy-ai-starter-workspace/)**
  - Description: Project-folder starter kit for Codex, Claude Code, and Cowork
  - Start Here: [README.md](genealogy-ai-starter-workspace/README.md)
- **[Research](research/)**
  - Description: Stable GRA v9.2.0 Chat Edition plus retained research history
  - Start Here: [v9.2.0 Chat Edition](https://github.com/DigitalArchivst/Open-Genealogy/releases/download/v9.2.0/research-assistant-v9.2.0-chat.md)
- **[GRA Agent Skill](GETTING-STARTED.md#agent-skill)**
  - Description: GRA v9.2.1 Agent ZIP with the v9.2.0 research instructions and supporting references
  - Start Here: [Install the Agent Skill](GETTING-STARTED.md#agent-skill)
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

1. Read the privacy and living-person boundary above.
2. Choose the Agent ZIP or the Chat Edition above.
3. Follow the [Getting Started guide](GETTING-STARTED.md) for your edition.
4. Provide only material you are comfortable processing with the selected tool.
5. Verify the resulting analysis against the records.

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
