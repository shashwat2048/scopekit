#!/usr/bin/env python3
"""Local project navigation, frontend references and UI checks."""
from .install import state_dir, safe, read, read_json, atomic, encode, digest
import ast
from collections import Counter
import difflib

import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

import warnings

MAX_BYTES = 2_000_000
EXT = {'.js','.jsx','.ts','.tsx','.cjs','.mjs','.cts','.mts','.py','.pyi'}
PYTHON = {'.py','.pyi'}
SKIP = {'.venv','venv','env','node_modules','__pycache__','staticfiles','site-packages',
        '.mypy_cache','.pytest_cache','.tox','.git','.next','.nuxt','dist','build','out',
        'coverage','.turbo','vendor','generated','__generated__','.agent-docs','.cache',
        '.scopekit','.scopekit-state','coverage','target','__snapshots__','Pods','pods','obj','.gradle','.idea','.terraform','secrets','__fixtures_generated__','.ssh','.aws','.gnupg','.direnv','.pnpm-store','.yarn'}
FUN = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
ROOT = Path.cwd().resolve()
def enter(folder):
    global ROOT
    if any(k in os.environ for k in ('GIT_DIR','GIT_WORK_TREE','GIT_INDEX_FILE','GIT_COMMON_DIR')):
        raise ValueError('Clear Git workspace overrides before mapping')
    os.chdir(folder)
    raw=git('rev-parse','--show-toplevel', optional=True)
    if not raw:
        return False
    ROOT=Path(os.fsdecode(raw.rstrip(b'\n'))).resolve()
    os.chdir(ROOT)
    warnings.filterwarnings('ignore', category=SyntaxWarning)
    return True

def git(*args, optional=False, index_file=None):
    env = {**os.environ, 'GIT_NO_LAZY_FETCH':'1', 'GIT_TERMINAL_PROMPT':'0'}
    if index_file: env['GIT_INDEX_FILE']=str(index_file)
    p = subprocess.run(['git','--no-optional-locks','-c','core.fsmonitor=false',*args],
                       capture_output=True, env=env)
    if p.returncode and not optional:
        raise ValueError('Git could not complete '+args[0]+'. Check the Git checkout and local ref.')
    return p.stdout if not p.returncode else b''

def paths(*args):
    return {os.fsdecode(x) for x in git(*args).split(b'\0') if x}

def changed_paths(*args):
    # git diff can rewrite the index despite --no-optional-locks. Give it a disposable copy.
    source=Path(os.fsdecode(git('rev-parse','--git-path','index').rstrip(b'\n')))
    with tempfile.TemporaryDirectory() as folder:
        copy=Path(folder).resolve()/'index'
        # Keep the timestamp because Git uses it to detect recently edited files.
        if source.is_file(): shutil.copy2(source,copy)
        raw=git('diff','--no-ext-diff','--no-textconv','--no-renames','--ignore-submodules=all','--name-only','-z',*args,index_file=copy)
    return {os.fsdecode(x) for x in raw.split(b'\0') if x}

def wanted(name):
    p=Path(name)
    if p.is_absolute() or '..' in p.parts or not name.isprintable() or '`' in name:
        return False
    parts=[part.lower() for part in p.parts]
    if '.agents' in parts or '.claude' in parts or '.git' in parts or parts[0] in {'.codex','.gemini','.devin'}: return False
    if parts[-1] in {'.netrc','.npmrc','id_rsa','id_ed25519','local.settings.json','settings.local.py','auth.json'}: return False
    if any(ch in name for ch in '<>|'): return False
    if p.suffix.lower() in {'.exe','.zip','.dll','.so','.bin','.png','.jpg','.jpeg','.webp','.avif','.mp4','.mov','.pdf','.gif','.woff','.woff2','.ttf','.pyc','.pyo','.class','.a','.jar','.sqlite','.sqlite3','.db','.gz','.bz2','.tar','.mp3','.wav','.xlsx','.docx','.iso','.dat','.wasm','.der','.pfx','.min','.log','.map'}: return False
    if SKIP.intersection(parts) or any(re.search(r'(^\.env|(?:^|[._-])(?:secrets?|credentials?|local_settings|private[_-]?key|tokens?)(?:[._-]|$))',s) for s in parts):
        return False
    return not parts[-1].endswith(('.pem','.key','.p12','.min.js','.generated.ts','.generated.tsx','.bundle.js'))

def safe_read(name):
    p = Path(name)
    if not wanted(name) or p.resolve() != ROOT / p or not p.is_file() or p.stat().st_size > MAX_BYTES:
        raise ValueError('Ineligible file')
    data=p.read_bytes()
    if b'\0' in data or len(data)>MAX_BYTES:
        raise ValueError('Non-text or too large')
    return data

def pathspec(scope):
    # Treat user paths literally, including Git magic and glob characters.
    path=relpath(scope)
    return ['--', ':(literal)'+path] if path!='.' else ['--']

def inventory(scope='.'):
    spec=pathspec(scope)
    filters=[]
    for name in ('.cursorignore','.agentignore','.scopeignore'):
        p=Path(name)
        if p.is_symlink(): raise ValueError('Review symlink at '+name)
        if p.is_file(): filters.append('--exclude-from='+name)
    tracked=paths('ls-files','--cached','-z',*spec)
    blocked=paths('ls-files','--cached','--ignored','--exclude-standard',*filters,'-z',*spec)
    new=paths('ls-files','--others','--exclude-standard',*filters,'-z',*spec)
    names={s for s in (tracked | new) - blocked if wanted(s) and Path(s).resolve()==ROOT/s and Path(s).is_file() and Path(s).stat().st_size<=MAX_BYTES}
    return names,new,blocked,filters

def scope(node):
    return min([node.lineno] + [d.lineno for d in node.decorator_list]), node.end_lineno

def symbols(tree):
    def walk(node, parent=''):
        for child in ast.iter_child_nodes(node):
            prefix = parent
            if isinstance(child, FUN):
                prefix = parent + child.name
                yield (*scope(child), prefix)
                prefix += '.'
            yield from walk(child, prefix)
    return sorted(walk(tree))


# The JS index is deliberately approximate. Use the editor's TS service for precise references.
JS_DEF = re.compile(r'^\s*(?:export\s+)?(?:default\s+)?(?:declare\s+)?(?:abstract\s+)?(?:async\s+)?(?:function(?:\s*\*\s*|\s+)|(?:class|interface|enum|type|const|let|var|namespace)\s+)([\w$]+)')
JS_TOKEN = re.compile(r'//[^\n]*|/\*[\s\S]*?\*/|"(?:\\.|[^"\\\n])*"|\x27(?:\\.|[^\x27\\\n])*\x27|`(?:\\.|[^`\\])*`')

def index(data,name,term=None):
    refs=set()
    if Path(name).suffix in PYTHON:
        tree=ast.parse(data,filename=name)
        sections=symbols(tree)
        if term:
            for n in ast.walk(tree):
                key=(n.id if isinstance(n,ast.Name) else n.attr if isinstance(n,ast.Attribute)
                     else n.name if isinstance(n,ast.alias) else None)
                if key and term in key.casefold(): refs.add(n.lineno)
    else:
        text=JS_TOKEN.sub(lambda m:' ' + '\n'*m[0].count('\n'),data.decode('utf-8-sig'))
        lines=text.splitlines()
        starts=[]
        for i,line in enumerate(lines,1):
            m=JS_DEF.match(line)
            if m: starts.append((i,m[1]))
            if term and term in line.casefold() and not (m and term in m[1].casefold()):
                refs.add(i)
        sections=[(i,starts[j+1][0]-1 if j+1<len(starts) else len(lines),label)
                  for j,(i,label) in enumerate(starts)]
    return sections,sorted(refs)

def changed_symbols(data, name, ranges):
    sections = index(data,name)[0]
    out = []
    for lo, hi in ranges:
        remaining = [(lo,hi)]
        # Attribute edits to the innermost class or function, including decorators.
        for start,end,label in sorted(sections,key=lambda x:x[1]-x[0]):
            keep = []
            for a,b in remaining:
                if max(a,start)>min(b,end):
                    keep.append((a,b))
                    continue
                out.append((start,label))
                if a<start: keep.append((a,start-1))
                if end<b: keep.append((end+1,b))
            remaining = keep
            if not remaining: break
        out.extend((a,'<module>') for a,b in remaining)
    items=sorted(set(out))
    return ', '.join(f'{label}@{line}' for line,label in items[:8]) + (f' (+{len(items)-8})' if len(items)>8 else '')

def changes(name, old, new):
    a,b=old.splitlines(),new.splitlines()
    if a == b: return 'no line content change (mode, staging or line endings)'
    if len(a)+len(b)>30000:
        return 'large diff, inspect directly'
    parts=[x for x in difflib.SequenceMatcher(None,a,b).get_opcodes() if x[0]!='equal']
    left=[(i+1,j) for _,i,j,k,m in parts if i<j]
    right=[(k+1,m) for _,i,j,k,m in parts if k<m]
    out=[]
    if right: out.append('now ' + changed_symbols(new,name,right))
    if left: out.append('base ' + changed_symbols(old,name,left))
    return ' | '.join(out)

def relpath(value):
    p=Path(value)
    if p.is_absolute() or '..' in p.parts: raise ValueError('Use a repo-relative path.')
    return p.as_posix()

def navigate(args,names,new,blocked,filters):
    rows=[]; secondary=[]; errors=[]
    term=None
    known=names
    if args.cmd=='changes':
        rev='HEAD'
        if args.base:
            if args.base.startswith('-') or not re.fullmatch(r'[A-Za-z0-9_./-]+',args.base):
                raise ValueError('Invalid base ref')
            rev=git('merge-base','HEAD',args.base).decode().strip()
        born=git('rev-parse','--verify','HEAD',optional=True)
        if born:
            changed=changed_paths(rev,*pathspec(args.in_dir))|new
            tracked=paths('ls-tree','-r','--name-only','-z',rev,*pathspec(args.in_dir))
        else:
            changed,tracked=names,set()
        known=names|tracked
        selected={s for s in changed-blocked if wanted(s) and (s in names or (not filters and s in tracked and not os.path.lexists(s) and not git('check-ignore','--no-index','--',s,optional=True)))}
    elif args.cmd=='outline':
        path=relpath(args.path)
        if path not in names or Path(path).suffix not in EXT: raise ValueError('Select an eligible Python or JS/TS source file.')
        selected={path}
    else:
        selected=names
        term=args.symbol.strip().casefold()
        if not term: raise ValueError('Specify a symbol.')
    folder=Path(relpath(args.in_dir))
    # A mistyped folder must not look like a clean result. Deleted folders remain valid.
    if not folder.is_dir() and not any(folder in Path(s).parents for s in known):
        print('No such folder:',args.in_dir,file=sys.stderr)
    if args.cmd=='changes':
        if filters: print('With ignore filters, deleted files outside the current index may be omitted.')
        print('Working tree vs',rev[:12] if born else 'empty tree','including untracked files. JS/TS locations are approximate.')
    for name in sorted(selected):
        if folder not in Path(name).parents: continue
        ext=Path(name).suffix
        if ext not in EXT:
            if args.cmd=='changes': secondary.append(name+' (path only)')
            continue
        try:
            if args.cmd=='changes':
                old=b''
                if name in tracked:
                    obj=rev+':'+name
                    if int(git('cat-file','-s',obj))>MAX_BYTES: raise ValueError('Large blob')
                    old=git('cat-file','blob',obj)
                data=safe_read(name) if name in names else b''
                rows.append(name+' '+changes(name,old,data))
                continue
            data=safe_read(name)
            if term and term.isascii() and term.rsplit('.',1)[-1].encode() not in data.lower(): continue
            sections,refs=index(data,name,term)
            for start,end,label in sections:
                if not term or term in (label if '.' in term else label.rsplit('.',1)[-1]).casefold():
                    kind='def' if ext in PYTHON else '~decl'
                    rows.append(f'{name}:{start}-{end} {kind} {label}')
            if refs: secondary.append(name+' uses/imports '+','.join(map(str,refs[:10]))+(' …' if len(refs)>10 else ''))
        except (OSError,ValueError,SyntaxError,RecursionError,RuntimeError) as exc:
            errors.append(name+' '+type(exc).__name__)
    rows+=secondary
    for row in rows[:args.limit]: print(row[:400])
    print(f'{len(rows)} rows, {max(0,len(rows)-args.limit)} hidden, {len(errors)} unreadable')
    if errors: print(*errors[:5],file=sys.stderr,sep='\n')
    return int(bool(errors))

LAYERS={
    'Entry points':r'(^|/)(index[.]html|main[.](go|java|rs|c|cpp|kt)|Program.cs|manage\.py|(?:app|main|server|index|asgi|wsgi|celery)\.(?:py|[jt]sx?))$',
    'Routes and HTTP':r'(^|/)(urls|views?|routers?|endpoints?|controllers?)(/|\.)|(^|/)(api|route)\.[a-z]+$|(^|/)pages/api/',
    'State and jobs':r'(^|/)(models?|services?|serializers?|schemas?|tasks?|workers?|jobs?|repositories|signals|database|store)(/|\.)',
    'Screens':r'(^|/)(page|layout|error|loading|App)\.[jt]sx?$|(^|/)(screens?|pages)/',
    'Client and UI':r'(^|/)(components|hooks|queries|styles|providers|design-system)/',
    'Tests':r'(_test[.]go$|Tests?[.](java|cs|kt)$|_spec[.]rb$)|(^|/)(__tests__|tests?|test_\w+|e2e)(/|\.)|\.(spec|test)\.',
    'Tooling':r'(^|/)(components[.]json|pyproject.toml|requirements[^/]*\.txt|tsconfig.*json|Makefile|mypy.ini|ruff.toml|pytest.ini|\.pre-commit-config.yaml|\.github/workflows/.*|(?:vitest|playwright|eslint|next|vite|tailwind)\.config\..+)$',
    'Data changes':r'(^|/)(migrations/|schema.prisma|alembic.ini|db/|.*[.]sql$)',
    'Build and package roots':r'(^|/)(go.mod|Cargo.toml|pom.xml|build.gradle|Gemfile|composer.json|Package.swift|mix.exs|Dockerfile|pubspec.yaml|.*[.]csproj)$',
    'Style and conventions':r'(^|/)([.]editorconfig|[.]prettierrc.*|CONTRIBUTING.md|[.]eslintrc.*|[.]ruff.toml)$',
    'Local guidance':r'(^|/)(AGENTS(?:\.override)?\.md|CLAUDE.md|\.cursor/agent_map.py|\.cursor/docs/.*\.md|\.cursor/rules/.*\.mdc)$'
}

def sample(items,limit):
    return ', '.join('`'+s[:180]+'`' for s in items[:limit])+(' (+%d)'%(len(items)-limit) if len(items)>limit else '')

def domains(sources):
    # Group Django application files by the nearest package with conventional
    # markers. Other frameworks are summarized in the starting point list.
    anchors={'apps.py','models.py','urls.py','views.py','admin.py'}
    folders={Path(s).parent for s in sources if Path(s).name in anchors}
    groups={}
    for name in sources:
        p=Path(name)
        for base in p.parents:
            if base in folders:
                groups.setdefault(base.as_posix(),set()).add(p.relative_to(base).parts[0])
                break
    return sorted(groups.items(),key=lambda item:(-len(item[1]),item[0]))

def project_map(names,limit,manifest_cache=None):
    ordered=sorted(names,key=lambda x:(x.count('/'),x))
    sources=[s for s in ordered if Path(s).suffix in EXT]
    counts=Counter(Path(s).suffix for s in ordered if Path(s).suffix in EXT | {'.cs','.go','.rs','.rb','.java','.kt','.php','.swift','.vue','.html','.css','.sql','.c','.cpp','.dart'})
    hints=set(); commands=[]; packages=[]; issues=[]
    signatures={'go.mod':'Go','Cargo.toml':'Rust','pom.xml':'Java','build.gradle':'Gradle',
                'Gemfile':'Ruby','composer.json':'PHP','Package.swift':'Swift','mix.exs':'Elixir',
                'schema.prisma':'Prisma','alembic.ini':'Alembic','Dockerfile':'Docker',
                'manage.py':'Django candidate','tsconfig.json':'TypeScript','pubspec.yaml':'Dart'}
    for s in ordered:
        if Path(s).name in signatures: hints.add(signatures[Path(s).name])
        if 'migrations' in Path(s).parts: hints.add('migrations')
        if Path(s).name=='components.json': hints.add('components.json (check shadcn configuration)')
    if manifest_cache is None: manifest_cache={}

    for s in ordered:
        p=Path(s)
        if p.name not in ('Makefile','package.json','pyproject.toml','Pipfile','manage.py') and not re.fullmatch('requirements.*[.]txt',p.name): continue
        saved_hints=hints
        try:
            signature=stamp(p)
            cached=manifest_cache.get(s,{})
            if cached.get('stamp')==signature:
                hints.update(cached['hints'])
                commands.extend(cached['tasks'])
                packages.extend(cached['packages'])
                continue
            body=safe_read(s).decode('utf8')
            saved_hints=hints
            hints=set()
            task_offset,package_offset=len(commands),len(packages)
            if p.name=='package.json':
                obj=json.loads(body)
                deps=set(obj.get('dependencies',{}))|set(obj.get('devDependencies',{}))
                hints.update(deps.intersection({'@astryxdesign/core','@lucasmarkes/hairline','shadcn','gsap','three','next','react','react-native','vue','svelte','vite','express','fastify','@nestjs/core','typescript','tailwindcss','prisma'}))
                scripts=[k for k in obj.get('scripts',{}) if re.fullmatch(r'(?:dev|start|build|check|test|lint|typecheck|type-check|type:check|e2e|format)(?:[:_-][\w-]+)*',k)]
                packages.append(s)
                if scripts: commands.append(f'- `{s}` scripts · '+sample(sorted(scripts),8))
            elif p.name=='Makefile':
                targets=sorted(set(re.findall(r'^([A-Za-z][\w.-]*):(?!=)',body,re.M)))
                if targets: commands.append(f'- `{s}` targets · '+sample(targets,12))
            else:
                hints.update(re.findall(r'\b(django|djangorestframework|flask|fastapi|celery|redis|psycopg2?|asyncpg|postgresql|sqlalchemy|pytest|ruff|mypy|django-migration-linter)\b',body.lower()))
                if p.name in ('manage.py','pyproject.toml','Pipfile'): packages.append(s)
            manifest_cache[s]={'stamp':signature,'hints':sorted(hints),'tasks':commands[task_offset:],'packages':packages[package_offset:]}
            hints=saved_hints | hints
        except (ValueError,OSError,AttributeError,TypeError,RecursionError,KeyError,UnicodeError):
            hints=saved_hints
            issues.append(s)
    ui=bool(hints & {'@astryxdesign/core','@lucasmarkes/hairline','shadcn','react','next','react-native','vue','svelte'} or counts['.tsx'] or counts['.jsx']
            or any(re.search(LAYERS['Screens'],s) for s in sources)
            or any(re.search(r'^(?:(?:web|public|frontend|client)/)?index[.]html$',s) for s in ordered))
    be=bool(hints & {'django','fastapi','flask','express','fastify','@nestjs/core','celery'} or any(re.search(r'(^|/)(?:(?:manage|api|server|models|urls|views)[.]py|server\.[jt]s|route\.[jt]s|pages/api/.+)$',s) for s in sources))
    mode='Full-stack' if be and ui else 'Backend' if be else 'Frontend' if ui else 'General'
    lines=['# Repository map','',f'{mode} hints · {sum(counts.values())} source files · '+', '.join(f'{ext} {v}' for ext,v in sorted(counts.items())) if counts else f'{mode} hints · No supported source files found.',
           '','Static snapshot. Verify ownership, paths and commands against the current checkout.']
    if hints: lines+=['','Detected names · '+', '.join(sorted(hints))]
    if packages: lines+=['','Packages · '+sample(packages,limit)]
    locks=[s for s in ordered if Path(s).name in {'yarn.lock','package-lock.json','pnpm-lock.yaml','bun.lock','bun.lockb','uv.lock','poetry.lock','Pipfile.lock'}]
    if locks: lines+=['','Lockfiles · '+sample(locks,limit)]
    roots=Counter(s.split('/')[0] if '/' in s else '.' for s in ordered if Path(s).suffix in counts)
    if roots: lines+=['','## Source roots','',sample([f'{k} ({v})' for k,v in roots.most_common()],limit)]
    lines+=['','## Starting points','']
    for title,rx in LAYERS.items():
        paths_=[s for s in ordered if re.search(rx,s) and (title in ('Tooling','Local guidance','Data changes','Style and conventions','Build and package roots') or Path(s).suffix in counts or Path(s).suffix in EXT or s.endswith('.css'))]
        if paths_: lines.append('- '+title+' · '+sample(paths_,limit))
    apps=domains(sources)
    if apps:
        lines+=['','## Python package landmarks','']
        for base,parts in apps[:limit]:
            lines.append('- `'+base+'` · '+sample(sorted(parts),10))
        if len(apps)>limit: lines.append(f'- {len(apps)-limit} other groups. Increase --limit or narrow with --in-dir.')
    if commands: lines+=['','## Declared tasks only, no commands executed','']+commands[:limit]
    if len(commands)>limit: lines.append(f'- {len(commands)-limit} more task lists. Increase --limit.')
    if issues: lines+=['','Unreadable manifests · '+sample(issues,limit)]
    lines+=['','## Navigation','','Use `kit.py find NAME`, `kit.py outline PATH` and `kit.py changes` from the checkout. JS and TS ranges are estimates. Follow dynamic paths with scoped text search.']
    return '\n'.join(lines)+'\n'


def stamp(path):
    st=path.stat()
    return [st.st_size,st.st_mtime_ns,st.st_ctime_ns]

def signature(names):
    return digest(encode([(s,stamp(Path(s))) for s in sorted(names)]))

def cache_map(names, write=False, limit=5, force=False):
    state=state_dir(ROOT)
    cache=state/'map.json'
    data=None if force else read_json(cache)
    data=data or {}
    stamp_now=signature(names)
    target=state/'map.md'
    old=read(target)
    if old and not data and not force:
        raise ValueError("Unmanaged cache file. Preserve any notes before --force.")
    if data and digest(old)!=data.get('hash'):
        raise ValueError("Cached map edited. Preserve your notes, then refresh with --force.")
    if data.get('signature')==stamp_now and old and limit==data.get('limit'):
        return old.decode('utf8'),target,False
    facts={k:v for k,v in data.get('facts',{}).items() if k in names}
    text=project_map(names,limit,facts)
    if write:
        payload=encode(dict(signature=stamp_now,limit=limit,facts=facts,hash=digest(text.encode())))
        if len(payload)>4_000_000: raise ValueError("Map cache exceeds 4 MB. Use map --in-dir.")
        state.mkdir(parents=True,mode=0o700,exist_ok=True)
        if old!=text.encode(): atomic(target,old,text.encode())
        atomic(cache,read(cache),payload)
    return text,target,True

def related_tests(names,query,limit):
    words=set(re.findall('[a-z0-9]+',re.sub(r'([a-z])([A-Z])',r'\1 \2',query).lower()))
    words-=set('test tests src py spec ts tsx js jsx api app web index'.split())
    ranks=[]
    for s in names:
        if not re.search(LAYERS['Tests'],s): continue
        tokens=set(re.findall('[a-z0-9]+',re.sub(r'([a-z])([A-Z])',r'\1 \2',s).lower()))
        score=4*len(tokens & words)
        score+=sum(w in s.lower() for w in words if len(w)>3)
        if score or not words: ranks.append((-score,s))
    print("Test candidates by path. Confirm coverage before running.")
    for _,s in sorted(ranks)[:limit]: print(s)
    if not ranks: print("No path match. Use find for symbol references.")

def imports(name,names,limit):
    name=relpath(name)
    if name not in names or Path(name).suffix not in EXT:
        raise ValueError("Choose an eligible Python or JavaScript/TypeScript source.")
    data=safe_read(name)
    deps=set()
    if Path(name).suffix in PYTHON:
        for n in ast.walk(ast.parse(data)):
            if isinstance(n,ast.Import): deps.update(x.name for x in n.names)
            if isinstance(n,ast.ImportFrom):
                parent='.'*n.level+(n.module or '')
                deps.add(parent)
                deps.update(parent+('.' if n.module else '')+x.name for x in n.names if x.name!='*')
    else:
        deps.update(re.findall(r'''(?:from\s+|import\s*(?:\(\s*)?|require\(\s*)['"]([\w@./-]+)['"]''',data.decode('utf8')))
    print("Static imports and possible local matches")
    for dep in sorted(deps)[:limit]:
        if Path(name).suffix in PYTHON:
            dots=len(dep)-len(dep.lstrip('.'))
            root=Path(name).parent
            for _ in range(max(0,dots-1)): root=root.parent
            base=Path(dep[dots:].replace('.','/'))
            hint=str(root/base if dots else base)
        else:
            hint=os.path.normpath(str(Path(name).parent/dep)) if dep.startswith('.') else dep
        hint=Path(hint).as_posix()
        choices={hint}
        for ext in EXT:
            choices.update({hint+ext,hint+'/index'+ext,hint+'/__init__'+ext})
        paths=sorted(names & choices)
        print(dep, ' → '+', '.join(paths[:3]) if paths else '')

def health(names):
    state=state_dir(ROOT)
    data=read_json(state/'map.json')
    ok=data and data.get('signature')==signature(names) and data.get('hash')==digest(read(state/'map.md'))
    print('Map:', 'current' if ok else 'stale' if data else 'not cached')
    bad=[]
    for name in sorted(names):
        if Path(name).name in {'AGENTS.md','CLAUDE.md','GEMINI.md','ARCHITECTURE.md','CONTRIBUTING.md'}:
            try:
                for link in re.findall(r'\]\(([^):# ]+)(?:#[^)]*)?\)',safe_read(name).decode('utf8')):
                    if link.startswith('/') or '%' in link: continue
                    candidate=Path(os.path.normpath(str(Path(name).parent/link)))
                    if '..' not in candidate.parts and not candidate.exists(): bad.append(name)
            except (OSError,ValueError): bad.append(name)
    if bad: print('Check local documentation links in',sample(sorted(set(bad)),8))
    return bool(ok)
