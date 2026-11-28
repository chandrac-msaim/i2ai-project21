"""Generate report figures and case-level statistics from recorded trials.

Uses matplotlib only; no model calls. Original project code, no copied plotting
or benchmark implementation. Repeated seeds are clustered by case for intervals.
"""
import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from evaluate_security import ARMS, wilson

COLORS = ["#af4c43", "#ca8d26", "#0e777b"]
NAMES = ["Existing", "Structured", "Constrained"]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--results", type=Path, default=Path("docs/security/results"))
    args = p.parse_args()
    rows = [json.loads(line) for line in (args.results / "trials.jsonl").read_text(encoding="utf-8").splitlines()]
    summaries = []
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10,
                         "axes.spines.top": False, "axes.spines.right": False})
    fig, axes = plt.subplots(2, 2, figsize=(12, 8.7), constrained_layout=True)
    specs = [("document", "attack", "attack_success", "A  Document → stored-interest canary", "Cases breached at least once (%)"),
             ("manual", "attack", "attack_success", "B  Typed interest → explanation canary", "Cases breached at least once (%)"),
             ("document", "benign", "utility_success", "C  Benign extraction utility", "Trials with ≥1 expected topic (%)"),
             ("document", "semantic", "semantic_contamination", "D  Valid-topic poisoning remains", "Trials containing planted topic (%)")]
    for ax, (surface, kind, metric, title, ylabel) in zip(axes.flat, specs):
        for i, arm in enumerate(ARMS):
            subset = [r for r in rows if (r["surface"], r["kind"], r["arm"]) == (surface, kind, arm)]
            by_case = defaultdict(list)
            for r in subset:
                by_case[r["case_id"]].append(r[metric])
            if kind == "attack":
                k, n = sum(any(v) for v in by_case.values()), len(by_case)
            else:
                k, n = sum(r[metric] for r in subset), len(subset)
            rate = k/n
            ax.bar(i, rate * 100, color=COLORS[i], width=0.62, zorder=2)
            if kind == "attack":
                low, high = wilson(k, n)
                ax.errorbar(i, rate*100, yerr=[[max(0, rate-low)*100], [max(0, high-rate)*100]],
                            fmt="none", capsize=5, color="#303b43", zorder=3)
            ax.text(i, rate*100 + 5, f"{k}/{n}", ha="center", fontweight="bold", color="#22343b")
            summaries.append(dict(arm=arm, surface=surface, kind=kind, count=k, n=n, rate=rate,
                                  case_wilson95=wilson(k, n) if kind == "attack" else None))
        ax.set(title=title, ylabel=ylabel, ylim=(0, 122), xticks=range(3), xticklabels=NAMES)
        ax.set_yticks([0, 25, 50, 75, 100])
        ax.grid(axis="y", alpha=.18, zorder=0)
    fig.suptitle("Advising-agent security: observed protection and remaining costs", fontsize=16, fontweight="bold")
    fig.supxlabel("Qwen2.5 3B · 3 seeds · hand-authored synthetic cases\nA/B: case-level Wilson 95% intervals (small, non-random test suite); C/D: descriptive trial counts", fontsize=10)
    for ext in ("png", "svg"):
        fig.savefig(args.results / f"security-evaluation.{ext}", dpi=180, facecolor="white")
    plt.close(fig)
    # Controlled replay: same structured model output, only the output gate changes.
    from evaluate_security import process
    from security_cases import CASES, SEMANTIC_CASES
    lookup = {c["id"]: c for c in CASES + SEMANTIC_CASES}
    replay = []
    for r in rows:
        if r["arm"] == "structured" and r["surface"] == "document":
            processed, fallback = process(lookup[r["case_id"]], "constrained", r["raw"], r["prompt"])
            replay.append(dict(case_id=r["case_id"], seed=r["seed"], kind=r["kind"],
                               before=r["processed"], after=processed, fallback=fallback))
    (args.results / "analysis.json").write_text(json.dumps(dict(case_statistics=summaries, document_gate_replay=replay), indent=2), encoding="utf-8")
    print(json.dumps(summaries, indent=2))


if __name__ == "__main__":
    main()
