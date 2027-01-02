# Changelog

## GRAcie v10.6.0 · January 2027

**The recommended version.** It replaces GRA v9.2 and the v10.5.0-rc.3 preview. [Start here](GETTING-STARTED.md#start-with-gracie-v106) · [Release notes, downloads, and known issues](https://github.com/DigitalArchivst/Open-Genealogy/releases/tag/v10.6.0) · [Moving from an older version](GETTING-STARTED.md#moving-from-an-older-version)

- The name is now GRAcie, and the skill is `gracie`.
- The offline Workshop is a single page to download. It needs no account and no AI.
- Chat and the Agent Skill share five guides. A new one covers a small family file export that you check and save yourself.
- GRAcie asks before each online lookup, makes one, and stops.
- GRAcie answers general questions about DNA evidence and its risks. It does not analyze matches. Version 9.2 could weigh a match's shared total beside your records.
- A correction keeps the earlier reading and names the claims it reopens.
- A Portable Suite adds a Claude Code plugin, an MCP server, workspace instructions, and three shorter prompts.
- Every earlier release, download, and file stays in place.

## GRAcie Community v10.5.0-rc.3 · Free public preview

*Superseded by v10.6.0.* [Setup guide from that release](https://github.com/DigitalArchivst/Open-Genealogy/blob/v10.5.0-rc.3/GETTING-STARTED.md#try-gracie-community) · [Downloads and checksums](https://github.com/DigitalArchivst/Open-Genealogy/releases/tag/v10.5.0-rc.3)

- Compare conflicting records, record searches, and draft a family page in an offline workshop.
- Use four guides in both editions. Try local GEDCOM exercises with the Agent kit.
- Keep research and verification under human direction. The earlier beta’s automatic lead-following and AI self-verification are outside this preview.
- Keep v9.2.0 as the stable product and v9.2.1 as the stable Agent package.

## v10.0.0-beta.1 · Auto-research and self-verification

*Superseded by v10.6.0, which leaves these two features out.*

The beta can follow a clue into a second record, record what it
found, and leave a checkpoint for another session. Set a question, the sources
it may use and a stopping point. In a text-only chat, paste the records you
want searched. The assistant identifies missing material when it reaches the
limits of its access.

For local text and Markdown records, the Agent Edition includes a tool that
follows file references from a starting record, counts each attempted lookup
and returns matching lines with their locations. A second mode reopens cited
records to check quotations and optional SHA-256 fingerprints. A matching
quotation still needs an assessment of the person, the claim, independent
sources and conflicting evidence. Conclusions remain drafts for the family
historian to review.

At that time the recommended downloads were the v9.2.1 Agent ZIP and v9.2.0 Chat
Edition.

## Agent packager v9.2.1 — 2026-11-26

The [Agent ZIP](https://github.com/DigitalArchivst/Open-Genealogy/releases/download/gra-agent-packager-v9.2.1/gra-skill-v9.2.1.zip) contains the same six runtime files as v9.2.0. Repeated builds with the same input bytes and toolchain produce the same archive. The Chat Edition stays at v9.2.0. [Release notes and SHA-256](https://github.com/DigitalArchivst/Open-Genealogy/releases/tag/gra-agent-packager-v9.2.1)

## v9.2.0 Skill Edition - 2026-07-10 - Coupled safeguards and immutable generation provenance

v9.2.0 follows v9.0.0 as a tested two-edition release. Retained v8.5 paths,
tags, releases, assets, and history remain unchanged.

- **Coupled source, fixtures, and references**: updates to `skills/gra/SKILL.md`
  are carried with the current full and companion references, the fixture
  runner and coverage documentation, revised fixtures `t03`, `t07`, `t16`,
  `t19`, and `t24`, and new fixtures `t25`-`t27` and `t29`-`t33`.
- **Methodology and safety safeguards**: adds source-data prompt-injection
  handling, altered or damaged document reliability analysis, careful handling
  of peculiar or unreadable text, a correlated-error ceiling for **Proved**,
  current tool-state honesty, specialist-domain coverage, DNA-plus-documentary
  safeguards, and protection against Negative Evidence overreach. It also
  folds the co-enumeration, anti-fabrication, and confidence-language
  corrections into the same tested source/reference/fixture system.
- **Dual-input provenance**: the generated Chat Edition identifies both
  `skills/gra/SKILL.md` and `scripts/generate_chat_edition.py` by SHA-256
  content hash, together with the source commit. The generation check compares
  the complete case-sensitive artifact, including that provenance line.
- **Generated Chat Edition**:
  `research/research-assistant-v9.2.0-chat.md` is 7,968 LF-normalized
  characters, below the 8,000-character hard gate, and remains generated rather
  than hand-edited.
- **Verification**: strict generation/provenance comparison, size, fixture
  structure, package validation, and offline suites pass. On identical API
  instrumentation, the candidate improved clean-fixture totals from 21/33 to
  27/33 for Agent and from 22/32 to 26/32 for Chat before documented human
  adjudication of judge contradictions.
- **Known limitations**: an unnamed-informant scenario may still elicit an
  invented likely parent/physician and Primary classification; the Chat Edition
  may prefer a fuller name because it appears in an Original Source. Both remain
  explicit fixtures and require human correction when encountered.

## v9.0.0 Skill Edition - 2026-07-09 - Two editions, presentation discipline, folded methodology patches

The first major release since v8: one methodology, two editions. Built to the
approved v9.0.0 PRD; supersedes the v8.5.x line.

- **Two editions**: the agent edition (`skills/gra/SKILL.md`, Agent Skills
  clients) and a chat edition (`research/research-assistant-v9.0.0-chat.md`,
  under 8,000 characters for Custom GPTs, Gems, and copy-paste), generated
  from the agent edition by `scripts/generate_chat_edition.py` — never
  hand-edited.
- **Presentation discipline**: "Start Here" quick-start blocks on multi-step
  research plans (universal, depth-scaled, cost-and-channel labeled, hedged
  costs); plan-time content advisories for hard records (preparation-framed,
  never gating); two-direction confidence calibration (anti-hedging paired
  with an indirect-evidence ceiling); citation templates in research plans;
  explicit draft self-labeling on analytical output.
- **Methodology guardrails**: operational two-prong source-independence test
  (provenance + informant); same-spouse coincidence trap; document-date
  taxonomy (six date types); life-stage name evolution; specialist-domain
  repository hooks with three worked domains (military/POW, immigration,
  religious).
- **Registered workflow markers**: `[citation needed]`, `[VERIFY]`, `[ADAPT]`.
- **Tests**: fixture suite grows from 11 to 25 (t12-t24 plus a paired
  advanced-persona fixture), with per-edition coverage mapping.
- Skill metadata, activation boundaries, and context-accurate capability
  disclosure are first-class; `scripts/measure_gra_compact.py` added for
  size-gate enforcement.
- **Legacy continuity**: the article-linked v8.5.1c full prompt and companion
  paths remain available, along with the versioned v8.5.3 reference.

## v8.5.3 - 2026-05-04 - Packaging release

No runtime or methodology changes. Refactor of skill packaging only.

- Moved `research-assistant-v8.5-full.md` and `companion-reference.md` into
  `skills/gra/references/` for the Agent Skills progressive-disclosure pattern.
- Added `skills/gra/agents/openai.yaml` for Codex metadata.
- Added `skills/gra/LICENSE` so the skill folder is standalone.
- Added `scripts/package_gra_skill.py` for repeatable allow-list packaging.
- Added `scripts/validate_gra_skill_zip.py` to verify extracted runtime ZIPs.
- Removed `tests/run_tests.py` and developer fixtures from the runtime install
  ZIP. Tests still live in the repo for contributors.
- Updated `SKILL.md` frontmatter to the current Codex-validator-compatible
  format. Cross-platform compatibility information moved to the README.
- Updated README install links and version references for v8.5.3.

## v8.5.2 - 2026-04-23 - Implied-Relationship Guardrail

Added guidance for records that imply, but do not prove, relationships through
shared surnames, courtesy titles, co-residence, or similar clues. The assistant
is instructed to name the inference explicitly and identify evidence that could
confirm or refute it.

- Added the Warren Dean Lawrence draft-card scenario as a regression fixture.
- Preserved public filenames and paths from the previous GRA release.
- Release verification reported the full GRA suite at 11/11 fixtures clean.

See full notes at
<https://github.com/DigitalArchivst/Open-Genealogy/releases/tag/v8.5.2>.

## v8.5.1c - 2026-04-05 - Genealogical Research Assistant

Published the compact GRA prompt and Agent Skill package for genealogical
research. The release is designed to follow GPS methodology, the Three-Layer
Evidence Model, and strict anti-fabrication principles.

- Included Claude Desktop/Cowork and Claude Code installation paths.
- Linked related ChatGPT Custom GPT, Gemini Gem, copy-paste prompt, and blog
  post resources.
- Released under CC-BY-NC-SA-4.0.

See full notes at
<https://github.com/DigitalArchivst/Open-Genealogy/releases/tag/v8.5.1c>.
