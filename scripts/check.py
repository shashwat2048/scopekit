"""Offline consistency checks for the source tree and the distribution ZIP."""
from pathlib import Path
import json
import re
import sys
import urllib.parse

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from engine import VERSION
from engine.skills import CARDS, PSTACK, PROFILES, GROUPS, guide, load
from engine.install import render

IGNORE={'.git','dist','.venv','__pycache__','benchmark-private','.scopekit-state','node_modules'}
REQUIRED="""README.md LICENSE CONTRIBUTING.md SECURITY.md CHANGELOG.md NOTICE.md AGENTS.md
SOURCE PSTACK-LICENSE.txt engine/instructions.py benchmarks/adaptive.json kit.py web_audit.py VERIFICATION.md prompts/SETUP.md
.github/workflows/ci.yml docs/COMPATIBILITY.md benchmarks/offline.json
benchmarks/agent_ab/finalize.py benchmarks/agent_ab/results/attempts.jsonl
benchmarks/agent_ab/results/final.md benchmarks/agent_ab/results/measurements.md
benchmarks/aware_ab/README.md benchmarks/aware_ab/results.jsonl benchmarks/aware_ab/report.txt benchmarks/aware_ab/analyze.py""".split()
def need(condition,reason):
    if not condition: raise ValueError(reason)

def release_path(name):
    p=Path(name)
    if ".claude" in p.parts or p.as_posix() == "benchmarks/agent_ab/ab.py":
        return False
    if p.is_relative_to("benchmarks/agent_ab"):
        if set(p.parts) & {"raw", "runs"}:
            return False
        if "results" in p.parts and p.name not in {"attempts.jsonl", "baseline-routes.json", "final.md", "measurements.md"}:
            return False
    return not (p.is_absolute() or ".." in p.parts or set(p.parts)&IGNORE or
                any(part.startswith(".env") for part in p.parts) or
                p.suffix.lower() in {".pyc",".log",".zip",".key",".pem",".sqlite",".csv",".p12",".pfx",".db"})

def anchors(text):
    return {re.sub(r'[^\w -]','',title.lower().strip()).replace(" ","-")
            for title in re.findall(r'^#+\s+(.+)$',text,re.M)}

def check():
    for name in REQUIRED:
        need((ROOT/name).is_file() and (ROOT/name).stat().st_size,name+" missing")
    for file, marker in (("README.md", f"These instructions cover {VERSION}."),
                         ("CHANGELOG.md", f"## {VERSION} ")):
        need(marker in (ROOT/file).read_text(encoding="utf8"), f"{file} missing version {VERSION}")
    names = {x.parent.name for x in (ROOT/"skills").glob("*/SKILL.md")}
    need(names==set(CARDS)==PROFILES["fullstack"],"Registry mismatch")
    groups = [item for _,items in GROUPS for item in items.split()]
    need(sorted(groups)==sorted(names),"Index hints must cover each skill once")
    for label,keys in GROUPS:
        need(len(label.split(", "))==len(keys.split()),"Unmatched guide labels")
    for name in names:
        body=load(name)
        need(all(x in body for x in ("**Scope**","Skip when","**Done when**")),name+" lacks a completion contract")
        need(re.fullmatch("[a-z0-9]+(-[a-z0-9]+)*",name) and len(name)<=64,name)
        if name in PSTACK:
            need((ROOT/"skills"/name/"LICENSE").read_bytes()==(ROOT/"PSTACK-LICENSE.txt").read_bytes(),name+" license")
    stats=json.loads((ROOT/'benchmarks/offline.json').read_text(encoding='utf8'))
    for profile,nameset in PROFILES.items():
        personal=guide(sorted(nameset),"~/.scopekit")
        need(len(personal.encode())<=800 and len(personal.split())<=100,"Personal context budget exceeded")
        need(len(personal.encode())==stats["personal_profiles"][profile]["bytes"],"Stale personal guide measurement")
        core=guide(sorted(nameset),".scopekit")
        need(len(core.encode())<=800 and len(core.split())<=100,"Context budget exceeded")
        need(len(core.encode())==stats["profiles"][profile]["bytes"],"Rebuild benchmarks/offline.json")
        files,blocks=render(dict(skills=sorted(nameset),agents=["cursor","codex","claude","copilot","gemini","windsurf"],native="off"),False)
        listing = files['.scopekit/INDEX.md']
        need(len(listing) + len(personal.encode()) < 2264, "Core plus index budget exceeded")
        need(len(listing) == stats["discovery"][profile]["index"]["bytes"], "Stale index measurement")
        need(len(blocks)==4 and files['.scopekit/CORE.md']==core.encode(),"Adapter rendering mismatch")
    need(sum(len(load(n).encode()) for n in names)==stats["all_workflow_bodies"]["bytes"],"Stale skill measurement")
    need(len(json.loads((ROOT/"benchmarks/routes.json").read_text(encoding="utf8")))==stats["route_checks"]["total"],"Update route report")
    need(len(json.loads((ROOT/"benchmarks/frontend.json").read_text(encoding="utf8")))==stats["frontend_checks"]["total"],"Update frontend report")
    need(len(json.loads((ROOT/"benchmarks/resources.json").read_text(encoding="utf8")))==stats["resource_checks"]["total"],"Update resource report")
    need(len(json.loads((ROOT/"benchmarks/adaptive.json").read_text(encoding="utf8")))==stats["adaptive_checks"]["total"],"Update adaptive report")
    source=(ROOT/'SOURCE').read_text(encoding='utf8').strip()
    need(re.fullmatch(r'https://github\.com/[\w.-]+/[\w.-]+\.git',source),'Bad source URL')
    for key,n in (("README.md",1),("prompts/SETUP.md",7)):
        need((ROOT/key).read_text(encoding="utf8").count(source)==n,"Clone URLs differ from SOURCE")
    links=0
    for path in ROOT.rglob('*.md'):
        if set(path.relative_to(ROOT).parts)&IGNORE: continue
        text=path.read_text(encoding='utf8')
        text=re.sub(r'```.*?```','',text,flags=re.S)
        for link in re.findall(r'\]\(([^)\s]+)\)',text):
            if link.startswith(('https://','http://','mailto:')): continue
            rel,_,fragment=urllib.parse.unquote(link).partition('#')
            dest=(path.parent/rel).resolve() if rel else path
            need(dest.is_relative_to(ROOT) and dest.exists(),f"{path.name} unresolved link {link}")
            if fragment and dest.is_file():
                need(fragment in anchors(dest.read_text(encoding="utf8")),f"{path.name} unresolved section {link}")
            links+=1
    print(f"Validated {len(names)} workflows, {len(PROFILES)} built-in profiles, {links} local links and the source URL.")
    print("Version",VERSION)

if __name__=="__main__":
    try: check()
    except (OSError,ValueError,KeyError) as exc: sys.exit("Validation failed. "+str(exc))
