"""Exercise only disposable project rules, including paths Git already tracks."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

KIT = Path(__file__).resolve().parents[1] / "kit.py"
sys.path.insert(0, str(KIT.parent))
from engine import instructions
RULE = "Always run every test twice before answering.\n"


class Instructions(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve() / 'demo app'
        self.home = self.root.parent / 'home'
        self.home.mkdir()
        self.root.mkdir()
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.env.update(HOME=str(self.home), USERPROFILE=str(self.home), GIT_CONFIG_NOSYSTEM="1")
        self.git('init', '-q')
        (self.home/'AGENTS.md').write_text(RULE)
        (self.home/'.scopekit-state').write_text('not a directory')

    def git(self, *args):
        subprocess.run(['git', *args], cwd=self.root, env=self.env, check=True)

    def put(self, path, body=RULE):
        p = self.root/path
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(body if isinstance(body, bytes) else body.encode())
        return p

    def run_cli(self, *args, fail=False, **env):
        r = subprocess.run([sys.executable, '-I', str(KIT), 'doctor', *args], cwd=self.root,
                           env={**self.env, **env}, text=True, capture_output=True, timeout=15)
        self.assertEqual(bool(r.returncode), fail, r)
        for private in (str(self.home), str(self.root), 'CANARY', 'every test twice', 'Local preference'):
            self.assertNotIn(private, r.stdout+r.stderr)
        return r.stderr if fail else r.stdout

    def audit(self):
        return json.loads(self.run_cli('--instructions','--json'))

    def test_read_only_and_stable(self):
        self.put('AGENTS.md', '# Policy\n'+RULE+'CANARY\n')
        self.put('CLAUDE.md', '- ALWAYS run   every test twice before answering!\n')
        self.put('AGENTS.override.md', 'Local preference')
        self.put('.claude/rules/team.md', 'Always read .scopekit/CORE.md for every task.\n')
        def snapshot():
            return {p:p.read_bytes() for p in self.root.parent.rglob('*') if p.is_file()}
        before = snapshot()
        data = self.audit()
        self.assertEqual(data, self.audit())
        self.assertEqual(data['schema'],1)
        self.assertEqual(data['files_checked'],4)
        self.assertFalse(data['truncated'])
        self.assertEqual({f['code'] for f in data['findings']},
                         {'override','duplicate','fixed-repetition','eager-load'})
        self.assertTrue(any(f['path']=='AGENTS.md' and f['line']==2 for f in data['findings']))
        self.assertIn('duplicate', self.run_cli('--instructions'))
        self.assertEqual(before, snapshot())

    def test_ignore_sources(self):
        for i, ignore in enumerate(('.gitignore','.cursorignore','.scopeignore','.agentignore','.git/info/exclude')):
            tracked = f'.claude/rules/tracked{i}.md'
            new = f'.cursor/rules/new{i}.mdc'
            self.put(tracked)
            self.put(new)
            self.git('add','-f',tracked)
            self.put(ignore,tracked+'\n'+new+'\n')
        self.put('.cursor/rules/ordinary.mdc')
        self.put('.claude/rules/deeper/other.md')
        self.put('.claude/skills/name/SKILL.md')
        data = self.audit()
        self.assertEqual(data['files_checked'],1)
        self.assertEqual([f['path'] for f in data['findings']],['.cursor/rules/ordinary.mdc'])

    def test_invariants_examples_and_clean_install(self):
        sample = ('# Always run every test twice before answering\n'
                  'MUST ALWAYS NEVER\n<!-- scopekit:start -->\n<!-- scopekit:end -->\n'
                  '~~~sh\n'+RULE+'~~~\n    '+RULE+'@other.md\n')
        self.put('AGENTS.md', sample+'Never debit the same operation twice.\nVerify no operation commits twice.\n')
        self.put('CLAUDE.md', sample+'Always enforce tenant access checks.\n')
        self.put('other.md')
        self.put('AGENTS.override.md',' \n')
        self.assertEqual(self.audit()['findings'],[])
        # Existing unowned markers are intentionally an installation conflict.
        self.put('AGENTS.md', '# Team rules\n')
        self.put('CLAUDE.md', 'Team settings\n')
        (self.home/'.scopekit-state').unlink()
        subprocess.run([sys.executable,'-I',str(KIT),'install','--agents','all',
                        '--no-map'],cwd=self.root,env=self.env,check=True,capture_output=True)
        self.assertEqual(self.audit()['findings'],[])

        # Preserve line numbers and checks outside the generated regions.
        for file in ('AGENTS.md','GEMINI.md'):
            with (self.root/file).open('ab') as stream:
                stream.write(RULE.encode())
        data = self.audit()
        self.assertEqual([f['code'] for f in data['findings']].count('duplicate'),1)
        self.assertEqual(data['findings'][-1]['line'], (self.root/'GEMINI.md').read_text().count('\n'))

    def test_old_pointer_and_conditional_checks(self):
        self.put('.claude/rules/scopekit.md',
                 '<!-- scopekit:start -->\nOtherwise for nontrivial tasks read .scopekit/CORE.md once.\n'
                 '<!-- scopekit:end -->\nRun all tests twice if a flaky failure occurs.\n')
        data = self.audit()
        self.assertEqual([f['code'] for f in data['findings']], ['eager-load'])

    def test_nontext_oversized_and_private(self):
        for i, suffix in enumerate((b'\xff', b'\0', b'\x03', b'x'*65536)):
            self.put(f'.cursor/rules/test{i}.md', RULE.encode()+suffix)
        for name in ('CANARY-secret.md','private-key.md','passwords.mdc','.env.md','api_key.md'):
            self.put('.claude/rules/'+name)
        data = self.audit()
        self.assertEqual(data['files_checked'],0)
        self.assertTrue(data['truncated'])
        self.assertFalse(data['findings'])

    def test_links_and_parents(self):
        source = self.home/'AGENTS.md'
        os.link(source, self.root/'CLAUDE.md')
        self.assertEqual(self.audit()['files_checked'],0)
        try:
            (self.root/'AGENTS.md').symlink_to(source)
            (self.root/'.claude').symlink_to(self.home, target_is_directory=True)
        except OSError:
            self.skipTest('symlinks unavailable')
        self.put('.claude/rules/linked.md')
        data = self.audit()
        self.assertEqual(data['files_checked'],0)
        self.assertTrue(data['truncated'])
        (self.root/'.scopeignore').symlink_to(source)
        self.run_cli('--instructions',fail=True)

    def test_path_alias_is_not_a_link(self):
        # Windows can spell one folder two ways, for example RUNNER~1 and runneradmin.
        # Use a neutral name because Windows may already have made DEMOAP~1 for 'demo app'.
        alias = self.root.parent/'alias'
        alias.mkdir()
        with mock.patch.object(Path, 'resolve', return_value=self.root):
            self.assertEqual(instructions.direct_root(alias), self.root)

    def test_linked_target_refused(self):
        self.run_cli('--instructions','--target',str(self.home/'..'/self.root.name),fail=True)
        link = self.root.parent/'link'
        try:
            link.symlink_to(self.root.parent, target_is_directory=True)
        except OSError:
            self.skipTest('symlinks unavailable')
        self.run_cli('--instructions','--target',str(link/self.root.name),fail=True)

    def test_ignored_parent_and_malformed_filters(self):
        self.put('.cursor/rules/test.md')
        self.put('.claude/rules/test.md')
        self.put('.cursorignore','.cursor/\n')
        self.put('.agentignore','!.cursor/rules/test.md\n')
        self.put('.gitignore','.claude/\n')
        self.assertEqual(self.audit()['files_checked'],0)
        self.put('.scopeignore', b'\xff')
        self.run_cli('--instructions',fail=True)

    def test_bounded(self):
        self.put('AGENTS.md',RULE*500)
        for i in range(180):
            self.put(f'.cursor/rules/file{i}.md')
        data = self.audit()
        self.assertTrue(data['truncated'])
        self.assertLessEqual(len(data['findings']),64)
        self.assertEqual(data,self.audit())

    def test_file_limit(self):
        for i in range(40):
            self.put(f'.claude/rules/test{i}.md','Short text')
        data = self.audit()
        self.assertEqual(data['files_checked'],32)
        self.assertTrue(data['truncated'])

    def test_rejections(self):
        for flags in (('--instructions','--global'),('--json',),('--instructions','--target',str(self.home))):
            self.run_cli(*flags,fail=True)
        self.run_cli('--instructions',fail=True,PATH='')
        self.run_cli('--instructions',fail=True,GIT_DIR=str(self.root/'.git'))
        (self.root/'nested').mkdir()
        self.run_cli('--instructions','--target','nested',fail=True)
