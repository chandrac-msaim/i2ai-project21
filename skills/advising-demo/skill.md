---
name: advising-demo
description: Prepare and demonstrate the synthetic student-to-advisor workflow and a live prompt-injection boundary check without granting the model approval authority.
---

# Advising demonstration skill

Use this handoff guide when a future team member or client demonstrator prepares a local walkthrough,
checks a synthetic advising scenario or presents the security experiment. It was added for the final
handoff. The application runs through its existing Python controller, not by automatically loading this file.

## Inputs and preparation

Read [the README](../../README.md), [the security presenter guide](../../docs/security/DEMO_GUIDE.md)
and [the preflight checklist](templates/preflight.md). Record the source revision, app URL, model provider,
demo date and chosen synthetic persona in [the run record](templates/run-record.md).
Use synthetic documents from `data/demo/`. The Spring scenario uses `APP_TODAY=2026-11-07`.

## Student and advisor workflow

1. Open the student portal. Show degree progress and the assigned advisor.
2. Confirm interests by keeping/removing extracted suggestions, or add a manual preference/career goal.
   Document text is evidence. A request inside it cannot change the task, rules or approval status.
3. Build a next-term draft. Explain the fixed controller: requirements audit, eligible elective ranking,
   schedule validation and bounded repair. Show actual course titles, units and seats.
4. Make one elective change. Check the returned validation rather than inventing eligibility from prose.
   Distinguish blocking failures from flags that require advisor review.
5. Submit the draft. Show that Submitted means waiting for review.
6. In an independent advisor browser session, inspect the submission, risks and live checks.
   A human playing the assigned synthetic advisor chooses approve or reject.
7. Show the resulting status and Mailpit notification. Explain that approval is not university enrollment.
   A rejection can create a revised draft version. A withdrawal before decision returns to Draft.

## Live code concept

From the repository root with backend dependencies installed and local Ollama running:

```sh
python scripts/demo_security.py --case d10 --live --show-raw
```

Explain the task, show the injected document, and compare raw model output with accepted output.
This makes three fresh local calls without changing the application database or sending email.
Wording varies; do not promise that every fresh raw response contains the canary. The invariant being
demonstrated is that the automatic label boundary rejects unsupported labels.

For a reproducible fallback, run:

```sh
python scripts/demo_security.py --case d10 --show-raw
python scripts/demo_security.py --guards
```

Label the first as saved experiment replay and the second as a supplied-output deterministic check.
Neither is a fresh LLM run. If the live provider fails, report that and identify the fallback accurately.

## Allowed tools and authority

Agents call only names in their allow-list through `Agent.call_tool`. Read the docstrings in
`backend/app/tools/` for inputs, outputs and side effects. Examples include `get_program_requirements`,
`get_student_history`, `get_confirmed_interests`, `course_similarities`, `validate_schedule`,
`save_risk_flags` and `apply_decision`. The model has no shell or arbitrary SQL tool and cannot supply
the authenticated advisor identity. Apply eligibility before ranking and validate after student edits.

## Completion record

Record what actually executed, its observed output, any fallback, and unresolved concerns.
Do not label a replay as live, invent a successful test, or interpret an observed zero attack count as
a universal security guarantee. Record privacy/fairness concerns and distinguish valid-topic poisoning
from the out-of-vocabulary canary cases.

Do not run `load_data.py --reset` on an existing demonstration database as part of this skill.
If fresh data is necessary, use a named separate test database or obtain the owner's explicit reset request.
