"""Reproduce the December Orderdesk analysis offline. Never launch a client."""
import argparse
import ast
from collections import Counter
import json
import math
from pathlib import Path
import re
from statistics import geometric_mean, mean, median
import sys

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"
sys.path.insert(0, str(HERE.parents[1]))
from engine.router import route
from engine.skills import CARDS

TASKS = {t["id"]: t for t in json.loads((HERE / "tasks.json").read_text(encoding="utf-8"))}
MODELS = ("opus", "fable", "haiku")
ARMS = ("stock", "kit", "native", "personal")
# Offline review of answers without saved judge verdicts. Values list missed items.
MISSED = {
    "09c1d8413a": [], "1574f19a58": [], "372aae6e95": [], "3b27cfbea1": [],
    "476981951b": ["R5"], "5643549a05": [], "66a0c0af45": [], "8ba8eee576": [],
    "caf90f4a24": [], "f8f62e7d60": [], "0209d00529": ["T2", "T3", "T4"],
}


def expected(task):
    # Read the test manifest without importing the application or running any tests.
    module = ast.parse((HERE / "hidden" / task["hidden"]).read_text(encoding="utf-8"))
    return set(next(ast.literal_eval(n.value) for n in module.body
                    if isinstance(n, ast.Assign) and n.targets[0].id == "EXPECTED"))


CHECKS = {k: expected(t) for k, t in TASKS.items() if "hidden" in t}


def grade(row):
    task = TASKS[row["task"]]
    results = row["checks"]
    if task["kind"] == "edit":
        keys = CHECKS[row["task"]]
        required = [k for k in keys if k.startswith("test_core_")]
        unchanged = True
    else:
        keys = set(task["rubric"])
        required = task["must"]
        unchanged = row["tree_unchanged"] is True
    if set(results) != keys or not required or any(type(v) is not bool for v in results.values()):
        raise ValueError(f"Incomplete or invalid grade for {row['rid']}")
    return unchanged and all(results[k] for k in required), mean(results.values())


def export(raw):
    """Allowlist measurements only. Keep interrupted attempts separate from grades."""
    row = {k: raw[k] for k in ("rid", "model", "arm", "task", "rep", "cost_usd")}
    if raw["is_error"] or raw["timed_out"] or raw["infra_error"]:
        if raw["timed_out"] or not re.match(r"You['’]ve hit your \d+-hour limit", raw["answer"]):
            raise ValueError(f"Unclassified interruption {row['rid']}")
        return dict(row, status="limit", flagged=raw["infra_error"])
    row.update(status="complete", duration_s=raw["duration_s"], output_tokens=raw["output_tokens"],
               turns=raw["turns"], tool_calls=raw["tool_calls"], kit_cli=raw["kit_cli"],
               input_tokens=raw["input_tokens"], cache_write=raw["cache_write"], cache_read=raw["cache_read"],
               workflow_path=any("/SKILL.md" in p for p in raw["kit_files"]),
               kit_skill=any(s in CARDS for s in raw["skill_calls"]),
               builtin_review="code-review" in raw["skill_calls"])
    if raw["kind"] == "edit":
        row.update(source="hidden", visible_pass=raw["visible_pass"],
                   checks={k: v == "ok" for k, v in raw["outcomes"].items()})
    elif "rubric" in raw:
        row.update(source="judge", tree_unchanged=raw["tree_unchanged"], checks=raw["rubric"])
    else:
        missed = MISSED[row["rid"]]
        row.update(source="manual", tree_unchanged=raw["tree_unchanged"],
                   checks={k: k not in missed for k in TASKS[row["task"]]["rubric"]})
    if row["source"] != "manual" and grade(row) != (raw["core_pass"], raw["score"]):
        raise ValueError(f"Stored verdict disagrees with individual checks for {row['rid']}")
    return row


def validate(attempts):
    ids, slots, complete = set(), set(), []
    for r in attempts:
        if set(r) & {"answer", "started", "changed", "kit_files", "outcomes", "tools"}:
            raise ValueError("Private fields in public measurements")
        slot = (r["model"], r["arm"], r["task"], r["rep"])
        if r["rid"] in ids or slot in slots:
            raise ValueError(f"Duplicate attempt or slot {slot}")
        ids.add(r["rid"])
        slots.add(slot)
        if r["model"] not in MODELS or r["arm"] not in ARMS or r["task"] not in TASKS:
            raise ValueError(f"Unknown condition {slot}")
        if not isinstance(r["cost_usd"], (int, float)) or not math.isfinite(r["cost_usd"]) or r["cost_usd"] < 0:
            raise ValueError(f"Invalid cost for {slot}")
        if r["status"] == "limit":
            if "checks" in r or type(r.get("flagged")) is not bool:
                raise ValueError(f"Invalid interrupted run {slot}")
            continue
        source = "hidden" if r["task"] in CHECKS else "manual" if r["rid"] in MISSED else "judge"
        if r.get("source") != source:
            raise ValueError(f"Missing or incorrect grading source for {slot}")
        if source == "manual" and {k for k,v in r["checks"].items() if not v} != set(MISSED[r["rid"]]):
            raise ValueError(f"Inconsistent offline assessment for {slot}")
        if r["status"] != "complete" or any(not math.isfinite(r[k]) or r[k] <= 0 for k in
                                            ("cost_usd", "duration_s", "output_tokens", "turns")):
            raise ValueError(f"Missing result or metric for {slot}")
        passed, score = grade(r)
        complete.append(dict(r, passed=passed, score=score))
    return complete


def pairs(rows, model, arm):
    def index(a):
        return {(r["task"], r["rep"]): r for r in rows if r["model"] == model and r["arm"] == a}
    stock, other = index("stock"), index(arm)
    return [(stock[k], other[k]) for k in sorted(stock.keys() & other.keys())]


def ratio(matches, key):
    # Equal weight per task, even if a usage limit truncated one cell.
    def center(task, side):
        return median(p[side][key] for p in matches if p[0]["task"] == task)
    tasks = sorted({a["task"] for a, _ in matches})
    return geometric_mean(center(t, 1) / center(t, 0) for t in tasks)


def predictions():
    results = []
    for case in json.loads((HERE / "router_holdout.json").read_text(encoding="utf-8")):
        result = route(case["task"])
        results.append({k: result[k] for k in ("skills", "read_only", "risk")})
    return results


def routing(results):
    cases = json.loads((HERE / "router_holdout.json").read_text(encoding="utf-8"))
    misses = {"workflow": [], "read-only": [], "risk": [], "all fields": []}
    for i, (case, got) in enumerate(zip(cases, results, strict=True), 1):
        if not (set(case["any"]) & set(got["skills"]) if case["any"] else not got["skills"]):
            misses["workflow"].append(i)
        if got["read_only"] != case["read_only"]:
            misses["read-only"].append(i)
        if "risk" in case and got["risk"] != case["risk"]:
            misses["risk"].append(i)
        if any(i in misses[key] for key in ("workflow", "read-only", "risk")):
            misses["all fields"].append(i)
    return [f"| {k} | {n - len(v)}/{n} | {', '.join(map(str,v)) or '—'} |"
            for k,v in misses.items()
            for n in [sum(k != "risk" or "risk" in c for c in cases)]]


def render(attempts):
    rows = validate(attempts)
    limits = [r for r in attempts if r["status"] == "limit"]
    counts = Counter(r["source"] for r in rows)
    lines = ["# Orderdesk measurements", "", "Generated by `finalize.py`. See [interpretation](final.md).", "",
             f"{len(attempts)} attempts, {len(limits)} usage limits ({sum(not r['flagged'] for r in limits)} missed by the old filter). "
             f"{sum(r['passed'] for r in rows)}/{len(rows)} completed runs passed core criteria. "
             f"Grades from {counts['hidden']} hidden suites, {counts['judge']} saved rubric verdicts and {counts['manual']} offline reviews.", "",
             f"Client cost estimates were ${sum(r['cost_usd'] for r in rows):.2f} for completions and "
             f"${sum(r['cost_usd'] for r in limits):.2f} for interruptions. Judge calls excluded.", "",
             "## All completed sessions", "",
             "Score includes extra checks. Cost, seconds and output tokens are arithmetic means. "
             "Path counts sessions mentioning a workflow SKILL.md in tool arguments.", "",
             "| Model | Arm | Limits | Core | Score | USD | Seconds | Output | Path |",
             "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for model in MODELS:
        for arm in ARMS:
            cell = [r for r in rows if (r["model"], r["arm"]) == (model, arm)]
            lost = sum((r["model"], r["arm"]) == (model, arm) for r in limits)
            lines.append(f"| {model} | {arm} | {lost} | {sum(r['passed'] for r in cell)}/{len(cell)} | "
                         f"{mean(r['score'] for r in cell):.3f} | {mean(r['cost_usd'] for r in cell):.4f} | "
                         f"{mean(r['duration_s'] for r in cell):.1f} | {mean(r['output_tokens'] for r in cell):,.0f} | "
                         f"{sum(r['workflow_path'] for r in cell)} |")
    lines += ["", "## Matching by model, task and repetition", "",
              "Ratios divide each arm’s median by the stock median within each task, then take the geometric mean across tasks. "
              "Below 1 means lower. Single-task comparisons appear only in the detailed table. The last two rows exclude the built-in review task from both sides.", "",
              "| Model | Arm | Tasks | Pairs | Stock solved | Arm solved | Cost | Time | Output | Turns |",
              "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for model in (*MODELS, "fable excluding review"):
        for arm in ARMS[1:]:
            matched = pairs(rows, model.split()[0], arm)
            if "excluding" in model:
                matched = [p for p in matched if p[0]["task"] != "review"]
            n = len({a["task"] for a,b in matched})
            if n < 2:
                continue
            ratios = " | ".join(f"{ratio(matched,k):.3f}" for k in ("cost_usd","duration_s","output_tokens","turns"))
            lines.append(f"| {model} | {arm} | {n} | {len(matched)} | {sum(a['passed'] for a,b in matched)} | "
                         f"{sum(b['passed'] for a,b in matched)} | {ratios} |")
    lines += ["", "## Standard project install against stock", "",
              "| Model | Pairs | Core verdicts changed | Higher score | Lower score | Costlier | Slower | Stock rollback passes | Kit rollback passes |",
              "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for model in MODELS:
        matched = pairs(rows, model, "kit")
        races = [p for p in matched if p[0]["task"] == "race"]
        rollbacks = [sum(p[i]["checks"]["test_extra_failed_order_keeps_stock"] for p in races) for i in (0, 1)]
        lines.append(f"| {model} | {len(matched)} | {sum(a['passed'] != b['passed'] for a,b in matched)} | "
                     f"{sum(a['score'] < b['score'] for a,b in matched)} | {sum(a['score'] > b['score'] for a,b in matched)} | "
                     f"{sum(a['cost_usd'] < b['cost_usd'] for a,b in matched)} | "
                     f"{sum(a['duration_s'] < b['duration_s'] for a,b in matched)} | "
                     f"{rollbacks[0]}/{len(races)} | {rollbacks[1]}/{len(races)} |")
    lines += ["", "## Paired differences by task", "",
              "Each value is the median of arm minus stock within matched repetitions. "
              "Input, cache creation and cache reads are separate client counters. "
              "Read time, location time and repeated reads were not recorded.", "",
              "| Model | Arm | Task | Pairs | Stock solved | Arm solved | USD | Seconds | Input | Cache write | Cache read | Output | Tools |",
              "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for model in MODELS:
        for arm in ARMS[1:]:
            matched = pairs(rows, model, arm)
            for task in TASKS:
                cell = [(a,b) for a,b in matched if a["task"] == task]
                if not cell:
                    continue
                differences = [median(b[k] - a[k] for a,b in cell)
                               for k in ("cost_usd", "duration_s", "input_tokens", "cache_write",
                                         "cache_read", "output_tokens", "tool_calls")]
                counters = " | ".join(f"{v:+g}" for v in differences[2:])
                lines.append(f"| {model} | {arm} | {task} | {len(cell)} | {sum(a['passed'] for a,b in cell)} | "
                             f"{sum(b['passed'] for a,b in cell)} | {differences[0]:+.4f} | "
                             f"{differences[1]:+.1f} | {counters} |")
    lines += ["", "## Checks missed in completed sessions", "",
              "| Task | Core solved | Other misses and core failures |", "|---|---:|---|"]
    for task in TASKS:
        cell = [r for r in rows if r["task"] == task]
        failures = Counter(k for r in cell for k, passed in r["checks"].items() if not passed)
        detail = ", ".join(f"{n} × `{k}`" for k,n in sorted(failures.items()))
        lines.append(f"| {task} | {sum(r['passed'] for r in cell)}/{len(cell)} | {detail or '—'} |")
    lines += ["", f"Visible suite passes {sum(r.get('visible_pass', False) for r in rows)}/{counts['hidden']}. "
              f"Unchanged read-only trees {sum(r.get('tree_unchanged', False) for r in rows)}/{len(rows)-counts['hidden']}. "
              f"Explicit ScopeKit skill sessions {sum(r['kit_skill'] for r in rows)}, kit.py mentions in shell calls "
              f"{sum(r['kit_cli'] for r in rows)}, built-in code-review sessions {sum(r['builtin_review'] for r in rows)}.", ""]
    for label, results in [("Original b2d6cfe", json.loads((RESULTS / "baseline-routes.json").read_text(encoding="utf-8"))),
                           ("ScopeKit 1.3.1", predictions())]:
        lines += [f"## {label} routing", "", "| Dimension | Matches | Missed case numbers (one-based) |",
                  "|---|---:|---|", *routing(results), ""]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, help="Verify the frozen export against the original runs directory")
    parser.add_argument("--check", action="store_true", help="Check the saved tables")
    args = parser.parse_args()
    attempts = [json.loads(line) for line in (RESULTS / "attempts.jsonl").read_text(encoding="utf-8").splitlines()]
    if Counter(r["status"] for r in attempts) != {"complete": 278, "limit": 30}:
        sys.exit("Unexpected size or composition of the frozen trial")
    if args.source:
        originals = [export(json.loads(p.read_text(encoding="utf-8"))) for p in sorted(args.source.glob("*.json"))]
        if originals != attempts:
            sys.exit("Attempt export differs from source")
    report = render(attempts)
    if args.check:
        if report != (RESULTS / "measurements.md").read_text(encoding="utf-8"):
            sys.exit("Saved measurements differ")
        print("Verified Orderdesk measurements and routing tables")
    else:
        print(report, end="")


if __name__ == "__main__":
    main()
