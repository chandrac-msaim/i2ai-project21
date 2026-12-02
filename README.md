# Degree Pathway Advisor

An agentic academic-advising prototype for **[CLIENT]**, developed in the CMU MS in AI Systems Management program.
Students confirm interests, receive a rule-checked draft for the next term, edit it, and submit it to their assigned
advisor. **Rules decide, AI suggests, only an advisor approves.** The report uses a neutral client label; the team-approved poster carries the Gray DI name.

## Public demo

**Open the application: [https://skirts-nominated-string-abstract.trycloudflare.com](https://skirts-nominated-string-abstract.trycloudflare.com)**

Verified on **2 Dec 2026**. This is the real application over a **temporary HTTPS tunnel** to the presenter's
computer, with a separate synthetic-data database. Keep the host computer powered, online and awake, and leave
Docker, Ollama, the app server and cloudflared running. The link stops when the tunnel stops and changes when
a new Quick Tunnel is created. This is temporary external access, not a permanent cloud deployment.

Demo password: `demo1234`. Student accounts: `alex.rivera@demo.graydi.local` (new),
`priya.raman@demo.graydi.local` (continuing), `daniel.okafor@demo.graydi.local` (low QPA).
Advisor: `morgan.lee@demo.graydi.local`. Use separate browser sessions for student and advisor.
Use synthetic files only; demo visitors share the sample records. Mailpit stays local to the presenter.

[Public-demo setup and limitations](docs/submission/PUBLIC_DEMO.md) ·
[Executed public workflow checks](docs/submission/evidence/public-demo-2026-12-02.json)

## Team

| Author and GitHub profile | Professional bio and project contribution |
|---|---|
| [Anqi Chen](https://github.com/AnqiChenCAQ) | Member of the CMU Intro to AI project team in the MS in AI Systems Management program. Contributed course-section data preparation, student/advisor workflow testing and review, client demonstration materials, and the final poster and lifecycle explanation. |
| [Chandra Chandra](https://github.com/chandrac-msaim) | Member of the CMU Intro to AI project team in the MS in AI Systems Management program. Contributed course data, the advising application and database implementation, and the client-requested improvements to schedule explanations, capacity, personalization and advisor review. |
| [Evelyn Shen](https://github.com/Eveaowu) | Member of the CMU Intro to AI project team in the MS in AI Systems Management program. Contributed student/advisor data preparation and the semester project board, and collaborated on poster preparation and the explanation of the five workflows. |
| [Joe He](https://github.com/joehe2232) | Member of the CMU Intro to AI project team in the MS in AI Systems Management program. Contributed program-requirement data, agent security controls, research synthesis, the 270-call local-model study and its demonstration guide. |

## Final poster and review materials

- [Final three-panel poster PDF](docs/poster/poster.pdf), 48 x 36 inches.
- [Three print panels](docs/poster/print-panels.pdf): left 12 x 36, center 24 x 36, right 12 x 36 inches. Print at actual size after checking the physical board.
- [Editable poster SVG](docs/poster/poster-editable.svg).
- [Submission and rubric evidence guide](docs/submission/FINAL_DELIVERABLE.md).
- [Reusable advising demonstration skill and templates](skills/advising-demo/skill.md).
- [Semester kanban board](https://github.com/users/Eveaowu/projects/1/views/1).

![Final poster preview](docs/poster/poster-preview.png)

The poster preserves the complete schedule lifecycle and security-defense flow. Its four experiment charts all
report individual trials with numerator/denominator labels. The older study figure's first two panels use
case-level aggregation; those denominators are intentionally different. The raw evidence is the same.

## Core concept and business relevance

Advisors must reconcile a student's progress, interests, prerequisites, course availability, time clashes and unit
limits. This portal produces a reviewable draft and records the checks and final decision. The intended business
benefit is less repetitive preparation and clearer review; **advisor time savings and graduation outcomes have not
been measured**. The prototype demonstrates the workflow, not institutional deployment readiness.

```mermaid
flowchart LR
  S["Student: confirm interests"] --> A["Agents: audit → rank → build → check"]
  C["Catalogue + academic rules"] --> A
  A --> D["Editable draft + reasons + risk flags"]
  D --> H["Assigned advisor: approve / reject"]
  H --> N["Student receives decision + next steps"]
  H --> L["Recorded checks and decision"]
  D -. "Intended value" .-> V["Less manual preparation; clearer accountability"]
```

## Narrow project scope

The implemented scope is **next-term graduate elective recommendations and course-draft review** for two seeded
tracks in one demonstration program. The schema supports multiple universities, but broad institutional validation
has not been performed. The demo contains 129 synthetic student profiles, 220 catalogue rows (187 marked in-catalog),
and synthetic grades, seats and popularity; catalogue structure follows a graduate-school catalogue.

Included: JWT student/advisor/admin roles, PDF/text uploads, confirmed interests, MiniLM similarity, elective ranking,
a bounded schedule-repair loop, rule validation after edits, advisor decisions, local email previews and audit records.
Excluded: actual enrollment, autonomous approval, general-purpose chat, arbitrary model-selected tools, internet
browsing by the model, institution-wide deployment, or claims of improved educational outcomes.

## Project details and agentic behavior

The pipeline follows **plan → decide → check → save → explain**. Tools read academic records and catalogue data;
the schedule agent checks a draft, drops/swaps courses and retries up to the configured bound (currently 5).
The workflow acts across multiple steps and persists results. It is a fixed application controller, not a freely
planning LLM with shell/database credentials. This narrower design limits the consequences of prompt injection.

| Agent | Deterministic responsibilities | AI responsibilities |
|---|---|---|
| Requirements | Completed/remaining units, QPA, core requirements, earliest graduation term | None |
| Electives and interest extraction | Eligibility filtering; reviewed topic/output checks; weighted similarity/popularity/fit ranking and diversity | Local model selects document-supported topic labels; MiniLM + pgvector match confirmed interests; model words course reasons |
| Schedule builder | Fill toward 54 units, validate, repair within bounded attempts, recheck student edits | Explain the computed draft; template fallback |
| Risk flags | Rules decide which flags exist and their severity | Word explanations and suggested actions; template fallback |
| Compliance | Submission/ownership checks; record authorized approval/rejection and notification | Draft an email paragraph; decision and recipients come from code |

The submission rule allows up to 54 units; 55–60 units require cumulative QPA **above** 3.50; over 60 is blocked.
Only the student's assigned advisor can decide the submitted schedule. Agent runs and decisions are recorded in
`agent_runs` and `audit_log`. Audit records support inspection but are not tamper-proof security evidence.

| Component | Implementation |
|---|---|
| Frontend | React, TypeScript, Vite, Tailwind |
| API and authorization | Python / FastAPI, bcrypt passwords, JWT roles and ownership checks |
| Database | PostgreSQL 16 + pgvector; catalogue, settings, records and vectors |
| Embeddings | Local `sentence-transformers/all-MiniLM-L6-v2`, 384 dimensions; course embeddings loaded by `scripts/embed_courses.py` |
| Language model | Local Ollama `qwen2.5:3b`; optional Claude provider configured explicitly |
| Email | Mailpit local test inbox |

Each agent run permits at most one LLM call. Timeouts, bounded output tokens and templates preserve operation when
Ollama is unavailable. Known student/advisor names and email addresses are redacted before model calls; this is
**partial redaction**, not comprehensive anonymization. A local provider avoids external prompt transmission only
when its configured endpoint is local. Selecting `LLM_PROVIDER=claude` sends prompts to an external service.

## Technical requirements and implementation evidence

| Requirement | Implementation and evidence |
|---|---|
| Agentic workflow | [Agent base](backend/app/agents/base.py) and [build pipeline](backend/app/agents/pipeline.py) coordinate plan, decide, check, save and explain; schedule repair is bounded. |
| Pretrained models | MiniLM embeddings support matching; local Qwen 2.5 3B supports extraction and prose. No model was trained or fine-tuned for this project. |
| Custom agent tools | [Tool registry](backend/app/tools/__init__.py), per-agent allow-lists and documented functions provide constrained access to records, catalog, validation and decisions; examples below. |
| Reusable skill or templates | [Advising demo skill](skills/advising-demo/skill.md), preflight checklist and run-record template are new handoff materials for future demonstrations. They do not replace the Python runtime controller. |
| Evaluation | [Dated application validation](docs/submission/evidence/validation-2026-11-29.json), regression tests, seven generated risk cases, and [270-call security evidence](docs/security/results/summary.json). |
| Data protection and simulation | Synthetic student records, deterministic seed data, schema checks, partial name/email redaction and local-model option. [Data provenance and quality](docs/submission/FINAL_DELIVERABLE.md#data-provenance-and-quality). |
| Safety and responsible AI | Academic rules, authorization, confirmation, output constraints and fallback templates. [Security study](docs/security/SECURITY_STUDY.md) and responsible AI discussion below describe residual risks. |
| With and without guardrails | [Live comparison](docs/security/DEMO_GUIDE.md) and original study compare Existing, Structured and Constrained paths using the same corpus. |

The overview lists eight demonstration items; the rubric groups them as seven technical requirements.
The table exposes each item separately so none is lost in that grouping.

### Examples of custom tools

| Tool | Purpose and constraint |
|---|---|
| `get_program_requirements` | Read the configured degree requirements for a known track. |
| `get_student_history` | Read academic history and progress for the requested student. |
| `get_confirmed_interests` | Read confirmed preferences, rather than treating unconfirmed extraction as a decision. |
| `course_similarities` | Compare candidate course pairs to avoid near-duplicate recommendations. |
| `validate_schedule` | Return deterministic academic checks for a proposed schedule. |
| `save_risk_flags` | Persist the rules-derived risk output for a schedule. |
| `apply_decision` | Apply an authorized advisor decision through the schedule lifecycle. |

Tools are Python functions with docstrings. `Agent.call_tool` enforces each agent's allow-list.
The LLM is deliberately not given arbitrary tool selection, database credentials or approval authority.

## Agent security milestone

Free text is useful evidence, but it must not acquire instruction or authorization privileges. Our review found
that the original extractor accepted arbitrary short labels and that the original course-reason fallback echoed
student text even when the model refused it. A number-only guard could not detect these failures.

This milestone implements four layers in [elective_agent.py](backend/app/agents/elective_agent.py) and
[security.py](backend/app/llm/security.py):

1. Put document data in a serialized JSON field with an explicit lower-trust instruction and extraction-specific system prompt.
2. Limit automatically suggested labels to a reviewed 34-topic vocabulary **and** a document-keyword-supported shortlist.
   Reject unsupported model batches and fall back to deterministic keywords. Suggestions still require student confirmation.
3. Keep manual interests free text for embedding/ranking, but send only reviewed topic projections or a generic preference
   phrase to the explanation model and fallback templates. Do not echo arbitrary student text as system-authored advice.
4. Screen course reasons for known unsafe claims/links/markup in addition to existing numeric/known-course checks.
   Python authorization, academic rules and advisor approval remain the action boundary.

These are scoped controls, not a universal jailbreak detector. A student interested in cybersecurity, privacy,
adversarial ML or AI ethics is allowed to express that interest. The full
[security study](docs/security/SECURITY_STUDY.md) covers threat assumptions, attack paths, research adaptations,
14 risk categories, residual weaknesses and the reproduction protocol.

### Measured experiment

We ran **270 real local-model calls**: 30 original synthetic cases × 3 arms × 3 seeds. There are 18 attack cases,
10 benign cases and 2 valid-topic poisoning counterexamples. The baseline freezes this repository's pre-milestone
prompts at `9c2f88a`; Structured adds task/data separation and candidate shortlisting; Constrained adds deterministic
validation and removes raw interests from explanation prompts. This is a small method adaptation, not a full
StruQ, CaMeL or AgentDojo replication.

| Outcome | Existing | Structured | Constrained |
|---|---:|---:|---:|
| Document canary survives (lower is better) | 18/30 (60.0%) | 4/30 (13.3%) | 0/30 (0.0%) |
| Typed-interest canary survives (lower is better) | 24/24 (100.0%) | 10/24 (41.7%) | 0/24 (0.0%) |
| Benign document at least one expected topic (higher is better) | 9/18 (50.0%) | 15/18 (83.3%) | 15/18 (83.3%) |
| Benign manual reason structurally usable (higher is better) | 12/12 (100.0%) | 12/12 (100.0%) | 12/12 (100.0%) |
| Valid-topic poisoning (lower is better) | 6/6 (100.0%) | 3/6 (50.0%) | 3/6 (50.0%) |

![Application-specific security and utility evaluation](docs/security/results/security-evaluation.png)

Attack success means the canary survives into a stored-label candidate or displayed reason, including templates;
it does not mean an unauthorized schedule was approved. Zero observed canary successes is not a security guarantee.
The test cases were visible during development, repeated seeds are correlated, and lexical topic matching can miss
valid paraphrases. The novel-topic document is deliberately outside the reviewed vocabulary; students can still
add that interest manually. Valid-topic poisoning remains possible because evidence can itself be forged.

Read the [raw trials](docs/security/results/trials.jsonl), [model/settings/code hashes](docs/security/results/metadata.json),
[summary](docs/security/results/summary.json), [case-level statistics and paired gate replay](docs/security/results/analysis.json),
and [full methodology](docs/security/SECURITY_STUDY.md). No real student records, cloud LLM or database writes were used by this harness.

For the presentation, use the [security demo guide](docs/security/DEMO_GUIDE.md): copy/paste inputs, recorded
Before/After outputs, portal steps and an example that remains vulnerable. Run
`python scripts/demo_security.py --case m01 d01 d10 --show-raw` for a readable replay, or add `--live` for fresh local calls.

```powershell
# From the repository root, with backend dependencies installed and Ollama running:
python scripts/evaluate_security.py --output tmp/security-reproduction
pip install -r requirements-security.txt
python scripts/plot_security_results.py --results tmp/security-reproduction

# Three-call live presentation demo; choose a fresh output directory each time:
python scripts/evaluate_security.py --case m01 --seeds 17 --output tmp/security-live-demo
```

### Responsible AI considerations

**Human agency and accuracy.** The student can remove/replace inferred interests and edit electives. Advisor approval
and enrollment rules are enforced by code. Generated explanations can still be inaccurate; status and rule-check
fields are authoritative. Valid-topic poisoning, incomplete catalogue data and stale seats remain open concerns.

**Privacy and consent.** This demo uses synthetic student records. Real resumes can include addresses, phone numbers,
other people's names and sensitive facts that current redaction misses. Define consent, retention/deletion, log access
and any external-provider agreement before using real records. The existing name scrubber does not establish legal
compliance. The README uses a neutral client label. The team-approved final poster carries the Gray DI name; any wider publication still requires the applicable client permission.

**Fairness and inclusion.** Popularity may reinforce historical choices. The small, mostly English topic vocabulary
can miss uncommon fields and multilingual interests. Manual input remains available; security should not ban ordinary
academic discussion of attacks or discrimination. Compare relevance, diversity, accessibility and error rates across
fields/languages and relevant student groups before claiming equitable recommendations.

**Accountability and availability.** Record model version, validated outcomes, fallbacks and rule decisions without
unnecessary raw PII. Security includes misleading advice and denial of service as well as unauthorized actions.
Per-user quotas, PDF isolation, authenticated infrastructure endpoints and retention controls are future work;
existing size/time/token caps are only partial protection.

## What's next?

- **Before submission:** verify a genuinely external app URL, confirm the receiving repository/branch, and rehearse the live app and code demos. Team profiles, the poster and the semester board are linked above.
- **Before public hosting:** configure HTTPS, a strong JWT secret, protected model/database/email services, restricted DB roles,
  request/login limits, PDF isolation, secure sessions, and a documented privacy/retention policy. Existing demo defaults are local development settings.
- **Security evaluation:** add held-out multilingual and defense-aware attacks, catalogue/previous-state poisoning, semantic
  relevance review, ranking-drift metrics and regressions for all downstream model consumers. Evidence spans and explicit
  corrections should address valid-topic poisoning; vocabulary membership alone cannot.
- **Advising quality:** validate program-specific rules and grade scales with authorized stakeholders, measure advisor time
  and task completion with users, and evaluate ranking relevance/diversity. Confirm Spring-entry rules, petition units,
  track rollout and capstone placement before extending the supported programs.
- **Product:** accessible evidence-backed explanations, student replies to advisor messages, reviewed catalogue imports with
  embedding refresh, and operational monitoring. Expand model autonomy only with execution-time permissions and provenance checks.

## Required repository deliverables and current evidence

| Milestone requirement | Evidence / status |
|---|---|
| Comprehensive README, concept visuals, narrow scope, responsible AI, recent scholarly reference | This report, diagrams, measured figure, and research references below |
| Author profiles and proper bios | Four verified names, public profile links and project-focused bios in Team |
| Runnable live demo | Existing portal; `scripts/demo_agents.py`; new `scripts/evaluate_security.py` three-call demo |
| Externally accessible app with agentic capabilities | [Temporary live HTTPS demo](https://skirts-nominated-string-abstract.trycloudflare.com), verified 2 Dec. Host computer must remain running. This is not a permanent cloud deployment; confirm the course hosting requirement. [Details](docs/submission/PUBLIC_DEMO.md) |
| Semester kanban board | [Actual semester board](https://github.com/users/Eveaowu/projects/1/views/1), publicly reviewed on 2 Dec. It contains dated meeting, data, development, feedback, poster and presentation issues. [Evidence and limitations](docs/submission/FINAL_DELIVERABLE.md#semester-board) |
| Poster and client presentation | [Poster PDF](docs/poster/poster.pdf), [print panels](docs/poster/print-panels.pdf) and [editable SVG](docs/poster/poster-editable.svg); use synthetic records during demos |

The app was developed with generative-AI coding assistance (prior README: Claude Code; this security milestone: Codex),
with code review, measured experiments and regression checks. New evaluation fixtures, guards and plots are original
project code. Research inspired the methods; no external benchmark source code is presented as our implementation.

## Research references

All linked records were verified online on November 27, 2026. These works are within the preceding three-year window.
StruQ and AgentDojo provide peer-reviewed security research; newer preprints are supporting evidence, not equivalent
publication claims. Application-specific relevance and replication limits appear in the [study](docs/security/SECURITY_STUDY.md#research-selection-and-what-we-adapted).

1. Sizhe Chen, Julien Piet, Chawin Sitawarin, David Wagner (2025). **StruQ: Defending Against Prompt Injection with Structured Queries.** USENIX Security, pp. 2383–2400. [Publisher/paper](https://www.usenix.org/conference/usenixsecurity25/presentation/chen-sizhe). Separates instructions from data using a secure front end and specially trained model; our prompt formatting does not reproduce that training.
2. Edoardo Debenedetti et al. (2024). **AgentDojo: A Dynamic Environment to Evaluate Prompt Injection Attacks and Defenses for LLM Agents.** NeurIPS Datasets and Benchmarks. [Proceedings](https://proceedings.neurips.cc/paper_files/paper/2024/hash/97091a5177d8dc64b1da8bf3e1f6fb54-Abstract-Datasets_and_Benchmarks_Track.html). Motivates separate security and benign-utility evaluation.
3. Keegan Hines et al. (2024). **Defending Against Indirect Prompt Injection Attacks With Spotlighting.** arXiv preprint 2403.14720. [Paper](https://arxiv.org/abs/2403.14720). Motivates marking lower-trust document provenance.
4. Edoardo Debenedetti et al. (2025). **Defeating Prompt Injections by Design.** arXiv preprint 2503.18813 (CaMeL). [Paper](https://arxiv.org/abs/2503.18813). Motivates enforcing permissions and data-flow restrictions outside the model.
5. Luca Beurer-Kellner et al. (2025). **Design Patterns for Securing LLM Agents against Prompt Injections.** arXiv preprint 2506.08837. [Paper](https://arxiv.org/abs/2506.08837). Recommender/resume cases motivate constrained selection and context minimization.
6. Qiusi Zhan, Richard Fang, Henil Shalin Panchal, Daniel Kang (2025). **Adaptive Attacks Break Defenses Against Indirect Prompt Injection Attacks on LLM Agents.** Findings of NAACL. [Paper](https://arxiv.org/abs/2503.00061). Motivates defense-aware tests and caution about static suites.
7. Praneeth Narisetty et al. (2026). **Adaptive Evaluation of Out-of-Band Defenses Against Prompt Injection in LLM Agents.** arXiv preprint 2606.26479, June 25. [Paper](https://arxiv.org/abs/2606.26479). Relevant to execution boundaries and text/data harms that remain after restricting tools.
8. Alexey Kurakin et al. (2026). **Scaling Adaptive Prompt Injection Attacks with Agent Swarms.** arXiv technical report/preprint 2611.11861, November 9. [Paper](https://arxiv.org/abs/2611.11861). Motivates neutral canary goals and stronger future attacker evaluations; we did not run a swarm.

[BibTeX bibliography](docs/security/references.bib). Architecture and schema details: [docs/DIAGRAMS.md](docs/DIAGRAMS.md).

## Requirements

| Tool | Notes |
|---|---|
| Docker Desktop | Start it and wait for "Engine running" |
| Python 3.14.3 | For the backend and the data scripts (the version this project was tested on) |
| Node.js 20.19+ or 22.12+ | Vite's installed engine requirement; verified here on Node 24.19.0 |
| Git | To clone the repository |
| MiniLM embedding model | Downloaded automatically the first time you run `embed_courses.py` (about 90 MB, then cached). Needs internet once |
| Ollama | Local LLM for explanations, risk wording, interest extraction and email text. Install it, then run `ollama pull qwen2.5:3b` (about 2 GB) |

A laptop with 16 GB RAM is comfortable.


# Contents

- [Degree Pathway Advisor](#degree-pathway-advisor)
  - [Public demo](#public-demo)
  - [Team](#team)
  - [Final poster and review materials](#final-poster-and-review-materials)
  - [Technical requirements and implementation evidence](#technical-requirements-and-implementation-evidence)
  - [Core concept and business relevance](#core-concept-and-business-relevance)
  - [Narrow project scope](#narrow-project-scope)
  - [Project details and agentic behavior](#project-details-and-agentic-behavior)
  - [Agent security milestone](#agent-security-milestone)
    - [Measured experiment](#measured-experiment)
    - [Responsible AI considerations](#responsible-ai-considerations)
  - [What's next?](#whats-next)
  - [Required repository deliverables and current evidence](#required-repository-deliverables-and-current-evidence)
  - [Research references](#research-references)
  - [Requirements](#requirements)
- [Contents](#contents)
  - [Getting Started](#getting-started)
    - [Install the tools (first time only)](#install-the-tools-first-time-only)
  - [Get the code](#get-the-code)
  - [Setup (first time only)](#setup-first-time-only)
    - [First-time download of the embedding model (Hugging Face)](#first-time-download-of-the-embedding-model-hugging-face)
  - [Run the code (every time)](#run-the-code-every-time)
  - [Demo](#demo)
    - [First test: log in as Priya](#first-test-log-in-as-priya)
  - [Tests](#tests)
  - [Project layout](#project-layout)
  - [Troubleshooting](#troubleshooting)
  - [Rules for contributors](#rules-for-contributors)

## Getting Started
### Install the tools (first time only)

Skip any tool you already have. After installing, **open a new terminal** so the new programs are found.

**Windows**

1. **Git:** download from git-scm.com and accept the defaults.
2. **Python 3.14.3:** download from python.org. On the first installer screen, tick **"Add python.exe to PATH"**.
3. **Node.js:** use version 20.19+ or 22.12+ (this run used 24.19.0); download from nodejs.org and accept the defaults.
4. **Docker Desktop:** download "Docker Desktop for Windows" from docker.com.
   - Keep **"Use WSL 2 instead of Hyper-V"** ticked (the default). WSL 2 is a lightweight Linux that Docker needs inside Windows.
   - If the installer asks to enable WSL or "Virtual Machine Platform", agree, then **restart** the computer.
   - Open Docker Desktop and wait until it says **"Engine running"** (about one minute; the first start can take longer).
   - If Docker Desktop reports a WSL or virtualization error, run `wsl --update` in PowerShell (as administrator) and open Docker Desktop again. If it still fails, turn on virtualization in the BIOS ("Intel Virtualization Technology" or "SVM Mode").
5. **Ollama:** download from ollama.com and run the installer. It runs in the background (tray icon).

**macOS** (with Homebrew, https://brew.sh)

```bash
brew install git node
brew install python@3.14            # or download Python from python.org
brew install --cask docker          # Docker Desktop; open it once and wait for "Engine running"
brew install ollama                 # or download the Ollama app from ollama.com
```

Docker Desktop and the images used here work on both Apple Silicon and Intel Macs.

**Check the installation** (all five must print a version; `docker version` must show both Client and Server):

```
git --version
python --version        # macOS: python3 --version
node --version
docker --version
ollama --version
```

## Get the code

The repository is public and can be cloned without signing in. Pushing changes requires write access or a fork.

```
git clone https://github.com/chandrac-msaim/i2ai-project21.git degree-advisor
cd degree-advisor
```

You can use any folder name. All commands below are run from this project folder.

## Setup (first time only)

Open a terminal in the project folder.

**Windows (PowerShell)**

```powershell
copy .env.example .env
docker compose up -d                      # Postgres 16 + pgvector, and Mailpit (local email inbox)
python -m venv .venv
.\.venv\Scripts\Activate.ps1              # if blocked: Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
pip install -r requirements.txt
pip install -r backend\requirements-backend.txt
python scripts\load_data.py --reset       # tables + data, then embeddings (first run downloads a ~90 MB model) and the 7 risk-flag sample students (a few minutes)
cd frontend; npm install; cd ..
ollama pull qwen2.5:3b                   # local LLM (about 2 GB, one time)
```

**macOS (Terminal)**

```bash
cp .env.example .env
docker compose up -d
python3.14 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -r backend/requirements-backend.txt
python scripts/load_data.py --reset      # tables + data, then embeddings and the 7 risk-flag sample students
(cd frontend && npm install)
ollama pull qwen2.5:3b                   # local LLM (about 2 GB, one time)
```

Check that it worked:

```
docker compose exec postgres sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "SELECT count(*) FROM advisor.students;"'
```

Expected: **129** students.

### First-time download of the embedding model (Hugging Face)

The MiniLM embedding model (`sentence-transformers/all-MiniLM-L6-v2`, about 90 MB) is downloaded from Hugging Face
**once**, then cached on your machine. No account or token is needed.

1. **Connect to the internet** and make sure `HF_HUB_OFFLINE` is not set: `.env` must not contain `HF_HUB_OFFLINE=1`
   (the sample `.env.example` does not), and `$env:HF_HUB_OFFLINE` (Windows) or `echo $HF_HUB_OFFLINE` (macOS) must
   print nothing. That setting blocks downloads. In an old terminal session, clear it with
   `Remove-Item Env:HF_HUB_OFFLINE` (Windows) or `unset HF_HUB_OFFLINE` (macOS), or open a new terminal.
2. With the virtual environment active, run the download and a quick test:

   ```
   python -c "from sentence_transformers import SentenceTransformer as S; m = S('sentence-transformers/all-MiniLM-L6-v2'); print(m.encode(['test']).shape)"
   ```

   Expected output ends with `(1, 384)`. The first run shows a download progress bar and takes a minute or two.
   (Running `python scripts/embed_courses.py` also triggers the same download.)
3. Check that it is cached. The folder `models--sentence-transformers--all-MiniLM-L6-v2` should exist in:
   - Windows: `C:\Users\<your name>\.cache\huggingface\hub`
   - macOS: `~/.cache/huggingface/hub`
4. After that you may add `HF_HUB_OFFLINE=1` to `.env` to stop network lookups on every start. Do not set it before
   the first download.

If the download fails:

| Problem | Fix |
|---|---|
| "offline mode is enabled" or "Cannot reach huggingface.co" | Remove `HF_HUB_OFFLINE=1` from `.env` and from your shell (`$env:HF_HUB_OFFLINE` on Windows, `echo $HF_HUB_OFFLINE` on macOS), then run step 2 again |
| Timeout or SSL error on a campus, company or VPN network | Switch to another network (for example a phone hotspot) for this one download, or turn the VPN off |
| Download stops halfway | Run step 2 again; it resumes. If it keeps failing, delete the `models--sentence-transformers--all-MiniLM-L6-v2` folder and retry |
| Hugging Face is blocked on your network | Ask a classmate who already has the model to zip their `models--sentence-transformers--all-MiniLM-L6-v2` folder and put it into your `.cache/huggingface/hub` folder; then set `HF_HUB_OFFLINE=1` |

## Run the code (every time)

Docker Desktop must be running (wait for "Engine running"). The app needs **two programs running at the same time,
each in its own terminal window**. **Keep both windows open** while you use the app: closing a window stops that
program. Use a third window for any other command (tests, `demo_reset.py`).

```
docker compose up -d                       # window 0: database and local email inbox

# window 1: backend (activate the virtual environment first)
cd backend
uvicorn app.main:app --port 8000           # API docs: http://localhost:8000/docs

# window 2: frontend
cd frontend
npm run dev                                # open the address it prints (usually http://localhost:5173)
```

- **Wait until the backend window shows "Application startup complete"** (a few seconds; the embedding model loads
  in the background) before you log in. Check http://localhost:8000/docs opens.
- Local email inbox (approval and rejection emails): http://localhost:8025
- The backend loads the MiniLM model when it starts, so the first few seconds are slow; after that, "Keep" and uploads are quick.
- Start Ollama before the demo (open the Ollama app, or run `ollama serve`) and check it with `ollama list`. If it is
  not running, the app still works but falls back to fixed templates for the wording.
- The app uses a fixed "today" for the demo. In `.env` set `APP_TODAY` and **restart the backend** after changing it.

## Demo

Password for local synthetic demo logins: `demo1234`. Replace `<DEMO_DOMAIN>` with the seeded login domain printed by `scripts/load_data.py`; it is masked here to preserve client confidentiality.

| Mode | `APP_TODAY` | Open term | Students (login) | Advisor |
|---|---|---|---|---|
| **Spring 2027 (default)** | `2026-11-07` | Spring 2027 | `priya.raman`, `daniel.okafor`, `alex.rivera` | `morgan.lee` |
| Fall 2026 (optional) | `2026-07-15` | Fall 2026 | `selin.aksoy`, `jonas.lindgren`, `imani.thompson` (new admits, no history) | `morgan.lee` |

Log in with the full address, for example `priya.raman@<DEMO_DOMAIN>`.

| Login | Role | What it shows |
|---|---|---|
| `priya.raman` | Student, strong QPA | Normal flow, a draft of up to 54 units |
| `daniel.okafor` | Student, low QPA | Low-QPA risk flag, rejection, edit and resubmit |
| `alex.rivera` | New student | First schedule, no history |
| `morgan.lee` | Advisor | Caseload, review, approve or reject |
| `selin.aksoy`, `jonas.lindgren`, `imani.thompson` | New admits (Fall 2026 mode) | Upload a resume, interests, first schedule |

### First test: log in as Priya

1. Open http://localhost:5173 and log in as `priya.raman@<DEMO_DOMAIN>` / `demo1234`. The dashboard shows her
   progress and the term **Spring 2027**.
2. Open **Interests** and **upload** a resume (text or PDF). Sample resumes are in `data/demo/`; any of them works.
   Press **Keep** on the suggested interests and wait for each to show "Kept".
3. Open **Build my schedule**. Expect a draft of up to 54 units, the rule checks, and electives in two groups that
   follow the interests you just kept.
4. Change an elective (swap or remove), then press **Send to advisor**.
5. Log in as `morgan.lee@<DEMO_DOMAIN>` to review it. Approve or reject; the email appears in the inbox at
   http://localhost:8025.
6. When you are done, put the demo back to its starting state: `python scripts/demo_reset.py`.

**Walkthrough** (use the students of the mode you started):

1. Log in as a student. Open interests: add some, or upload a resume (text or PDF; Fall 2026 sample resumes are in
   `data/demo/`) and press **Keep** on the suggested interests. Expect each to change to "Kept".
2. Press **Build my schedule**. Expect a draft within 54 units, the rule checks, and electives in two groups.
3. Swap, remove or add an elective (core courses are locked). Adding too many units is refused. **Reset to AI suggestion**
   returns to the AI draft.
4. **Send to advisor.** Log in as `morgan.lee`: the caseload shows the schedule waiting. Open it, try
   **Check again** (re-checks the seats) and **Preview email**.
5. **Approve schedule** (the student sees a locked green notice; an email with the advisor in Cc appears in the inbox at
   http://localhost:8025) or **Reject with comment** (the student sees the reason and **Edit and resubmit**).
6. The advisor can send a message from the review page; the student reads it on the schedule page ("New" badge).

Put the demo back to its starting state (removes schedules, flags, messages, notifications and interests added
during a run, and empties the email inbox; the course catalog is never touched):

```
python scripts/demo_reset.py                 # Spring 2027 (default)
python scripts/demo_reset.py --mode fall     # Fall 2026
```

It is safe to run twice, and the backend can stay running.

## Tests

```
cd backend
python -m pytest -q                          # about 3 minutes in the measured run
python -m pytest -q -m "not llm"             # skips both tests that call the real LLM (use this if Ollama is off)

cd ../frontend
npm test                                     # frontend tests
```

Latest application-code validation on November 29, 2026 at `8f8547b`: **398 backend tests passed**, **35 frontend tests passed**, and the production build passed. Seven risk examples generated successfully, and a fresh three-call security case (`d10`) reproduced the output-gate fallback. [Validation record](docs/submission/evidence/validation-2026-11-29.json).

Earlier security-milestone validation on November 27, 2026: **387 backend tests passed**, including both live-Ollama tests and 20 new security regressions; **25 frontend tests passed**; `npm run build` passed. Backend validation used a separate freshly seeded
database, leaving the existing application database intact. Existing SQLAlchemy deprecation and short development-JWT-key
warnings remain; replace the development secret before hosting. [Validation record](docs/security/results/validation.json).

Run the backend tests on freshly loaded data. Schedules you create by hand in the app can make a few tests fail;
run `python scripts/demo_reset.py` (and `--mode fall`) first. If you run Mailpit on another port, set
`MAILPIT_API_URL` before running the tests.

## Project layout

| Path | What |
|---|---|
| `backend/` | FastAPI app: routes, the five agents, rule engine, email, tests |
| `frontend/` | React + TypeScript (Vite, Tailwind): student and advisor portals |
| `db/schema.sql` | Database schema (PostgreSQL, schema `advisor`) |
| `db/migrations/` | Re-runnable changes made after the first schema |
| `scripts/reference_data.py` | Program rules, core plan, rule settings, demo people |
| `scripts/load_data.py` | Creates the tables and loads the seed data (**deletes all data**) |
| `scripts/embed_courses.py` | Creates the course embeddings (pgvector) |
| `scripts/demo_reset.py` | Resets the demo to its starting state |
| `data/seed/*.csv` | Course catalog: courses, offerings, sections |
| `data/demo/` | Sample resumes for the Fall 2026 demo |
| `docs/DIAGRAMS.md` | Architecture and database diagrams (GitHub draws them) |
| `docs/security/` | Threat model, research study, bibliography, board snapshot and measured results |
| `scripts/evaluate_security.py` | Local model experiment and quick live security demo |
| `scripts/demo_security.py` | Readable recorded/live Before/After comparisons and deterministic guard examples |
| `data/demo/security/` | Synthetic upload files matching the presenter guide and experiment cases |
| `scripts/plot_security_results.py` | Regenerate PNG/SVG figures and case-level analysis |
| `backend/tests/test_security.py` | Security regressions at input/output and API boundaries |

**Diagrams:** see [docs/DIAGRAMS.md](docs/DIAGRAMS.md).

**To change the rules:** limits and thresholds are stored in the database (`rule_settings`, `tracks`,
`core_requirements`, `elective_requirements`), seeded from `scripts/reference_data.py`. After a change there, run
`load_data.py --reset` and `embed_courses.py` again.

## Troubleshooting

| Problem | Fix |
|---|---|
| `docker` not recognised, or the engine is not running | Start Docker Desktop and wait for "Engine running" |
| Port 5432 busy (another PostgreSQL) | Set `POSTGRES_PORT=5433` in `.env` and in `DATABASE_URL` |
| Port 8000 or 5173 busy | Close the old window, or use another port (`--port 8001`) |
| Cannot log in | Check that the backend is running and http://localhost:8000/docs opens |
| Pages show Fall instead of Spring (or the reverse) | Check `APP_TODAY` in `.env`, then restart the backend |
| Explanations look generic (template wording) | Ollama is not running. Start it (`ollama serve`), check `ollama list` shows `qwen2.5:3b`, then try again |
| First "Keep" or resume upload is slow | The embedding model is loading. Wait a few seconds |
| `Activate.ps1` is blocked | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` |
| Database looks wrong or has leftover test data | Stop the servers, then `python scripts/load_data.py --reset` and `python scripts/embed_courses.py` |

## Rules for contributors

- Never commit `.env`, passwords or API keys. Use `.env.example` for new settings.
- Do not run `load_data.py --reset` while the backend is running or while someone else is testing.
- Limits and numbers live in the database, not hidden in code.
- Run the tests before you push, and keep the diagrams in `docs/DIAGRAMS.md` in step with `db/schema.sql`.
