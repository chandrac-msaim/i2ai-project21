# Team Project 3 Final Deliverable

Team 21 presents a working next-term academic-advising prototype. Students confirm preferences, edit a
rule-checked draft and submit it. Assigned advisors review academic risks and approve or reject the plan.
The system supports preparation and review; actual enrollment and measured institutional outcomes remain
outside the prototype scope.

## Submission links

- Application code and comprehensive report: [repository README](../../README.md).
- Final poster: [PDF](../poster/poster.pdf), [editable SVG](../poster/poster-editable.svg),
  [print panels](../poster/print-panels.pdf).
- Live code entry point: [`scripts/demo_security.py`](../../scripts/demo_security.py).
- Agent pipeline code demo: [`scripts/demo_agents.py`](../../scripts/demo_agents.py).
- Research, methods and raw results: [security study](../security/SECURITY_STUDY.md).
- Future-use skill and templates: [advising-demo](../../skills/advising-demo/skill.md).
- Semester board: [i2ai GrayDI Project](https://github.com/users/Eveaowu/projects/1/views/1).
- [Temporary public HTTPS demo](https://skirts-nominated-string-abstract.trycloudflare.com); [setup and limits](PUBLIC_DEMO.md).
- Local development app: `http://localhost:5173`; local email inbox: `http://localhost:8025`.

**Temporary external access was verified on 2 Dec 2026.** The real application is reachable through the linked
HTTPS tunnel while the presenter's computer and services stay online. This is not permanent cloud hosting.
Confirm whether temporary access meets the course's externally hosted app requirement before marking that
criterion fully satisfied. No paid service was purchased.

## Four presentation parts

1. **Problem, business value and data.** Explain the repeated reconciliation work in advising, intended reduction
   in manual preparation, and clearer review. State that time savings have not been measured. Discuss access
   to program data, integration, adoption, model operating costs and deployment as practical challenges.
2. **Five workflows and student planning.** Show degree progress, confirmed interests and one draft/edit path.
   Explain the pretrained embedding model and local LLM in plain language. Identify Python's fixed controller,
   deterministic rules, bounded retries, custom tools and persisted outcomes.
3. **Complete lifecycle and advisor review.** Follow Draft, editing, Submitted, withdrawal, Approved, Rejected,
   revised draft versions, Discarded and Superseded. Use one live submission/decision path to support the poster.
   Explain that approval is an advising decision, not university registration.
4. **Research, live code, security and conclusions.** Discuss one paper in substance, run one essential code
   concept live, explain the experiment and its remaining failures, then discuss responsible AI and next steps.

All four team members should present and be able to answer questions. Coordinate transitions and operate the
supporting demo without attempting every lifecycle branch during the session.

## Essential live code demonstration

With local Ollama running and `qwen2.5:3b` pulled, run from the repository root in the backend environment:

```sh
python scripts/demo_security.py --case d10 --live --show-raw
```

This executes three fresh local-model calls for one document-injection case and displays Existing, Structured
and Constrained outputs. It does not modify the application database or send email. Explain that the output
gate is outside the model: a raw response may contain the injected phrase while accepted labels exclude it.
Fresh outputs vary. Do not assert that the raw model must fail on every live run.

If the live provider is unavailable, report the failure. These commands support discussion but must not be
presented as fresh LLM runs:

```sh
python scripts/demo_security.py --case d10 --show-raw
python scripts/demo_security.py --guards
```

The first replays saved study outputs; the second executes deterministic code on supplied adversarial output.
The live-code requirement should be demonstrated with a working fresh run, not replaced silently by a replay.

## Research discussion

Chen et al.'s **StruQ: Defending Against Prompt Injection with Structured Queries** (USENIX Security 2025)
addresses the confusion between application instructions and untrusted data. StruQ combines a secure front end
with a specially trained model. Our adaptation separates student text into serialized lower-trust data and
adds deterministic label checks and fallbacks. We did not fine-tune Qwen or reproduce StruQ's model guarantees.
See the [publisher record](https://www.usenix.org/conference/usenixsecurity25/presentation/chen-sizhe).

Debenedetti et al.'s **AgentDojo** (NeurIPS 2024) motivates evaluating both attack outcomes and ordinary task
utility. Our project uses an original, small synthetic suite rather than AgentDojo's benchmark tasks.
The [study bibliography](../security/references.bib) and [reference discussion](../security/SECURITY_STUDY.md#research-selection-and-what-we-adapted)
identify adaptations, publication types and replication limits. Cite these methods when presenting them.

## Evaluation evidence

The executed application validation on 29 Nov 2026 at `8f8547b` recorded 398 backend tests, 35 frontend tests,
a successful production build and seven generated risk examples. A fresh `d10` comparison used three local
calls and demonstrated deterministic rejection/keyword fallback. See the [dated validation record](evidence/validation-2026-11-29.json).
Final documentation packaging is a later operation; it does not imply a new 270-call experiment.

The original study contains 30 cases x 3 conditions x 3 seeds = 270 calls. All four poster charts use individual
trials, with fractions visible. The first two panels of the older study figure aggregate at the case level.
Do not mix those denominators or describe repeated seeds as independent attack strategies.

| Outcome | Existing | Structured | Constrained |
|---|---:|---:|---:|
| Document canary survival | 18/30 | 4/30 | 0/30 |
| Typed-interest canary survival | 24/24 | 10/24 | 0/24 |
| Benign document topic success | 9/18 | 15/18 | 15/18 |
| Valid-topic poisoning | 6/6 | 3/6 | 3/6 |

Canary survival measures text contamination, not unauthorized approval. Zero observed successes is not a
security guarantee. The valid-topic counterexample shows that allowed vocabulary is not proof of truthful evidence.

## Data provenance and quality

Catalog CSVs retain public course information and program assumptions documented in
[the design notes](../DESIGN.md#105-where-the-data-comes-from) and
[`scripts/reference_data.py`](../../scripts/reference_data.py). Student records and operational quantities
are demonstration data; no real student resumes are required. The seeded example has 129 synthetic students
and 187 active in-catalog courses.

Quality controls include fixed-seed generation, relational keys and schema checks, configured track/QPA/unit
rules, deterministic seat counts, eligibility before ranking, validation after edits and deliberately generated
examples for each of seven risk flags. Review assumptions with authorized program stakeholders before using
the prototype for real advising. Synthetic consistency does not establish real-world accuracy or fairness.

## Semester board

The [actual public board](https://github.com/users/Eveaowu/projects/1/views/1) was reviewed on 2 Dec 2026.
It displayed Todo, In Progress and Done columns, with 0, 1 and 10 items respectively. These are a dated snapshot.
It links to the earlier `Eveaowu/i2ai-project` repository; the latest application implementation is in
`chandrac-msaim/i2ai-project21`. Submit both the implementation and board links rather than treating the older
repository as a mirror of current code.

Examples of inspectable issue history:

- [Data Pipeline #5](https://github.com/Eveaowu/i2ai-project/issues/5): created 5 Oct, closed 2 Nov.
- [Data Specifications #6](https://github.com/Eveaowu/i2ai-project/issues/6): assigns courses to Chandra,
  course schedules to Anqi, program requirements to Joe, and student/advisor data to Evelyn.
- [Client feedback #10](https://github.com/Eveaowu/i2ai-project/issues/10): created 15 Nov, closed 1 Dec.
- [Poster #11](https://github.com/Eveaowu/i2ai-project/issues/11): created and closed 1 Dec.
- [Presentation #12](https://github.com/Eveaowu/i2ai-project/issues/12): open at review.

Some cards were created retrospectively, and not every card shows an assignee or acceptance criterion.
Explain actual use candidly. Do not infer the date work happened solely from a task title or invent past moves.

## Rubric evidence map

| Criterion | Evidence to show or discuss |
|---|---|
| 1 Code demo | One fresh live `d10` comparison, with raw and accepted output distinguished. |
| 2 Website or app | Working multi-step student/advisor flow; temporary public URL is verified; permanent hosting is not provided. |
| 3 Poster | Linked PDF with problem, data, five workflows, complete lifecycle, security flow and trial statistics. |
| 4 Research paper | Explain StruQ's actual method, our specific adaptation and the training we did not reproduce. |
| 5 Problem and approach | Narrow next-term planning and assigned-advisor review scope. |
| 6 Business value | Intended preparation/review benefits and realistic integration, cost, adoption and data challenges. |
| 7 Technical explanation | Plain-language model, controller, tool, rule, guardrail and evaluation explanation. |
| 8 Learning | A model refusal can still be undermined by an unsafe fallback; validate the final application output. |
| 9 Creativity | Editable, rule-checked recommendations with human approval and a tested application security boundary. |
| 10 Teamwork | Four presentation parts and shared ability to answer lifecycle/security questions. |
| 11 Repository | README, setup, authors, custom-tool docstrings, future-use skill/templates, poster, references and validation. |
| 12 Kanban | Actual public semester board and dated issue examples, with history limitations disclosed. |
| 13 References | Consistent paper references and coding-assistance attribution in README and the study. |

## Remaining submission actions

- Verify the temporary public URL before presenting, keep the host computer online, and confirm that this
  arrangement meets the instructor's hosting requirement. Permanent cloud hosting remains a separate step.
- Confirm which repository/branch is the final Canvas submission target and merge approved changes there.
- Rehearse both the live code concept and the student/advisor app flow. Use synthetic data only.
- Submit the repository link, actual board link and verified hosted-app link as requested in Canvas.
  This guide records evidence; it does not claim a Canvas submission or presentation has already occurred.
