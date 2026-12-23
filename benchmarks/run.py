"""Measure local payloads or summarize matched, independently scored trial pairs."""
import argparse
import csv
import json
import math
from pathlib import Path
import statistics
import subprocess
import sys
import tempfile

BASE=Path(__file__).resolve().parent
ROOT=BASE.parent
sys.path[:0]=[str(ROOT),str(BASE)]
from engine.skills import CARDS, guide, load, PROFILES
from engine.router import route
from engine.install import render, AGENTS, GLOBAL, PROJECT
from engine.frontend import guide_path, REFERENCES
from lab import create

def read_data(stem):
    return json.loads((BASE/(stem+".json")).read_text(encoding="utf8"))

METRICS=("input_tokens","output_tokens","cached_tokens","files_read","repeat_reads","calls",
         "locate_seconds","total_seconds","tests_pass","correct","regressions","unrelated_files","cost")
KEY=("scenario","pair","model","snapshot","conditions")
COLUMNS=(*KEY,"arm",*METRICS)

def compare(path):
    pairs={}
    valid={x["id"] for x in read_data("scenarios")}
    with path.open(encoding="utf8",newline="") as f:
        for row in csv.DictReader(f):
            if not set(COLUMNS)<=row.keys(): raise ValueError("Use the generated header")
            key=tuple(row[k] for k in KEY)
            arm=row["arm"]
            pair=pairs.setdefault(key,{})
            if not all(key) or key[0] not in valid or arm not in ("baseline","scopekit") or arm in pair:
                raise ValueError("Invalid, missing or duplicate trial identity")
            metrics={k:float(row[k]) for k in METRICS if row[k]}
            if not metrics or any(v<0 or not math.isfinite(v) for v in metrics.values()):
                raise ValueError("Enter observed nonnegative metrics")
            if any(metrics.get(k,0) not in (0,1) for k in ("correct","tests_pass")):
                raise ValueError("Binary outcomes must be 0 or 1")
            pair[arm]=metrics
    if not pairs or any(len(x)!=2 for x in pairs.values()): raise ValueError("Unmatched trial arms or no trials")
    result={}
    for k in METRICS:
        matched=[(x["baseline"][k],x["scopekit"][k]) for x in pairs.values() if all(k in m for m in x.values())]
        if not matched: continue
        stat=statistics.mean if k in ("correct","tests_pass") else statistics.median
        result[k]={"n":len(matched),"baseline":stat(a for a,b in matched),"scopekit":stat(b for a,b in matched),
                   "paired_difference":stat(b-a for a,b in matched)}
    if not result: raise ValueError("No shared metrics")
    return result

def measure(encoding=None):
    def size(text):
        item=dict(bytes=len(text.encode()),words=len(text.split()),characters=len(text))
        if encoding: item["tokens"]=len(encoding.encode_ordinary(text))
        return item
    cases=read_data("routes")
    passing=0
    for task,mode,primary,risk,readonly in cases:
        r=route(task)
        passing+=int([r["mode"],next(iter(r["skills"]),None),r["risk"],r["read_only"]]==[mode,primary,risk,readonly])
    frontend=read_data("frontend")
    front_pass=0
    for task,primary,readonly,guides in frontend:
        r=route(task)
        front_pass+=int([next(iter(r["skills"]),None),r["read_only"],sorted(r["guides"])]==[primary,readonly,sorted(guides)])
    resources=read_data("resources")
    resource_pass=0
    for task,primary,readonly,key in resources:
        r=route(task)
        expected=[primary,readonly,[key] if key else [],[REFERENCES[key][0]] if key else []]
        resource_pass+=int([next(iter(r["skills"]),None),r["read_only"],r["guides"],r["resources"]]==expected)
    adaptive=read_data("adaptive")
    adaptive_pass=0
    for task,paths,picks,risk,readonly,guides in adaptive:
        r=route(task,paths=paths)
        adaptive_pass+=int([r["skills"],r["risk"],r["read_only"],r["guides"]]==[picks,risk,readonly,guides])
    core=guide(sorted(CARDS),".scopekit")
    results=dict(profiles={k:size(guide(sorted(v),".scopekit")) for k,v in PROFILES.items()},
                 personal_profiles={k:size(guide(sorted(v),"~/.scopekit")) for k,v in PROFILES.items()},
                 adaptive_checks={"passed":adaptive_pass,"total":len(adaptive)},
                 resource_checks={"passed":resource_pass,"total":len(resources)},
                 frontend_checks={"passed":front_pass,"total":len(frontend)},
                 route_checks={"passed":passing,"total":len(cases)},
                 all_workflow_bodies=size("".join(load(name) for name in sorted(CARDS))),scenarios={})
    results["discovery"]={}
    for profile,names in PROFILES.items():
        def adapters(shared, agents):
            files,blocks=render(dict(skills=sorted(names),agents=agents,native="off"),shared)
            hooks=GLOBAL if shared else PROJECT
            return {path:len(blocks[path] if path in blocks else files[path])
                    for path in sorted({hooks[a] for a in agents})}

        files,_=render(dict(skills=sorted(names),agents=[],native="off"),False)
        listing=files[".scopekit/INDEX.md"].decode()
        if profile=="fullstack":
            full_index=listing
        results["discovery"][profile]=dict(
            available_workflows=len(names),
            available_references=sum("/references/" in path for path in files),
            index=size(listing),
            project_core_plus_index=size(guide(names,".scopekit")+listing),
            personal_core_plus_index=size(guide(names,"~/.scopekit")+listing),
            project_single_bytes={agent:next(iter(adapters(False,[agent]).values())) for agent in AGENTS},
            project_combined_bytes=adapters(False,AGENTS),
            personal_bytes=adapters(True,AGENTS))
    with tempfile.TemporaryDirectory() as tmp:
        repo=Path(tmp)/"catalog"
        create(repo)
        def invoke(*args):
            return subprocess.check_output([sys.executable,"-I",str(ROOT/"kit.py"),*args,"--target",str(repo)],encoding="utf8")
        results["map_output"]=size(invoke("map"))
        results["focused_find"]=size(invoke("find","reserve"))
        results["app_source"]=size("".join(p.read_text(encoding="utf8") for p in sorted((repo/"catalog").glob("*.py"))))
    def payload(task, first_use=False):
        decision=route(task)
        picks,keys=decision["skills"],decision["guides"]
        bodies="".join(load(n) for n in picks)
        guides="".join((ROOT/"skills"/guide_path(k)).read_text(encoding="utf8") for k in keys)
        selected=bodies+guides
        return dict(selected=picks,guides=keys,read_index=first_use,
                    core_plus_selection=size(core+selected),
                    total=size(core+(full_index if first_use else "")+selected))
    results["examples"]={
        "direct":payload("Rename the local variable value to count"),
        "first_use":payload("Use image-to-code to implement this screenshot in React",True),
        "replay_review":payload("Review a wallet debited twice after redelivery"),
    }
    for scenario in read_data("scenarios"):
        results["scenarios"][scenario["id"]]=payload(scenario["task"])
    results["focused"]={}
    for task,_,_,key in resources:
        if key and key not in results["focused"]:
            results["focused"][key]=payload(task)
    return results

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    g=p.add_mutually_exclusive_group()
    g.add_argument("--template",action="store_true")
    g.add_argument("--compare",type=Path)
    g.add_argument("--check",action="store_true",help="Fail if the saved offline report differs")
    g.add_argument("--tokens",action="store_true",help="Optional tiktoken o200k_base, may fetch encoding data")
    args=p.parse_args()
    if args.template:
        writer=csv.writer(sys.stdout,lineterminator="\n")
        writer.writerow(COLUMNS)
        for task in read_data("scenarios"):
            for arm in ("baseline","scopekit"):
                writer.writerow([task["id"],"1","","","",arm]+[""]*len(METRICS))
    elif args.compare:
        print(json.dumps(compare(args.compare),indent=2))
    else:
        encoding=None
        if args.tokens:
            try: import tiktoken
            except ImportError: p.error("Install optional tiktoken first")
            encoding=tiktoken.get_encoding("o200k_base")
        result=measure(encoding)
        print(json.dumps(result,indent=2))
        if any(result[k]["passed"]!=result[k]["total"] for k in ("route_checks","frontend_checks","resource_checks","adaptive_checks")): sys.exit(1)
        if args.check and result != read_data("offline"):
            sys.exit("Offline measurements changed. Review the difference before refreshing benchmarks/offline.json.")
