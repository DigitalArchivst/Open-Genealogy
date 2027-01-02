# Scripts & Utilities

Python scripts for release packaging and audio transcription.

## Release Packaging

### GRAcie v10.6.0

Most readers should use the [finished downloads](../GETTING-STARTED.md#start-with-gracie-v106). To rebuild them, use Python 3.10 or newer at the repository root at `v10.6.0` with a fresh output directory.

```bash
python scripts/package_gracie.py dist/gracie
python -m unittest scripts.tests.test_gra_release_integrity scripts.tests.test_gracie_community scripts.tests.test_gracie
```

The builder reads `skills/gracie` and `research/gracie`. It writes three ZIPs, the Workshop page, and `SHA256SUMS.txt`. Every build gives the same bytes. The release checker pins all five files to this tag, so a new version needs its own review.

### Superseded v10.5 preview

To reproduce the v10.5.0-rc.3 pair, use `python scripts/package_gracie_community.py dist/community`. The files it reads are kept unchanged.

### Superseded v9 downloads and v10.0 beta

The last v9 package is the [GRA Agent ZIP v9.2.1](https://github.com/DigitalArchivst/Open-Genealogy/releases/download/gra-agent-packager-v9.2.1/gra-skill-v9.2.1.zip). To reproduce that asset, check out [the component tag](https://github.com/DigitalArchivst/Open-Genealogy/tree/gra-agent-packager-v9.2.1). The release used Python 3.12.10, zlib 1.3.1, DEFLATE level 6, and a checkout where `skills/gra/LICENSE` has 437 CRLF line endings. The tagged builder emits `gra-skill-v9.2.0.zip` for the embedded runtime. Validate it as 9.2.0 and copy it to the distribution name `gra-skill-v9.2.1.zip`. The builder on `main` uses level 9 and LF-normalized inputs.

- **generate_chat_edition.py**: Generates the v10.0.0-beta.1
  [Chat Edition](../research/research-assistant-v10.0.0-beta.1-chat.md) from the
  [Agent Edition](../skills/gra/SKILL.md) and records immutable hashes for
  both generation inputs. The provenance field `input_commit` names the latest
  clean commit containing both generator inputs; the two LF-normalized hashes
  identify their exact contents.
- **measure_gra_compact.py**: Reports LF-normalized Agent and Chat Edition
  sizes and the 8,000-character chat gate.
- **package_gra_skill.py**: Builds the installable GRA skill ZIP from
  runtime files only.
- **validate_gra_skill_zip.py**: Checks an extracted GRA runtime ZIP for
  required files, broken runtime links, and excluded developer files.

Check the generated v10.0.0-beta.1 Chat Edition and size gates:

```powershell
python scripts/generate_chat_edition.py --check
python scripts/measure_gra_compact.py
```

Build the v10.0.0-beta.1 runtime ZIP locally:

```powershell
python scripts/package_gra_skill.py --output dist/gra-skill-v10.0.0-beta.1.zip
```

The `dist/` directory is ignored by Git; do not commit the ZIP. Extract it to
a temporary directory and validate the runtime package:

```powershell
$stage = Join-Path $env:TEMP "gra-validate-v10.0.0-beta.1-$PID"
Expand-Archive -LiteralPath dist\gra-skill-v10.0.0-beta.1.zip -DestinationPath $stage
python scripts/validate_gra_skill_zip.py "$stage\gra" --version 10.0.0-beta.1
```

These are offline packaging checks. The API-backed Agent and Chat Edition
fixture gates documented in [skills/gra/tests/README.md](../skills/gra/tests/README.md)
remain separate release requirements.

## Transcription

- **transcribe-4o-chunk-v2.py**: Long-audio transcription with chunking,
  overlap trimming, and privacy defaults. It uploads audio chunks derived from
  the selected media to the OpenAI API for transcription. OpenAI API processing
  incurs charges billed to the account associated with `OPENAI_API_KEY`.
- **batch_transcribe_v2.py**: Batch wrapper that processes a folder of audio
  files sequentially. It does not retain full-audio copies by default. Pass
  `--retain-audio` only when a persistent local MP3 is needed for review or
  recovery: each copy is stored in the selected `transcripts` directory and is
  not deleted automatically. Remove retained copies manually when they are no
  longer needed.

## Requirements

- Python 3.9+
- `openai`: OpenAI Python SDK
- `pydub`: audio processing
- [FFmpeg](https://ffmpeg.org/): must be on PATH or installed via Chocolatey
  on Windows
- `OPENAI_API_KEY` environment variable set

Install Python dependencies:

```powershell
pip install openai pydub
```

## Previous Versions

- **transcribe-4.py**: Single-file transcription CLI; stable.
- **transcribe-4o-chunk.py**: Long-audio chunking v1; legacy. Use
  `transcribe-4o-chunk-v2.py`.
- **transcribe_v02.py**: Minimal reference implementation; stable.
