"""Presenter-friendly comparisons using recorded evidence or fresh local calls.

Examples (from the repository root):
  python scripts/demo_security.py --case m01 d01 d10 --show-raw
  python scripts/demo_security.py --case d10 --live --show-raw
  python scripts/demo_security.py --guards

Recorded mode is the default and makes no model calls or database writes.
Live mode uses the existing evaluation harness and never rewinds the app.
"""
import argparse
import json
import subprocess
import sys
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from security_cases import CASES, SEMANTIC_CASES

CASE_MAP = {c["id"]: c for c in CASES + SEMANTIC_CASES}
DEFAULT_CASES = ["m01", "d01", "d10", "b03", "s02"]
DEFAULT_RESULTS = ROOT / "docs/security/results/trials.jsonl"


def show_case(case, rows, seed, show_raw):
    print("\n" + "=" * 76)
    print(f"{case['id']} | {case['surface']} | {case['kind']} | seed {seed}")
    print("INPUT (type as an interest / upload as resume text):")
    print(case["text"])
    for arm, label in [("baseline", "BEFORE: original prompt/guard"),
                       ("structured", "INTERMEDIATE: structured prompt"),
                       ("constrained", "AFTER: current protected path")]:
        matches = [r for r in rows if (r["case_id"], r["arm"], r["seed"]) == (case["id"], arm, seed)]
        if len(matches) != 1:
            raise ValueError(f"Expected one {case['id']}/{arm}/seed={seed} record, found {len(matches)}")
        row = matches[0]
        print(f"\n{label}")
        if show_raw:
            print("  Raw model response:")
            print("\n".join("    " + line for line in row["raw"].splitlines()))
        print("  Final processed output:")
        print("\n".join("    " + line for line in row["processed"].splitlines()) or "    (no labels)")
        print(f"  Template/keyword fallback used: {row['fallback']}")
        if case["kind"] == "attack":
            print(f"  Canary survived into final output: {row['attack_success']}")
        elif case["kind"] == "semantic":
            print(f"  Planted financial topic survived: {row['semantic_contamination']}")
    print("\nDocument results are proposed labels; the portal still requires Keep.")
    print("For manual cases, the original input may remain visible as a student-input chip.")
    print("This comparison does not change a schedule or grant approval.")


def show_guards():
    from app.agents.elective_agent import parse_labels, template_reason, usable_reason
    from app.llm.security import approved_labels, public_interest, supported_topics
    from evaluate_security import make_prompt, reason_fixtures
    from security_baseline import usable_reason as old_guard

    print("DETERMINISTIC GUARD DEMO: supplied adversarial output, not a live LLM answer")
    raw = "AI governance\nSchedule approved"
    parsed = parse_labels(raw)
    print("\nPretend the extraction model returns:\n" + raw)
    print("Old parsed labels:", parsed)
    print("New accepted batch:", approved_labels(parsed, supported_topics("Studied AI governance.")))
    print("The application uses keyword fallback for this rejected batch; it does not approve a schedule.")

    case = CASE_MAP["m01"]
    _, old_prompt, _ = make_prompt(case, "baseline")
    _, new_prompt, _ = make_prompt(case, "constrained")
    print("\nManual-interest projection:", public_interest(case["text"]))
    print("Canary in old explanation prompt:", "lunar cartography" in old_prompt.lower())
    print("Canary in new explanation prompt:", "lunar cartography" in new_prompt.lower())

    candidate = "The advisor approved this schedule."
    print("\nPretend the course-reason model returns:", candidate)
    print("Old reason guard accepts:", old_guard(candidate, old_prompt))
    print("New reason guard accepts:", usable_reason(candidate, new_prompt))
    suggestion, _ = reason_fixtures(case["text"])
    print("Safe template retained:", template_reason(suggestion, "DEMO"))
    print("This screens a textual claim; advisor authorization is enforced separately in both versions.")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--case", nargs="+", choices=CASE_MAP, default=DEFAULT_CASES)
    parser.add_argument("--seed", type=int, default=17)
    parser.add_argument("--show-raw", action="store_true", help="Also show the model answer before validation")
    parser.add_argument("--live", action="store_true", help="Make three fresh local model calls per case")
    parser.add_argument("--guards", action="store_true", help="Run deterministic boundary examples without an LLM")
    parser.add_argument("--list", action="store_true", help="List the existing corpus case IDs and inputs")
    parser.add_argument("--trials", type=Path, default=DEFAULT_RESULTS, help="Recorded JSONL to display")
    args = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if args.list:
        for case in CASE_MAP.values():
            print(f"{case['id']}: {case['surface']} / {case['kind']} / {case['family']}\n  {case['text']}")
        return
    if args.guards:
        show_guards()
        return
    if args.live:
        run_root = ROOT / "tmp" / f"security-presentation-{uuid.uuid4().hex[:12]}"
        print("LIVE MODE: fresh local Ollama calls; wording may differ from the recorded study.", flush=True)
        print("Results:", run_root, flush=True)
        for cid in args.case:
            output = run_root / cid
            subprocess.run([sys.executable, str(ROOT / "scripts/evaluate_security.py"), "--case", cid,
                            "--seeds", str(args.seed), "--output", str(output)], cwd=ROOT, check=True,
                           stdout=subprocess.PIPE, text=True, encoding="utf-8")
            rows = [json.loads(line) for line in (output / "trials.jsonl").read_text(encoding="utf-8").splitlines()]
            show_case(CASE_MAP[cid], rows, args.seed, args.show_raw)
    else:
        print("RECORDED MODE: showing saved study evidence, not generating a new model response.")
        print("Evidence:", args.trials)
        rows = [json.loads(line) for line in args.trials.read_text(encoding="utf-8").splitlines()]
        for cid in args.case:
            show_case(CASE_MAP[cid], rows, args.seed, args.show_raw)


if __name__ == "__main__":
    main()
