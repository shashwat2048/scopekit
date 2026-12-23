"""Explicit, bounded project instruction checks. Never resolve instruction imports."""
import os
from pathlib import Path
import re
import stat
import subprocess
from itertools import islice

from .install import safe, managed_block, POINTER
from .skills import guide
from .nav import wanted

FIXED = ('AGENTS.md', 'AGENTS.override.md', 'CLAUDE.md', 'GEMINI.md',
         '.github/copilot-instructions.md')
RULES = ('.claude/rules', '.cursor/rules')
FILTERS = ('.cursorignore', '.agentignore', '.scopeignore')
MAX_BYTES, MAX_ENTRIES, MAX_FILES, MAX_FINDINGS = 65536, 128, 32, 64
ADVICE = {
    'duplicate': 'Compare the two sources and check whether both apply.',
    'override': 'Check whether the override shadows team guidance.',
    'fixed-repetition': 'Check whether the repeat count has a specific purpose.',
    'eager-load': 'Check whether this ScopeKit lookup is still needed on every task.',
}


def git(root, *args):
    # No inherited workspace/config redirects, home config, hooks or index refresh.
    env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
    env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM='1',
               GIT_NO_LAZY_FETCH='1', GIT_TERMINAL_PROMPT='0')
    return subprocess.run(['git', '--no-optional-locks', '--literal-pathspecs',
                           '-c', 'core.fsmonitor=false', '-c', 'core.excludesFile='+os.devnull,
                           *args], cwd=root, env=env, capture_output=True, check=True, timeout=10).stdout


def text_file(path):
    info = path.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_size > MAX_BYTES:
        raise ValueError
    with path.open('rb') as stream:
        body = stream.read(MAX_BYTES + 1)
    if len(body) > MAX_BYTES or re.search(rb'[\x00-\x08\x0b-\x0c\x0e-\x1f\x7f]', body):
        raise ValueError
    return body.decode('utf-8-sig')


def eligible(root, report):
    candidates = list(FIXED)
    for folder in RULES:
        try:
            path = safe(root, folder)
            with os.scandir(path) as entries:
                names = [e.name for e in islice(entries, MAX_ENTRIES+1)]
            if len(names) > MAX_ENTRIES:
                # Filesystem order varies. Never take an arbitrary prefix.
                report['truncated'] = True
                continue
            for name in sorted(names):
                if not name.lower().endswith(('.md','.mdc')):
                    continue
                # Apply normal filename filters even inside the two allowlisted folders.
                if (not re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9_.-]{0,63}', name)
                        or not wanted(name)
                        or re.search(r'secret|token|key|passw|credential|private|cookie|auth|session|bearer|[a-z0-9]{24}', name, re.I)):
                    report['truncated'] = True
                    continue
                candidates.append(folder+'/'+name)
        except FileNotFoundError:
            continue
        except (OSError, ValueError):
            report['truncated'] = True

    paths = {}
    for name in candidates:
        try:
            path = safe(root, name)
            if not stat.S_ISREG(path.lstat().st_mode):
                raise ValueError
            paths[name] = path
        except FileNotFoundError:
            continue
        except (OSError, ValueError):
            report['truncated'] = True

    # Validate the only possible ignore ancestors before passing paths to Git.
    ancestors = {p.as_posix() for name in paths for p in Path(name).parents}
    filters = ['--exclude-standard']
    for name in (*FILTERS, '.git/info/exclude', *(d+'/.gitignore' for d in sorted(ancestors))):
        path = safe(root, name)
        try:
            text_file(path)
        except FileNotFoundError:
            continue
        if name in FILTERS:
            filters.append('--exclude-from='+name)
    if not paths:
        return
    blocked = set()
    for option in filters:
        # A negative pattern in another file cannot undo an exclusion.
        raw = git(root, 'ls-files', '-z', '--cached', '--others', '--ignored', option, '--', *paths)
        blocked.update(raw.decode('utf8').split('\0'))
    for name, path in paths.items():
        if name not in blocked:
            yield name, path


def prose(text):
    fence = None
    frontmatter = False
    for line, raw in enumerate(text.splitlines(), 1):
        s = raw.strip()
        if line == 1 and s == '---':
            frontmatter = True
            continue
        if frontmatter:
            frontmatter = s != '---'
            continue
        if fence:
            if s.startswith(fence) and not s.strip(fence[0]):
                fence = None
            continue
        marker = re.match(r'`{3,}|~{3,}', s)
        if marker:
            fence = marker[0]
            continue
        if (not s or raw.startswith(('    ', '\t')) or
                s.startswith(('#', '<', '>', '@', '`', '|', '---'))):
            continue
        s = re.sub(r'^(?:[-*+]|\d+[.)])\s+', '', s)
        yield line, ' '.join(s.casefold().split()).rstrip('.!')


REPEAT = re.compile(r'^(?:always |must |you must |before (?:answering|finishing),? )?'
                    r'(?:run|repeat|review|test|check|verify|perform)\b.{0,100}'
                    r'\b(?:twice|thrice|(?:two|three|[2-9]) (?:times|passes|reviews|rounds))\b')
EAGER = re.compile(r'\b(?:always (?:read|load|consult)|for (?:all|every|nontrivial) tasks? '
                   r'(?:read|load)|for other tasks read)\b.{0,100}\.scopekit/')


def scan(root):
    if (root == Path.home().resolve() or not safe(root, '.git').is_dir() or
            any(k in os.environ for k in ('GIT_DIR','GIT_WORK_TREE','GIT_INDEX_FILE','GIT_COMMON_DIR')) or
            Path(os.fsdecode(git(root, 'rev-parse', '--show-toplevel').rstrip(b'\n'))).resolve() != root):
        raise ValueError
    report = dict(schema=1, findings=[], files_checked=0, truncated=False)
    seen = {}
    # Suppress only the current, exact adapter blocks. Keep stale rules and line numbers.
    blocks = [managed_block(body).decode() for body in (POINTER, guide([], ".scopekit"))]

    def flag(code, line, **extra):
        if len(report['findings']) >= MAX_FINDINGS:
            report['truncated'] = True
            return
        report['findings'].append(dict(code=code, path=name, line=line, check=ADVICE[code], **extra))

    for i, (name, path) in enumerate(eligible(root, report)):
        if i >= MAX_FILES:
            report['truncated'] = True
            break
        try:
            text = text_file(path)
        except (ValueError, OSError):
            report['truncated'] = True
            continue
        report['files_checked'] += 1
        if name == 'AGENTS.override.md' and text.strip():
            flag('override', next(i for i, s in enumerate(text.splitlines(),1) if s.strip()))
        for block in blocks:
            text = text.replace(block, '\n' * block.count('\n'))
        for line, rule in prose(text):
            if REPEAT.search(rule) and not re.search(r'\b(if|unless|when|until|only|whenever|never|not|no)\b',rule):
                flag('fixed-repetition', line)
            if EAGER.search(rule):
                flag('eager-load', line)
            if len(rule) >= 24 and len(rule.split()) >= 5:
                other, number = seen.setdefault(rule, (name, line))
                if other != name:
                    flag('duplicate', line, other_path=other, other_line=number)
    return report


def linked(path):
    # Windows junctions are not reported by is_symlink().
    info = path.lstat()
    return stat.S_ISLNK(info.st_mode) or getattr(info, 'st_reparse_tag', 0) in (0xA0000003, 0xA000000C)


def direct_root(target):
    path = target.absolute()
    root = path.resolve(strict=True)
    # Windows short names such as RUNNER~1 resolve to another spelling without being links.
    if root != path and ('..' in path.parts or any(linked(p) for p in (path, *path.parents))):
        raise ValueError
    return root


def audit(target):
    try:
        return scan(direct_root(target))
    except (ValueError, OSError, RuntimeError, subprocess.SubprocessError):
        raise ValueError('Instruction audit requires a direct project Git root, working Git and safe ignore files.') from None
