# Agentic AI Workbench

A Python portfolio project that turns the practical ideas in *Femi's Agentic AI: Put AI to Work* into safe, testable command-line tools. It demonstrates file handling, validation, algorithms, data analysis, PDF processing, hashing, state management, testing and defensive programming.

> Important: this is an independent learning project inspired by the guide. It does not reproduce the book and is not affiliated with Hermes Agent or Nous Research.

## Features

- Build reliable prompts using **Goal + Facts + Shape + Guardrail + Proof**.
- Analyse CSV sales data without changing the source file.
- Plan folder organisation before making changes; execution requires explicit approval.
- Rename photos in date order using a copy-first workflow.
- Convert rough notes into structured minutes.
- Extract and summarise text from a PDF locally.
- Detect changes to a local file or web page with SHA-256 snapshots.
- Keep operations auditable through clear output and automated tests.

## Quick start

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
python -m pip install -e .
agentic-workbench --help
```

Examples:

```bash
agentic-workbench prompt --goal "Summarise my report" --facts "report.pdf" \
  --shape "six bullet points" --guardrail "do not edit it" --proof "show the result"

agentic-workbench csv examples/sales.csv --amount-column amount --output sales_summary.txt
agentic-workbench organise-plan examples/messy_folder
agentic-workbench minutes examples/meeting_notes.txt --output minutes.md
agentic-workbench watch examples/meeting_notes.txt --state state/notes.json
```

## Safety design

The default behaviour is non-destructive. Commands that could change files either produce a plan, work on copied files, or require `--approve`. Existing destination files are never silently overwritten. Network monitoring has an explicit timeout and only stores a content fingerprint.

## Repository map

```text
src/agentic_workbench/  application code
tests/                   automated unit tests
examples/                safe sample inputs
docs/IMPROVEMENTS.md     development decisions and future work
docs/STUDY_EVIDENCE.md   skills demonstrated and verification checklist
.github/workflows/       continuous-integration test configuration
```

## Run tests

```bash
python -m unittest discover -s tests -v
```

## Academic integrity

This repository records work created on 24 August 2026. Commit timestamps should be read as creation evidence, not proof of earlier study. Review the code and be prepared to explain its design, tests and limitations in your own words.

