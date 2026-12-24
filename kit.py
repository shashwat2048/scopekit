#!/usr/bin/env python3
"""ScopeKit. Local repository navigation and verification. No installation required."""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
for stream in (sys.stdout, sys.stderr):
    if hasattr(stream, "reconfigure"):
        stream.reconfigure(encoding="utf-8", errors="backslashreplace")
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

import argparse
import json
import os
import re
import subprocess
from engine import VERSION, nav, install, frontend, parity
from engine.router import MODES, route
from engine.skills import PROFILES, CARDS, load, reference, references, select


def parser():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--version",action="version",version=VERSION)
    cmds=p.add_subparsers(dest="cmd",required=True)

    def command(name,help_text,shared=False):
        cmd=cmds.add_parser(name,help=help_text)
        cmd.add_argument("--target",type=Path,default=Path.cwd(),help="Application directory, defaults to current directory")
        if shared:
            cmd.add_argument("--global",dest="shared",action="store_true",help="Use personal installation in the home folder")
        return cmd

    a=command("doctor","Detect tools, overlap and stale map or documentation",True)
    a.add_argument("--instructions",action="store_true",help="Check project rules only, without reading personal rules")
    a.add_argument("--json",action="store_true",help="JSON report for --instructions")
    a=command("map","Show a Git project overview and optionally refresh its cache")
    a.add_argument("--write",action="store_true")
    a.add_argument("--force",action="store_true",help="Rebuild private cache after preserving any manual notes")
    a.add_argument("--in-dir",default=".")
    a.add_argument("--limit",type=int,default=5)
    for n,label in [("find","Find names and likely references"),("outline","List declarations"),("changes","Working tree vs HEAD or a merge base"),
                    ("deps","Inspect direct imports"),("tests","Rank relevant test paths")]:
        a=command(n,label)
        if n=="find": a.add_argument("symbol")
        elif n=="changes": a.add_argument("--base")
        else: a.add_argument("path")
        if n in ("find","changes"): a.add_argument("--in-dir",default=".")
        a.add_argument("--limit",type=int,default=16)
    for name,summary in [("install","Optional persistent setup for coding agents"),("update","Refresh owned files, optionally change profile"),
                         ("verify","Compare all installed files with this release"),("uninstall","Remove only locally owned content"),
                         ("rollback","Undo the last successful scoped change")]:
        a=command(name,summary,True)
        a.set_defaults(native=None,agents=None,profile=None,skills=None,dry_run=False,interactive=False,no_map=False,verbose=False)
        if name!="verify":
            a.add_argument("--dry-run",action="store_true")
            a.add_argument("--verbose",action="store_true")
        if name in ("install","update"):
            a.add_argument("--profile",choices=[*PROFILES,"custom","aware"],help="aware installs a personal rule only (--global)")
            a.add_argument("--skills",help="Comma-separated names for custom")
            a.add_argument("--agents",help="auto, all or comma-separated "+", ".join(install.AGENTS))
            a.add_argument("--native",choices=["off","agents","claude"],help="Optional thin native picker files")
            a.add_argument("--interactive",action="store_true")
            a.add_argument("--no-map",action="store_true",help="Skip private map generation")
    a=command("route","Suggest optional workflows on request",True)
    a.add_argument("task",nargs="?",default="")
    a.add_argument("--mode",choices=MODES)
    a.add_argument("--skill",choices=sorted(CARDS))
    a.add_argument("--file",action="append",default=[],help="Relevant relative path hint, repeatable")
    a.add_argument("--profile",choices=list(PROFILES),help="Preview a named profile")
    output=a.add_mutually_exclusive_group()
    output.add_argument("--json",action="store_true")
    output.add_argument("--read",action="store_true",help="Print only selected bundled instructions")
    a=cmds.add_parser("skills",help="List optional workflows or read one by name")
    a.add_argument("name",nargs="?",choices=sorted(CARDS))
    a.add_argument("--ref",metavar="NOTE",help="Print one companion note of the named workflow")
    a.add_argument("--profile",choices=list(PROFILES),default="fullstack")
    a=cmds.add_parser("parity",help="Compare two trusted HTML files or dedicated snapshot directories")
    a.add_argument("before",type=Path)
    a.add_argument("after",type=Path)
    a.add_argument("--json",action="store_true")
    a=cmds.add_parser("library",help="Search design resources without downloading them")
    a.add_argument("query",nargs="*")
    a.add_argument("--guide",action="store_true",help="Read one matching recipe or focused reference")
    a=cmds.add_parser("snippet",help="Print a CSS or JS example")
    a.add_argument("item",choices=list(SNIPPETS))
    cmds.add_parser("audit",help="Screen a local page. Use audit --help for options")
    return p


def project_root(folder):
    if not folder.is_dir():
        raise ValueError("Choose an existing directory. Paths containing spaces should be quoted.")
    return folder.resolve()


def detected_stack(target):
    if not (target/".git").exists(): return None
    try:
        state=install.state_dir(target)
        raw=install.read(state/"map.md")
        if raw:
            match=re.search(rb"\n(Frontend|Backend|Full-stack) hints",raw)
            if match: return match[1].decode()
    except (ValueError,OSError):
        pass
    return None


def classify(args):
    bundle=None
    if args.profile:
        names=select(args.profile)
    else:
        for root in ([Path.home().resolve()] if args.shared else [args.target,Path.home().resolve()]):
            bundle=install.read_json(install.safe(root,".scopekit/bundle.json"))
            if bundle is not None: break
        names=bundle["skills"] if bundle is not None else list(CARDS)
        if not isinstance(names,list) or not names or not set(names)<=CARDS.keys():
            raise ValueError("Invalid bundle. Verify installation.")
    decision=route(args.task,names,args.file,args.mode,args.skill,lambda: detected_stack(args.target))
    frontend.local_guides(decision,args.target,args.file,names)
    if args.json:
        print(json.dumps(decision,indent=2))
        return
    print(decision["mode"],"·",decision["risk"],"risk ·",
          "read only" if decision["read_only"] else "respect requested scope")
    print(" → ".join(decision["skills"]) or "Direct response or small edit")
    print("Why:",", ".join(decision["reasons"]))
    print(" ".join(decision["checks"]))
    if decision["guides"]:
        print(" · ".join(frontend.guide_path(k).as_posix() for k in decision["guides"]))
    for term in decision["resources"]:
        library(term)
    if args.read:
        for key in decision["skills"]:
            print("\n##",key,"\n",load(key).split("---\n\n",1)[1])
        for key in decision["guides"]:
            print(guide_text(key))

def guide_text(key):
    return (ROOT/"skills"/frontend.guide_path(key)).read_text(encoding="utf8")

def scope_present(base,shared):
    """Aware installs no bundle, so check the receipt too."""
    if (base/".scopekit/bundle.json").exists(): return True
    try: return install.inspect_state(base,shared)[1] is not None
    except (ValueError,OSError): return False

def cursor_rules(bases):
    """Cursor rule files are pasted by hand, so updates never refresh them."""
    from engine.instructions import MAX_ENTRIES, text_file
    try: current=install.awareness().strip()
    except (ValueError,OSError): current=None
    for base in bases:
        folder=base/".cursor/rules"
        if not folder.is_dir() or folder.is_symlink() or folder.parent.is_symlink(): continue
        for path in sorted(p for p in folder.iterdir() if p.suffix in (".md",".mdc"))[:MAX_ENTRIES]:
            try: text=text_file(path).replace("\r\n","\n")
            except (ValueError,OSError): continue
            if "scopekit" not in text.casefold(): continue
            if current and current in text: print("Cursor rule current:",path)
            else: print("Check Cursor rule:",path,"mentions ScopeKit but differs from this release's Aware rule.")

def diagnose(args):
    root=Path.home().resolve() if args.shared else args.target
    print("Agent hints:",", ".join(install.detect(args.target)))
    state,receipt=install.inspect_state(root,args.shared)
    print("Receipt:",receipt["config"]["profile"] if receipt else "none on this machine")
    print("CLI version:",VERSION)
    if receipt:
        cfg=receipt["config"]
        print("Installed version:",cfg.get("version","unknown"),"·",root/".scopekit")
        if cfg.get("version")!=VERSION:
            print("Versions differ. Review the source and preview the intended update.")
    elif (root/".scopekit"/"bundle.json").exists():
        print("Bundle present without a local receipt. Check team ownership before installing.")
    for base in {root,Path.home().resolve()}:
        for rel in (".agents/skills",".cursor/skills",".claude/skills",".github/skills",".gemini/skills",".windsurf/skills"):
            path=base/rel
            if not path.is_dir() or path.is_symlink(): continue
            overlap=[n for n in CARDS if (path/n/"SKILL.md").is_file() and
                     not (base==root and receipt and rel+'/'+n+'/SKILL.md' in receipt["owned"])]
            if overlap: print("Possible duplicate:",path,", ".join(sorted(overlap)))
        for key in ("AGENTS.override.md",".codex/AGENTS.override.md",".claude/rules/ss-dev-guide.md"):
            if (base/key).is_file(): print("Check precedence:",base/key)
    home=Path.home().resolve()
    cursor_rules(sorted({args.target,home}))
    if args.target!=home and scope_present(home,True) and scope_present(args.target,False):
        print("Both scopes detected. Prefer one instruction source per agent.")
    if not args.shared:
        if nav.enter(args.target):
            names=nav.inventory()[0]
            nav.health(names)
            print(nav.project_map(names,3).splitlines()[2])
    print("File checks only. Confirm client behavior in a fresh chat.")


SNIPPETS = {
    'craft': 'designer/craft.css',
    'motion': 'animator/motion.mjs',
    'sprites': 'sprite-stacking/sprites.mjs',
}

def skill_file(relative):
    return ROOT / 'skills' / relative

def snippet(item):
    source = skill_file(SNIPPETS[item]).read_text(encoding='utf8').splitlines()
    if source and re.fullmatch(r'(?:/[*]|//) ss-dev-guide-owned [a-f0-9]{64}(?: [*]/)?',source[-1]):
        source.pop()
    print('\n'.join(source))
    return 0

def library(query,guide=False):
    terms = query.strip().casefold()
    terms = {'shancn/ui':'shadcn/ui', 'sprite-stacking':'sprite stacking',
             'cloudlab':'cloud lab', 'liquid-glass':'liquid glass',
             'visulaize':'visualize', '3d':'worlds'}.get(terms, terms)
    reference = frontend.ALIASES.get(terms.lstrip("/$"))
    if reference:
        terms = frontend.REFERENCES[reference][0].casefold()
    if guide:
        key=reference or {"shadcn/ui":"shadcn","@lucasmarkes/hairline":"hairline","@astryxdesign/core":"astryx"}.get(terms,terms)
        print(guide_text(key))
        return
    lines = skill_file('design-library/catalog.md').read_text(encoding='utf8').splitlines()
    groups = {s[3:].casefold() for s in lines if s.startswith('## ')}
    matches = 0
    group = ''
    for line in lines:
        if line.startswith('## '):
            group = line[3:]
        elif line.startswith('- ['):
            if terms in groups and terms != group.casefold():
                continue
            if terms not in groups and terms not in line.casefold():
                continue
            print(group, '·', line[2:])
            matches += 1
    if not matches:
        raise ValueError('No match. Try taste, UI, motion, texture, worlds or a name.')
    return 0

def main():
    if sys.argv[1:2]==["audit"]:
        return subprocess.call([sys.executable,"-I",str(ROOT/"web_audit.py"),*sys.argv[2:]])
    args=parser().parse_args()
    if not 1<=getattr(args,"limit",1)<=100: raise ValueError("--limit must be 1 to 100")
    if args.cmd=="doctor" and args.instructions:
        if args.shared: raise ValueError("--instructions cannot be combined with --global")
        from engine.instructions import audit
        report=audit(args.target)
        if args.json:
            print(json.dumps(report,indent=2))
        else:
            print(report["files_checked"],"project files checked. Possible issues for manual review.")
            for f in report["findings"]:
                other = f" (also {f['other_path']}:{f['other_line']})" if "other_path" in f else ""
                print(f"{f['path']}:{f['line']} {f['code']}{other} · {f['check']}")
            if report["truncated"]: print("Limited coverage. Some inputs or findings were skipped.")
        return
    if args.cmd=="doctor" and args.json: raise ValueError("doctor --json requires --instructions")
    if hasattr(args,"target"): args.target=project_root(args.target)
    if args.cmd=="route": return classify(args)
    if args.cmd=="doctor": return diagnose(args)
    if args.cmd=="skills":
        if args.ref:
            if not args.name: raise ValueError("Name a workflow before --ref, such as skills backend-systems --ref risk")
            print(reference(args.name,args.ref))
        elif args.name:
            print(load(args.name))
            notes=references(args.name)
            if notes:
                # Links in the body are relative. Callers usually run from another project.
                print(f"References: {', '.join(notes)}. Print one with skills {args.name} --ref NOTE")
                print("Folder:",skill_file(args.name))
        else:
            for n in select(args.profile): print(f"{n:20} {CARDS[n][0]}")
        return
    if args.cmd=="parity": return parity.run(args)
    if args.cmd=="library": return library(" ".join(args.query),args.guide)
    if args.cmd=="snippet": return snippet(args.item)
    if args.cmd in ("install","update","verify","uninstall","rollback"):
        if args.interactive: install.choose_profile(args)
        mapping=args.cmd in ("install","update") and not args.no_map and not args.dry_run
        if mapping and args.shared:
            # A plain update retains the installed personal profile.
            profile=args.profile
            if not profile:
                _,receipt=install.inspect_state(Path.home().resolve(),True)
                profile=receipt["config"]["profile"] if receipt else None
            if profile=="aware":
                mapping=False
        if mapping:
            if not (args.target/".git").exists():
                print("No Git root at target. Workflows available independently of map.")
                mapping=False
            elif not nav.enter(args.target) or nav.ROOT!=args.target:
                raise ValueError("Expected a trusted Git root. Use --no-map to skip.")
            else:
                # Catch ignore-file or manifest problems before editing instructions.
                nav.cache_map(nav.inventory()[0])
        if install.run(args) is False: return
        if mapping:
            names=nav.inventory()[0]
            try:
                text,path,changed=nav.cache_map(names,True)
            except (ValueError, OSError, KeyError, AttributeError, TypeError) as error:
                raise ValueError(f"Instructions applied. Map refresh failed. Check verify and map --write. {error}") from error
            print(text.splitlines()[2],"·","refreshed" if changed else "reused",path)
        return
    if not nav.enter(args.target): raise ValueError("Use a Git checkout with Git installed.")
    scope=args.path if args.cmd=="outline" else getattr(args,"in_dir",".")
    data=nav.inventory(scope)
    names=data[0]
    if args.cmd=="map":
        if args.in_dir!=".":
            if args.write: raise ValueError("Only full maps can be cached")
            folder=Path(nav.relpath(args.in_dir))
            names={s for s in names if folder in Path(s).parents}
            if not names: raise ValueError("No eligible files in that folder")
            print(nav.project_map(names,args.limit),end="")
        else:
            text,path,changed=nav.cache_map(names,args.write,args.limit,args.force)
            print(text,end="")
            if args.write: print("Refreshed" if changed else "Reused",path)
    elif args.cmd=="tests": nav.related_tests(names,args.path,args.limit)
    elif args.cmd=="deps": nav.imports(args.path,names,args.limit)
    else:
        if args.cmd=="outline": args.in_dir="."
        return nav.navigate(args,*data)


if __name__=="__main__":
    try:
        sys.exit(main())
    except (OSError,ValueError,RuntimeError,KeyError,TypeError,AttributeError,SyntaxError) as error:
        sys.exit("ScopeKit stopped: "+str(error))
