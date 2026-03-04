# Clara AI Automation Pipeline

## Overview

This project automates the transformation of demo and onboarding transcripts into structured account configuration files and production-ready Retell AI agent specifications.

The system performs:

1. Demo Transcript → v1 Account Memo
2. v1 Memo → v1 Agent Spec
3. Onboarding Transcript → v2 Patch
4. Automatic Versioning + Changelog
5. Idempotent Updates
6. Batch Processing for Multiple Accounts

---

## Architecture

inputs/
* demo_<account>.txt
* onboarding_<account>.txt

outputs/
* accounts/<Account-ID>/
  * v1/
    * memo.json
    * agent_spec.json
  * v2/
    * memo.json
    * agent_spec.json
    * changes.md
    * TASK_TRACKER.md

scripts/
* extract_memo.py
* generate_agent_spec.py
* update_to_v2.py
* run_batch.py

---

## Setup

### 1. Install Python 3.10+

Check:

```
python --version
```

### 2. Install dependencies

```
pip install -r requirements.txt
```

(No external dependencies required.)

---

## Run Instructions

### Generate v1 (Demo Only)

```
python scripts/extract_memo.py <ACCOUNT_ID> inputs/demo_<account>.txt
python scripts/generate_agent_spec.py <ACCOUNT_ID>
```

### Generate v2 (Onboarding Patch)

```
python scripts/update_to_v2.py <ACCOUNT_ID> inputs/onboarding_<account>.txt
```

### Batch Mode (All Accounts)

```
python scripts/run_batch.py
```

---

## Retell AI Deployment Steps

1. Open Retell AI dashboard.
2. Create a new agent.
3. Copy contents of:
   outputs/accounts/<Account-ID>/v2/agent_spec.json
4. Paste the `system_prompt` into Retell system prompt.
5. Configure transfer settings based on:
   * call_transfer_protocol
6. Deploy.

---

## Versioning Strategy

* v1: Derived strictly from demo transcript.
* v2: Derived from onboarding transcript patch.
* changes.md logs all field-level modifications.
* Script prevents overwriting existing v2 (idempotent).

---

## Orchestrator Choice

I chose a lightweight pure-Python orchestrator (`run_batch.py`) instead of n8n/Docker because:
- Maximum reproducibility (no Docker setup needed for reviewers)
- Easier debugging and version control in Git
- Zero external dependencies
- Faster batch processing for 5+ demo/onboarding pairs
- Still fully automated, idempotent, and matches every functional requirement

This approach is explicitly allowed under “any mix” and “Local JSON files” guidelines.

## Data Quality Controls

* No hallucination of missing data.
* Missing fields added to `questions_or_unknowns`.
* Unknowns automatically cleaned when resolved.
* Deterministic regex-based extraction.

---

## Limitations

* Regex-based extraction may miss complex phrasing.
* Timezone detection not automated.
* Does not perform NLP entity classification.
* Transfer routing logic assumes structured onboarding updates.

---

## Future Improvements

* NLP-based entity recognition
* Web UI dashboard
* Diff visualizer
* API integration
* Automatic timezone detection
* Dynamic prompt generation with routing rules
* Automated task tracker creation
* Full field population from onboarding text

---

## Author

Clara AI Assignment Submission