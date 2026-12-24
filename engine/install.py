"""Local installation. File ownership and undo data stay outside the checkout."""
from contextlib import contextmanager
from hashlib import sha256
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import tempfile
import time

from . import VERSION
from .skills import CARDS, ROOT, PROFILES, select, guide, index, load

AGENTS = ("codex","cursor","claude","copilot","gemini","windsurf","generic")
GLOBAL = {"codex":".codex/AGENTS.md", "cursor":".scopekit/CURSOR.md",
          "claude":".claude/rules/scopekit.md","copilot":".copilot/copilot-instructions.md",
          "gemini":".gemini/GEMINI.md","windsurf":".devin/global_rules.md",
          "generic":".scopekit/GENERIC.md"}
PROJECT = dict.fromkeys(AGENTS, "AGENTS.md")
PROJECT.update(claude=".claude/rules/scopekit.md",copilot=".github/copilot-instructions.md",gemini="GEMINI.md")
START = b'<!-- scopekit:start -->'
END = b'<!-- scopekit:end -->'
POINTER = ("Respect scope, rules and secrets. Keep inquiries read-only. Check invariants and failure paths "
           "for money, retries, access and schemas. Read .scopekit/CORE.md only if needed and not loaded.\n")
MAX = 4_000_000

def csv(value):
    return sorted({x.strip() for x in (value or "").split(",") if x.strip()})

def detect(project):
    home = Path.home()
    bins = {"cursor":"cursor","codex":"codex","claude":"claude","gemini":"gemini",
            "copilot":"copilot","windsurf":"windsurf"}
    found = {name for name, cmd in bins.items()
             if shutil.which(cmd) or any((base/("."+name)).is_dir() for base in (home,project))}
    if (project/".github/copilot-instructions.md").exists(): found.add("copilot")
    if (home/".devin").exists(): found.add("windsurf")
    if os.getenv("CODEX_HOME"): found.add("codex")
    if os.getenv("CLAUDE_CONFIG_DIR"): found.add("claude")
    return sorted(found or {"generic"})

def configuration(args, previous=None):
    last = previous or {}
    profile = args.profile or last.get("profile","fullstack")
    requested = csv(args.skills) if args.skills is not None else (last.get("skills",[]) if profile=="custom" else [])
    if profile == "aware":
        if not args.shared or args.skills is not None or args.native not in (None,"off"):
            raise ValueError("Use --profile aware with --global, without native skills or a skill list.")
        skills = []
    else:
        skills = select(profile,requested)
    if args.agents is None and previous: agents=last["agents"]
    elif args.agents=="all": agents=list(AGENTS[:-1])
    elif args.agents in (None,"auto"): agents=detect(args.target)
    else: agents=csv(args.agents)
    if not agents or not set(agents)<=set(AGENTS): raise ValueError("Unknown agent. Use "+", ".join(AGENTS))
    native="off" if profile=="aware" else args.native or last.get("native","off")
    if native not in ("off","agents","claude"): raise ValueError("Invalid native selection")
    return dict(version=VERSION,profile=profile,skills=skills,agents=sorted(agents),native=native)

def encode(value):
    return (json.dumps(value,indent=2,sort_keys=True,ensure_ascii=False)+"\n").encode()

def digest(data):
    return None if data is None else sha256(data).hexdigest()

def read(path):
    if path.is_symlink(): raise ValueError(f"Refusing link: {path}")
    if not path.exists(): return None
    st=path.stat()
    if not stat.S_ISREG(st.st_mode) or st.st_nlink!=1 or st.st_size>MAX:
        raise ValueError(f"Inspect non-regular, oversized or linked path: {path}")
    return path.read_bytes()

def safe(base,key):
    parts=PurePosixPath(key).parts
    if (not parts or PurePosixPath(key).is_absolute() or '..' in parts or
        any(not re.fullmatch(r'[a-zA-Z0-9_.-]+',part) for part in parts)):
        raise ValueError("Invalid managed relative path")
    p=base.joinpath(*parts)
    if any(d.is_symlink() for d in [p,*p.parents] if d!=base and base in d.parents):
        raise ValueError(f"Refusing symlink in path: {p}")
    if p.resolve()!=p: raise ValueError(f"Indirect target: {p}")
    return p

def state_dir(base, shared=False):
    key = sha256(os.fsencode(base)).hexdigest()[:24]
    return safe(Path.home().resolve(), ".scopekit-state/"+("global" if shared else key))

def read_json(path):
    data=read(path)
    if data is None: return None
    try: result=json.loads(data)
    except (ValueError,UnicodeError) as e: raise ValueError(f"Invalid state at {path}") from e
    if not isinstance(result,dict): raise ValueError(f"Expected JSON object: {path}")
    return result

def atomic(path, old, data, mode=None):
    if read(path)!=old: raise ValueError(f"Concurrent edit at {path}")
    if data is None:
        if old is not None: path.unlink()
        return
    path.parent.mkdir(parents=True,exist_ok=True)
    if mode is None: mode=stat.S_IMODE(path.stat().st_mode) if old is not None else 0o600
    fd,tmp=tempfile.mkstemp(dir=str(path.parent))
    try:
        with os.fdopen(fd,'wb') as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.chmod(tmp,mode)
        if read(path)!=old: raise ValueError(f"Concurrent edit at {path}")
        if old is None:
            os.link(tmp,path)
        else: os.replace(tmp,path)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)

def managed_block(text):
    return START+b"\n"+text.encode()+END

def awareness():
    # Point at this trusted checkout, never at a project's local kit.py.
    text=(ROOT/"core/awareness.md").read_text(encoding="utf-8")
    path=str(ROOT/"kit.py")
    if not re.fullmatch(r"[\w ./~:()\\-]+",path):
        raise ValueError("Choose a simple ScopeKit checkout path without shell or markup characters.")
    command=('py -3' if os.name=='nt' else 'python3')+' -I "'+path+'"'
    return text.replace('python3 -I "$HOME/scopekit/kit.py"',command)

def render(conf, shared):
    if conf.get("profile")=="aware":
        if not shared or conf["skills"] or conf["native"]!="off":
            raise ValueError("Invalid personal awareness configuration")
        rule=awareness()
        files,blocks={},{}
        for target in sorted({GLOBAL[x] for x in conf["agents"]}):
            if target.startswith(".scopekit/"):
                files[target]=rule.encode()
            else:
                blocks[target]=managed_block(rule)
        return files,blocks
    prefix="~/.scopekit" if shared else ".scopekit"
    files={}
    names=conf["skills"]
    core=guide(names,prefix)
    files[".scopekit/CORE.md"]=core.encode()
    files[".scopekit/INDEX.md"]=index(names).encode()
    files[".scopekit/bundle.json"]=encode(conf)
    files[".scopekit/LICENSE"]=(ROOT/"LICENSE").read_bytes()
    files[".scopekit/NOTICE.md"]=(ROOT/"NOTICE.md").read_bytes()
    for name in names:
        load(name)
        folder=ROOT/"skills"/name
        if folder.is_symlink(): raise ValueError(f"Unexpected skill link: {folder}")
        for p in sorted(folder.rglob("*")):
            if p.is_symlink(): raise ValueError("Unexpected linked file")
            if p.is_file() and (p.suffix in {".md",".mjs",".css",".yaml"} or p.name=="LICENSE"):
                body = read(p)
                if p.suffix == ".md" and "designer" not in names and name == "ui-review":
                    body = body.replace(b"Use the [designer checklist](../designer/craft.md) for relevant screens. ", b"")
                files[".scopekit/"+p.relative_to(ROOT).as_posix()] = body
        if conf["native"]!="off":
            native="."+conf["native"]+"/skills/"+name+"/"
            extra="disable-model-invocation: true\n" if (folder/"agents/openai.yaml").exists() else ""
            body=(f"---\nname: {name}\ndescription: {CARDS[name][0]}.\n"+extra+
                  f"---\n\nRead {prefix}/skills/{name}/SKILL.md once. Resolve its references beside that file. Respect user scope.\n")
            files[native+"SKILL.md"]=body.encode()
            if extra: files[native+"agents/openai.yaml"]=read(folder/"agents/openai.yaml")
    adapters=GLOBAL if shared else PROJECT
    hooks=set(adapters[x] for x in conf["agents"])
    blocks={}
    for target in sorted(hooks):
        text=core
        if not shared and target!="AGENTS.md" and "AGENTS.md" in hooks:
            text=POINTER
        if target.startswith(".scopekit/"): files[target]=text.encode()
        else: blocks[target]=managed_block(text)
    return files,blocks

def block_parts(data, expected, key):
    if data is None or data.count(START)!=1 or data.count(END)!=1:
        raise ValueError("Missing or ambiguous managed section: "+key)
    pos=data.index(START)
    end=data.index(END)+len(END)
    region=data[pos:end]
    if digest(region)!=expected["hash"]: raise ValueError("Edited managed section: "+key)
    return data[:pos],region,data[end:]

def valid_key(key):
    return (key in set(GLOBAL.values())|set(PROJECT.values()) or key.startswith(".scopekit/")
            or re.fullmatch(r"\.(?:agents|claude)/skills/[a-z0-9-]+/(SKILL.md|agents/openai.yaml)",key))

def inspect_state(base, shared):
    state=state_dir(base,shared)
    cfg=read_json(state/'owned.json')
    if cfg is not None:
        try:
            if not isinstance(cfg["owned"],dict) or not isinstance(cfg["config"],dict): raise TypeError
            if any(not valid_key(k) or not isinstance(v,dict) or "hash" not in v for k,v in cfg["owned"].items()): raise TypeError
            if not {"profile","skills","agents","native"}<=cfg["config"].keys(): raise TypeError
        except (KeyError,TypeError,AttributeError):
            raise ValueError("Invalid installation manifest. Restore from the private backup.")
    return state,cfg

def build(base,shared,prior,conf):
    files,blocks=render(conf,shared) if conf else ({},{})
    previous=prior["owned"] if prior else {}
    changes={}
    owned={}
    for key in sorted(set(files)|set(blocks)|set(previous)):
        if not valid_key(key): raise ValueError("Unknown managed path")
        path=safe(base,key)
        old=read(path)
        entry=previous.get(key)
        if entry and entry.get("section"):
            pre,region,post=block_parts(old,entry,key)
            if key in blocks:
                new=pre+blocks[key]+post
                owned[key]={**entry,"hash":digest(blocks[key])}
            else:
                sep=entry["sep"].encode()
                if sep and pre.endswith(sep) and post in (b"",b"\n"): pre=pre[:-len(sep)]
                if post==b"\n": post=b""
                new=pre+post
                if not new and entry["created"]: new=None
        elif key in blocks:
            data=old or b""
            data.decode("utf-8")
            if START in data or END in data or b"\x00" in data:
                raise ValueError(f"Unowned section or invalid instructions at {key}. Inspect before installing.")
            if b"ss-dev-guide:" in data:
                raise ValueError("Existing Devkit global rule detected. Use project scope or remove its old managed installation first.")
            sep=b"\n\n" if data else b""
            new=data+sep+blocks[key]+b"\n"
            owned[key]={"section":True,"hash":digest(blocks[key]),"created":old is None,"sep":sep.decode()}
        else:
            if entry and digest(old)!=entry["hash"]: raise ValueError("Changed or missing managed file: "+key)
            if not entry and old is not None: raise ValueError("Existing file preserved: "+key)
            if not entry and key.endswith("/SKILL.md") and path.parent.is_dir() and any(
                    p.is_symlink() or p.is_file() for p in path.parent.rglob('*')):
                raise ValueError("Existing skill directory preserved: "+key)
            new=files.get(key)
            if new is not None: owned[key]={"hash":digest(new)}
        if new!=old: changes[key]=(old,new)
    return changes,({"config":conf,"owned":owned} if conf else None)

@contextmanager
def locked(state):
    state.mkdir(mode=0o700,parents=True,exist_ok=True)
    lock=state/"write.lock"
    try: lock.mkdir()
    except FileExistsError: raise ValueError("Another operation or interrupted write. Inspect "+str(lock))
    try: yield
    finally: lock.rmdir()

def commit(base,state,changes,after):
    # Snapshot all affected originals before the first replacement. Backups stay outside Git.
    statefile=state/"owned.json"
    edits=dict(changes)
    edits["!state"]=(read(statefile),encode(after) if after else None)
    backup=state/("undo-"+str(time.time_ns()))
    backup.mkdir(mode=0o700)
    records={}
    def path(key):
        return statefile if key=="!state" else safe(base,key)
    for i,(key,(old,new)) in enumerate(edits.items()):
        p=path(key)
        if read(p)!=old: raise ValueError("Concurrent edit before backup")
        if old is not None: atomic(backup/str(i),None,old)
        records[key]={"id":i,"old":digest(old),"new":digest(new),
                      "mode":stat.S_IMODE(p.stat().st_mode) if old is not None else None}
    atomic(backup/"record.json",None,encode(records))
    applied=[]
    try:
        for key,(old,new) in edits.items():
            if old==new: continue
            atomic(path(key),old,new)
            applied.append(key)
        for key,(_,new) in edits.items():
            if read(path(key)) != new:
                raise ValueError("Post-write check failed at "+key)
        atomic(backup/"complete",None,b"ok\n")
    except BaseException:
        for key in reversed(applied):
            old,new=edits[key]
            atomic(path(key),new,old,records[key]["mode"])
        raise
    print("Backup",backup)

def rollback(base,state,dry):
    backups=sorted((p for p in state.glob('undo-*') if not p.is_symlink() and (p/'complete').is_file()), reverse=True)
    if not backups: raise ValueError("No successful installation transaction to undo.")
    top=backups[0]
    records=read_json(top/"record.json")
    if not records or "!state" not in records: raise ValueError("Invalid rollback record")
    changes={}
    for key,entry in records.items():
        if key!="!state" and not valid_key(key): raise ValueError("Invalid backup path")
        path=state/"owned.json" if key=="!state" else safe(base,key)
        current=read(path)
        old=read(safe(top,str(int(entry["id"])))) if entry["old"] is not None else None
        if digest(current)!=entry["new"] or digest(old)!=entry["old"]:
            raise ValueError("Rollback conflict. No writes: "+key)
        if key=="!state":
            before=json.loads(old) if old else None
        else: changes[key]=(current,old)
    print("Undo",top.name,len(changes),"paths")
    if not dry:
        commit(base,state,changes,before)
        for k,v in records.items():
            if k!="!state" and v["mode"] is not None:
                os.chmod(safe(base,k),v["mode"])

def choose_profile(args):
    base=Path.home().resolve() if args.shared else args.target
    _,prior=inspect_state(base,args.shared)
    default=prior["config"]["profile"] if prior and prior["config"]["profile"]=="aware" else "fullstack"
    args.profile=input(f"Profile [{default}]: ").strip() or default
    if args.profile=="custom": args.skills=input("Skills, comma-separated: ").strip()
    args.agents=input("Agents [auto]: ").strip() or "auto"

def run(args):
    shared=args.shared
    base=Path.home().resolve() if shared else args.target
    state,_=inspect_state(base,shared)
    action=args.cmd
    if not shared and base==Path.home().resolve(): raise ValueError("Choose a project root, not your home folder.")
    if not shared and base==ROOT and action in ("install","update"):
        raise ValueError("Point --target at your application, not the toolkit checkout.")
    def operation():
        _,prior=inspect_state(base,shared)
        if action=="rollback": return rollback(base,state,args.dry_run)
        if action in ("update","verify") and not prior:
            raise ValueError("No local installation receipt for this scope. Check --target or --global.")
        if action=="uninstall" and not prior:
            print("No locally owned installation. No changes.")
            return
        conf=configuration(args,prior and prior["config"]) if action!="uninstall" else None
        if conf:
            if conf["profile"]=="aware":
                print("aware · personal rule only ·",", ".join(conf["agents"]))
            else:
                print(conf["profile"],len(conf["skills"]),"workflows ·",", ".join(conf["agents"]), "· native:", conf["native"])
            if not shared and (Path.home()/".scopekit/bundle.json").exists():
                print("Personal ScopeKit found. Check duplicate instruction sources with doctor.")
            if shared:
                if "codex" in conf["agents"] and os.environ.get("CODEX_HOME") and Path(os.environ["CODEX_HOME"]).expanduser().resolve()!=base/".codex":
                    raise ValueError("Custom CODEX_HOME. Use project scope or choose different agents.")
                if "claude" in conf["agents"] and os.environ.get("CLAUDE_CONFIG_DIR") and Path(os.environ["CLAUDE_CONFIG_DIR"]).expanduser().resolve()!=base/".claude":
                    raise ValueError("Custom CLAUDE_CONFIG_DIR. Use project scope or choose different agents.")
                if "claude" in conf["agents"] and (base/'.claude/rules/ss-dev-guide.md').exists():
                    raise ValueError("Legacy global Devkit rule found. Resolve overlaps before installing globally.")
            if "codex" in conf["agents"]:
                override=safe(base,".codex/AGENTS.override.md" if shared else "AGENTS.override.md")
                if override.is_file() and read(override).strip():
                    raise ValueError("An active Codex override takes precedence. Reconcile it or select other agents.")
            if shared and "cursor" in conf["agents"]: print("Manual step: paste ~/.scopekit/CURSOR.md once into Cursor User Rules.")
            if shared and "generic" in conf["agents"]: print("Manual step: import ~/.scopekit/GENERIC.md in your client.")
        changes,receipt=build(base,shared,prior,conf)
        if action=="verify":
            if changes or receipt!=prior: raise ValueError("Drift detected. Preview update or check selected profile.")
            print("Verified managed files and adapter blocks. Check client discovery in a new session.")
            return
        print(len(changes),"changed paths under",base)
        if args.dry_run or args.interactive or args.verbose:
            for k,(old,new) in changes.items():
                print("-" if new is None else "+" if old is None else "~",k)
        if args.dry_run: return
        if not changes and prior==receipt:
            print("Already current.")
            return
        if args.interactive and input("Apply [y/N]? ").lower()!="y": return False
        commit(base,state,changes,receipt)
        print("Applied. Start a fresh session." if conf else "Removed managed content. Remove any manually pasted text separately.")
    if action=="verify" or args.dry_run: return operation()
    with locked(state): return operation()
