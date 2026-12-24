"""Score the sanitized sessions. No model calls. Usage: analyze.py results.jsonl"""
import json, random, sys
from collections import defaultdict
from statistics import mean, median

def share(row, kind):
    values = [v for k, v in row["checks"].items() if k.startswith(f"test_{kind}_")]
    return sum(values)/len(values)

def groups(rows, arms):
    """Model and task groups, limited to repetitions that every compared arm completed."""
    cells = defaultdict(dict)
    for r in rows:
        if r["status"] == "complete" and r["arm"] in arms: cells[r["model"], r["task"], r["rep"]][r["arm"]] = r
    out = defaultdict(lambda: ([], []))
    for (model, task, _), pair in sorted(cells.items()):
        if len(pair) == 2:
            for side, arm in zip(out[model, task], arms): side.append(pair[arm])
    return dict(out)

def difference(data):
    return mean(mean(b)-mean(a) for a, b in data)

def permutation(data, rounds=20000, seed=211):
    rng, seen, hits = random.Random(seed), difference(data), 0
    for _ in range(rounds):
        mixed = []
        for a, b in data:
            pool = a+b; rng.shuffle(pool); mixed.append((pool[:len(a)], pool[len(a):]))
        hits += difference(mixed) >= seen-1e-12
    return (hits+1)/(rounds+1)

def compare(rows, before, after):
    g = groups(rows, (before, after))
    if not g: return None
    related = [([share(r, "fail") for r in a], [share(r, "fail") for r in b]) for a, b in g.values()]
    core = [([share(r, "core") for r in a], [share(r, "core") for r in b]) for a, b in g.values()]
    ratio = [median(r["cost_usd"] for r in b)/median(r["cost_usd"] for r in a) for a, b in g.values()]
    gain, p, regress = difference(related), permutation(related), difference(core)
    signal = gain >= .2 and p < .05 and regress >= 0
    return dict(pairs=sum(len(a) for a, _ in g.values()), before=mean(mean(a) for a, _ in related), after=mean(mean(b) for _, b in related),
                gain=gain, p=p, core_change=regress, cost_change=mean(ratio)-1, signal=signal, worth_cost=signal and mean(ratio) <= 1.1)

def main():
    rows = [json.loads(l) for l in open(sys.argv[1], encoding="utf-8")]
    print(len(rows), "sessions,", sum(r["status"] == "complete" for r in rows), "complete")
    for title, before, after, keep in (("PRIMARY 2.1.1 against stock", "stock", "aware", None), ("  Haiku only", "stock", "aware", "haiku"),
                                       ("  Opus only", "stock", "aware", "opus"), ("SECONDARY 2.1.1 against 2.1.0, Haiku", "aware210", "aware", "haiku"),
                                       ("  2.1.0 against stock, Haiku", "stock", "aware210", "haiku"),
                                       ("SECONDARY 2.1.1 against 1.3.1, Haiku", "kit131", "aware", "haiku"), ("  1.3.1 against stock, Haiku", "stock", "kit131", "haiku"),
                                       ("ROUND 2 inline checklist against stock, Haiku", "stock2", "inline", "haiku"), ("  full risk note against stock, Haiku", "stock2", "note", "haiku"),
                                       ("  inline checklist against stock, Opus", "stock2", "inline", "opus"),
                                       ("ROUND 3 proposed 2.1.2 rule against stock, new app, Haiku", "stock3", "aware212", "haiku"), ("  same, Opus", "stock3", "aware212", "opus"),
                                       ("  trivial typo, Haiku", "stock3", "aware212", "haiku"), ("  trivial typo, Opus", "stock3", "aware212", "opus"),
                                       ("ROUND 4 proposed 2.1.2 rule against stock, third app, Haiku", "stock4", "aware212", "haiku"),
                                       ("EXPLORATORY full-stack task, Sonnet", "stock", "aware", "sonnet")):
        r = compare([x for x in rows if (x["task"] == "typo") == ("typo" in title) and (x["model"] == keep or keep is None and x["model"] in ("haiku", "opus"))], before, after)
        if r: print(f"{title}: {r['pairs']} pairs, related {r['before']:.0%} -> {r['after']:.0%} ({r['gain']*100:+.0f} points, p={r['p']:.3f}), "
                    f"requested {r['core_change']*100:+.0f}, cost {r['cost_change']:+.0%}, signal={r['signal']}, worth cost={r['worth_cost']}")
    table = defaultdict(lambda: defaultdict(lambda: [0, 0]))
    for r in rows:
        for k, v in r.get("checks", {}).items(): c = table[r["model"], r["task"], k][r["arm"]]; c[0] += v; c[1] += 1
    print("\nChecks that were not always passed")
    for key, arms in sorted(table.items()):
        if any(a < b for a, b in arms.values()): print(" ", *key, {k: f"{a}/{b}" for k, (a, b) in sorted(arms.items())})
    print("\nScopeKit command use")
    for arm in sorted({r["arm"] for r in rows}):
        x = [r for r in rows if r["arm"] == arm]; print(f"  {arm}: {sum(bool(r.get('kit_cli')) for r in x)}/{len(x)} sessions, risk note {sum(bool(r.get('kit_risk')) for r in x)}")

if __name__ == "__main__": main()
