"""Integration tests. Everything runs under temporary Git repositories and homes."""
from pathlib import Path
import os
import subprocess
import sys
import tempfile
import unittest
import json
import shutil

KIT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(KIT))
from engine.skills import references

class KitTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name) / 'Home with spaces'
        self.repo = Path(tmp.name) / 'work tree'
        self.repo.mkdir()
        self.home.mkdir()
        self.env = {k:v for k,v in os.environ.items() if not k.startswith('GIT_') and k not in ('CODEX_HOME','CLAUDE_CONFIG_DIR')}
        self.env.update(HOME=str(self.home), GIT_CONFIG_NOSYSTEM='1')
        self.env['USERPROFILE']=str(self.home)
        self.git('init','-q')
        self.git('config','user.email','local@example.invalid')
        self.git('config','user.name','Local test')

    def call(self,*args,expect=0,cwd=None):
        result = subprocess.run(args,cwd=cwd or self.repo,env=self.env,text=True,encoding="utf8",capture_output=True)
        self.assertEqual(result.returncode,expect,(args,result.stdout,result.stderr))
        return result.stdout

    def git(self,*args):
        return self.call('git',*args)

    def cli(self,*args,**kwargs):
        return self.call(sys.executable,'-I',KIT/'kit.py',*args,**kwargs)

    def put(self,name,body):
        p=self.repo/name
        p.parent.mkdir(parents=True,exist_ok=True)
        p.write_text(body)
        return p

    def commit(self):
        self.git('add','.')
        self.git('commit','-qm','test fixture')

    def backend(self):
        self.put('api/manage.py','import django\n')
        self.put('api/requirements.txt','Django\ncelery\n')
        self.put('api/Makefile','lint:\n\t@echo do-not-run\ntest:\n\texit 1\n')
        self.put('api/billing/models.py','class Ledger:\n    def debit(self):\n        return 1\n')
        self.put('api/billing/tasks.py','from .models import Ledger\nLedger().debit()\n')
        self.put('api/billing/urls.py','urlpatterns=[]\n')

    def frontend(self):
        self.put('web/package.json','{"dependencies":{"next":"1","react":"1"},"scripts":{"lint":"do-not-run","test":"do-not-run"}}')
        self.put('web/app/page.tsx','export default function Page() { return <Cart /> }\n')
        self.put('web/components/Cart.tsx','// export const Bogus = 0\nexport interface Props {}\nexport const Cart = () => <div />\n')
        self.put('web/pnpm-lock.yaml','')

    def test_backend(self):
        self.backend()
        report=self.cli('map')
        self.assertIn('Backend hints',report)
        self.assertIn('api/billing',report)
        self.assertIn('lint',report)
        routes=next(line for line in report.splitlines() if line.startswith('- Routes and HTTP'))
        self.assertIn('urls.py',routes)
        self.assertNotIn('models.py',routes)
        self.assertNotIn('do-not-run',report)
        self.assertIn('Ledger.debit',self.cli('outline','api/billing/models.py'))
        self.assertIn('uses/imports 2',self.cli('find','debit'))
        self.assertIn('Ledger.debit',self.cli('find','debit',cwd=self.repo/'api'))
        self.assertIn('0 rows',self.cli('find','debit','--in-dir','other'))

    def test_frontend(self):
        self.frontend()
        report=self.cli('map')
        self.assertIn('Frontend hints',report)
        self.assertIn('pnpm-lock',report)
        self.assertNotIn('do-not-run',report)
        self.assertIn('~decl Cart',self.cli('find','Cart'))
        self.assertIn('~decl Props',self.cli('outline','web/components/Cart.tsx'))
        self.assertIn('0 rows',self.cli('find','Bogus'))

    def test_personal_awareness(self):
        self.put('src/module.py','def resolve(): pass')
        self.commit()
        path=self.home/'.codex/AGENTS.md'
        path.parent.mkdir()
        original=b'# Personal\r\nKeep this.'
        path.write_bytes(original)
        args=['--global','--profile','aware','--agents','codex,cursor,claude']
        self.cli('install',*args,'--dry-run')
        self.assertEqual(path.read_bytes(),original)
        self.cli('install',*args)
        rule=(self.home/'.scopekit/CURSOR.md').read_text()
        self.assertIn(str(KIT/'kit.py'),rule)
        self.assertNotIn('$HOME',rule)
        self.assertLessEqual(len((KIT/'core/awareness.md').read_text().split()),180)
        for file in (path,self.home/'.claude/rules/scopekit.md'):
            body=file.read_text()
            self.assertEqual(body.count(rule),1)
            self.assertIn('tests FILE',body)
        self.assertIn('Already current',self.cli('update','--global'))
        self.cli('verify','--global')
        self.assertFalse((self.home/'.scopekit/skills').exists())
        self.assertFalse((self.home/'.scopekit/bundle.json').exists())
        self.assertFalse(list((self.home/'.scopekit-state').rglob('map.md')))
        self.assertEqual(self.git('status','--porcelain'),'')
        self.assertIn('src/module.py',self.cli('find','resolve'))
        self.assertIn('designer',self.cli('skills'))
        self.cli('uninstall','--global')
        self.assertEqual(path.read_bytes(),original)

    def test_awareness_leads_with_failure_checks(self):
        rule=(KIT/'core/awareness.md').read_text(encoding='utf8')
        # The checks stand on their own. In the 2.1.1 sessions no agent ran a command to fetch them.
        checks,commands=rule.split('For more, run',1)
        for text in ('writes the same data','two processes','under a new ID','fail halfway','Skip them for other changes'):
            self.assertIn(text,checks)
        self.assertNotIn('kit.py',checks)
        self.assertIn('--ref risk',commands)
        self.assertIn("Prefer the project's own tools",commands)
        self.assertIn('without editing',commands)
        # The rule must name a note that this release can print from another project.
        note=self.cli('skills','backend-systems','--ref','risk')
        self.assertIn('Race two cancellations',note)

    def test_skill_references(self):
        body=self.cli('skills','backend-systems')
        self.assertIn('--ref NOTE',body)
        self.assertIn('Folder: '+str(KIT/'skills'/'backend-systems'),body)
        self.assertNotIn('References:',self.cli('skills','verification'))
        for folder in (KIT/'skills').iterdir():
            if not (folder/'SKILL.md').is_file(): continue
            notes=[p for p in folder.rglob('*.md') if p.name!='SKILL.md']
            self.assertEqual(set(references(folder.name).values()),set(notes),folder.name)
        self.cli('skills','backend-systems','--ref','../../../README',expect=1)
        self.cli('skills','verification','--ref','risk',expect=1)
        self.cli('skills','--ref','risk',expect=1)

    def test_doctor_scope_overlap(self):
        both='Both scopes detected'
        self.cli('install','--global','--profile','aware','--agents','codex')
        self.assertNotIn(both,self.cli('doctor'))
        self.assertNotIn(both,self.cli('doctor','--global',cwd=self.home))
        self.cli('install','--agents','codex','--no-map')
        self.assertIn(both,self.cli('doctor'))
        self.assertIn(both,self.cli('doctor','--global'))
        self.cli('uninstall','--global')
        self.assertNotIn(both,self.cli('doctor'))

    def test_doctor_cursor_rules(self):
        folder=self.home/'.cursor/rules'
        folder.mkdir(parents=True)
        (folder/'style.mdc').write_text('Use tabs.')
        self.assertNotIn('Cursor rule',self.cli('doctor','--global'))
        rule=folder/'scopekit.mdc'
        rule.write_text('Read ~/.scopekit/skills/NAME/SKILL.md for ScopeKit.')
        before=rule.read_bytes()
        for args in ((),('--global',)):
            self.assertIn('Check Cursor rule: '+str(rule.resolve()),self.cli('doctor',*args))
        self.assertEqual(rule.read_bytes(),before)
        self.cli('install','--global','--profile','aware','--agents','cursor')
        body=(self.home/'.scopekit/CURSOR.md').read_bytes()
        rule.write_bytes(b'---\nalwaysApply: true\n---\n\n'+body+b'\nMy own line.\n')
        report=self.cli('doctor','--global')
        self.assertIn('Cursor rule current:',report)
        self.assertNotIn('Check Cursor rule',report)

    def test_aware_switch_and_undo(self):
        self.cli('install','--global','--agents','codex','--profile','focused','--native','agents','--no-map')
        native=self.home/'.agents/skills/repo-map/SKILL.md'
        bundle=self.home/'.scopekit/bundle.json'
        old=(native.read_bytes(),bundle.read_bytes())
        self.cli('update','--global','--profile','aware')
        self.assertFalse(native.exists() or bundle.exists())
        self.cli('verify','--global')
        self.cli('rollback','--global')
        self.assertEqual((native.read_bytes(),bundle.read_bytes()),old)
        self.cli('verify','--global')

    def test_aware_conflicts(self):
        self.cli('install','--profile','aware',expect=1)
        for opts in (['--native','agents'],['--skills','designer']):
            self.cli('install','--global','--profile','aware',*opts,expect=1)
        self.cli('install','--global','--profile','aware','--agents','codex')
        path=self.home/'.codex/AGENTS.md'
        body=path.read_bytes().replace(b'find SYMBOL',b'CUSTOM')
        path.write_bytes(body)
        self.cli('update','--global',expect=1)
        self.assertEqual(path.read_bytes(),body)

    def test_fullstack(self):
        self.backend()
        self.frontend()
        self.assertIn('Full-stack hints',self.cli('map'))
        self.assertIn('Frontend hints',self.cli('map','--in-dir','web'))
        self.assertIn('Backend hints',self.cli('map','--in-dir','api'))

    def test_git_changes(self):
        self.backend()
        self.frontend()
        self.commit()
        self.put('api/billing/models.py','class Ledger:\n    def debit(self):\n        return 3\n')
        self.git('add','api/billing/models.py')
        self.put('web/app/page.tsx','export default function Page() { return null }\n')
        self.put('new.py','def new_one(): pass\n')
        (self.repo/'api/billing/tasks.py').unlink()
        report=self.cli('changes','--base','HEAD')
        for label in ('Ledger.debit','Page','new_one','tasks.py'):
            self.assertIn(label,report)
        self.cli('changes','--base','missing-ref',expect=1)
        self.assertIn('hidden',self.cli('find','debit','--limit','1'))

    def test_ignore_and_symlinks(self):
        self.put('hidden.py','def privateMarker(): pass\n')
        self.put('skip.py','def privateMarker(): pass\n')
        self.commit()
        self.put('.gitignore','excluded.py\n')
        self.put('.cursorignore','hidden.py\n')
        self.put('.agentignore','skip.py\n')
        for f in ['secrets.py','.env.py','excluded.py','node_modules/a.js','credentials.py','generated/a.ts']:
            self.put(f,'def privateMarker(): pass\n')
        outside=self.home/'outside.py'
        outside.write_text('def privateMarker(): pass\n')
        if os.name!='nt': (self.repo/'link.py').symlink_to(outside)
        self.assertIn('0 rows',self.cli('find','privateMarker'))
        for f in ['link.py','../outside.py','hidden.py','excluded.py']:
            self.cli('outline',f,expect=1)

    def test_standalone_leaves_project_and_home_unchanged(self):
        self.backend()
        self.frontend()
        self.put('api/tests/test_billing.py','')
        self.put('api/ignored.py','def debit(): pass\n')
        self.commit()
        self.put('.gitignore','api/ignored.py\n')
        self.put('api/billing/new.py','def debit(): pass\n')
        self.put('web/new.py','def debit(): pass\n')

        def snapshot():
            return {(root,p.relative_to(root)): p.read_bytes() if p.is_file() else None
                    for root in (self.repo,self.home) for p in root.rglob('*')}

        before=snapshot()
        self.assertIn('Full-stack hints',self.cli('map'))
        self.assertIn('Backend hints',self.cli('map','--in-dir','api'))
        hits=self.cli('find','debit','--in-dir','api','--limit','1')
        self.assertIn('Ledger.debit',hits)
        self.assertIn('2 hidden',hits)
        self.assertIn('Ledger.debit',self.cli('outline','api/billing/models.py'))
        self.assertIn('models.py',self.cli('deps','api/billing/tasks.py'))
        self.assertIn('test_billing.py',self.cli('tests','api/billing/models.py'))
        changes=self.cli('changes','--in-dir','api')
        self.assertIn('api/billing/new.py',changes)
        self.assertNotIn('web/',changes)
        self.assertIn('Receipt: none',self.cli('doctor'))
        self.assertEqual(json.loads(self.cli('doctor','--instructions','--json'))['files_checked'],0)
        self.assertIn('backend-systems',self.cli('skills','backend-systems'))
        self.assertEqual(before,snapshot())

    def test_changes_keeps_index_with_stale_timestamps(self):
        self.put('same.py','def same(): pass\n')
        self.put('edited.py','def edited(): pass\n')
        self.commit()
        os.utime(self.repo/'same.py',(1_000_000_000,1_000_000_000))
        self.put('edited.py','def edited(): return 1\n')
        index=self.repo/'.git/index'
        before=index.read_bytes()
        result=self.cli('changes')
        self.assertIn('edited.py',result)
        self.assertNotIn('same.py',result)
        self.assertEqual(before,index.read_bytes())

    def test_scope_reports_new_deleted_and_missing_folders(self):
        self.put('app/a.py','def a(): pass\n')
        self.put('old/b.py','def b(): pass\n')
        self.assertIn('vs empty tree',self.cli('changes'))
        self.commit()
        self.put('new/c.py','def c(): pass\n')
        shutil.rmtree(self.repo/'old')
        (self.repo/'empty').mkdir()
        fresh=self.cli('changes','--in-dir','new')
        self.assertIn('vs HEAD',fresh)
        self.assertIn('new/c.py now c@1',fresh)
        self.assertIn('old/b.py base b@1',self.cli('changes','--in-dir','old'))
        for cmd in (('changes',),('find','absent')):
            for folder,warns in (('app',False),('empty',False),('typo',True)):
                result=subprocess.run([sys.executable,'-I',KIT/'kit.py',*cmd,'--in-dir',folder],
                                      cwd=self.repo,env=self.env,text=True,encoding='utf8',capture_output=True)
                self.assertEqual(result.returncode,0,result)
                self.assertIn('0 rows',result.stdout)
                self.assertEqual('No such folder: '+folder in result.stderr,warns,result)

    def test_literal_scope_and_ignored_paths(self):
        self.put('pkg[1]/a.py','def selected(): pass\n')
        self.put('pkg1/a.py','def selected(): pass\n')
        self.put('pkg[1]/blocked.py','def selected(): pass\n')
        self.commit()
        self.put('.scopeignore','**/blocked.py\n')
        self.put('pkg[1]/a.py','def selected(): return 1\n')
        self.put('pkg1/a.py','def selected(): return 2\n')
        for cmd in (('find','selected'),('changes',)):
            result=self.cli(*cmd,'--in-dir','pkg[1]')
            self.assertIn('pkg[1]/a.py',result)
            self.assertNotIn('pkg1/',result)
            self.assertNotIn('blocked.py',result)
        self.cli('outline','pkg[1]/blocked.py',expect=1)
        self.cli('map','--in-dir','../outside',expect=1)

    def test_focused_opt_in(self):
        names={'repo-map','backend-systems','ss-fullstack','ui-review'}
        listing=self.cli('skills','--profile','focused')
        self.assertEqual({line.split()[0] for line in listing.splitlines()},names)
        self.assertFalse((self.repo/'.scopekit').exists())
        self.cli('install','--agents','codex','--profile','focused','--no-map')
        self.cli('verify')
        root=self.repo/'.scopekit'
        self.assertEqual({p.parent.name for p in root.glob('skills/*/SKILL.md')},names)
        index=(root/'INDEX.md').read_text()
        for name in names:
            self.assertIn('- '+name+' ',index)
        self.assertFalse((self.repo/'.agents').exists())
        self.cli('update','--no-map')
        self.assertEqual(json.loads((root/'bundle.json').read_text())['profile'],'focused')
        self.cli('uninstall')
        self.assertFalse((self.repo/'AGENTS.md').exists())

    def test_default_install(self):
        self.backend()
        self.cli('install','--agents','all','--dry-run')
        self.assertFalse((self.repo/'.scopekit').exists())
        self.assertFalse((self.home/'.scopekit-state').exists())
        self.cli('install','--agents','all')
        self.cli('verify')
        self.assertIn('Already current',self.cli('install'))
        for p in ('AGENTS.md','.claude/rules/scopekit.md','.github/copilot-instructions.md','GEMINI.md'):
            self.assertEqual((self.repo/p).read_text().count('<!-- scopekit:start -->'),1)
        self.assertEqual(len(list((self.repo/'.scopekit/skills').glob('*/SKILL.md'))),27)
        self.assertIn('current', self.cli('doctor'))
        self.assertEqual(self.git('diff','--cached','--name-only'),'')
        self.cli('uninstall')
        self.assertFalse((self.repo/'AGENTS.md').exists())
        self.assertFalse((self.repo/'.scopekit/CORE.md').exists())
        self.assertIn('No locally owned',self.cli('uninstall'))

    def test_global(self):
        config=self.home/'.codex/AGENTS.md'
        config.parent.mkdir()
        config.write_bytes(b'Personal\r\n')
        self.cli('install','--global','--agents','all','--profile','backend')
        for name in ('.codex/AGENTS.md','.scopekit/CURSOR.md','.gemini/GEMINI.md',
                     '.devin/global_rules.md','.copilot/copilot-instructions.md','.claude/rules/scopekit.md'):
            self.assertIn('~/.scopekit', (self.home/name).read_text())
        self.assertFalse((self.repo/'AGENTS.md').exists())
        self.cli('verify','--global')
        self.cli('uninstall','--global')
        self.assertEqual(config.read_bytes(),b'Personal\r\n')

    def test_preserve_edits_around_section(self):
        guide=self.put('AGENTS.md','human rules')
        self.put('.cursor/rules/other.mdc','keep')
        self.cli('install','--profile','minimal','--agents','cursor')
        guide.write_bytes(guide.read_bytes()+b'\nnew line')
        self.cli('update','--profile','frontend')
        self.cli('uninstall')
        text=guide.read_text()
        self.assertIn('human rules',text)
        self.assertIn('new line',text)
        self.assertNotIn('ScopeKit',text)
        self.assertEqual((self.repo/'.cursor/rules/other.mdc').read_text(),'keep')

    def test_conflict_before_writes(self):
        item=self.put('.scopekit/skills/why/SKILL.md','unrelated')
        self.cli('install','--agents','all',expect=1)
        self.assertEqual(item.read_text(),'unrelated')
        self.assertFalse((self.repo/'AGENTS.md').exists())

    def test_corrupt_managed_content(self):
        self.cli('install','--agents','generic')
        guide=self.repo/'AGENTS.md'
        guide.write_text(guide.read_text().replace('<!-- scopekit:start -->', '<!-- scopekit:start -->Edited'))
        for cmd in ('update','uninstall','verify','rollback'):
            self.cli(cmd,expect=1)
        self.assertIn('Edited',guide.read_text())
        self.assertTrue((self.repo/'.scopekit/CORE.md').exists())

    def test_profile_changes_and_rollback(self):
        self.cli('install','--profile','minimal','--agents','claude','--native','claude')
        self.assertTrue((self.repo/'.claude/skills/diagnose/SKILL.md').exists())
        self.cli('update','--profile','custom','--skills','architect,designer','--native','agents')
        self.assertTrue((self.repo/'.agents/skills/designer/SKILL.md').exists())
        self.assertFalse((self.repo/'.claude/skills/diagnose/SKILL.md').exists())
        self.assertFalse((self.repo/'.scopekit/skills/why/SKILL.md').exists())
        self.assertEqual(json.loads(self.cli('route','design a homepage','--json'))['skills'],['designer'])
        self.cli('rollback','--dry-run')
        self.cli('rollback')
        self.cli('verify')
        self.assertTrue((self.repo/'.claude/skills/diagnose/SKILL.md').exists())
        self.cli('uninstall')
        self.cli('rollback')
        self.cli('verify')

    def test_invalid_profile_and_manifest(self):
        self.cli('install','--profile','custom','--skills','../private',expect=1)
        self.cli('install','--agents','unknown',expect=1)
        self.cli('install','--agents','codex')
        p=next(self.home.glob('.scopekit-state/*/owned.json'))
        p.write_text('{bad')
        self.cli('update',expect=1)
        self.assertTrue((self.repo/'AGENTS.md').is_file())

    def test_override(self):
        self.put('AGENTS.override.md','priority')
        self.cli('install','--agents','codex',expect=1)
        self.assertFalse((self.repo/'.scopekit').exists())

    @unittest.skipIf(os.name=='nt','Windows symlinks require specific privileges')
    def test_untrusted_links(self):
        (self.repo/'.scopekit').symlink_to(self.home)
        self.cli('install',expect=1)
        self.assertFalse((self.home/'CORE.md').exists())

    def test_map_freshness(self):
        self.frontend()
        self.assertIn('Refreshed',self.cli('map','--write'))
        self.assertIn('Reused',self.cli('map','--write'))
        self.put('api/requirements.txt','Django\n')
        self.assertIn('stale',self.cli('doctor'))
        self.assertIn('Full-stack',self.cli('map','--write'))
        self.put('web/package.json','bad json')
        self.assertIn('Unreadable manifests',self.cli('map','--write'))
        self.assertIn('current',self.cli('doctor'))
        self.put('AGENTS.md','[missing](no-such-guide.md)')
        self.assertIn('documentation links',self.cli('doctor'))

    def test_ignored_even_when_tracked(self):
        self.put('hidden.py','def HiddenMarker(): pass')
        self.commit()
        self.put('.gitignore','hidden.py\n')
        self.assertIn('0 rows',self.cli('find','HiddenMarker'))
        self.put('a.py','def a(): pass')
        self.put('.scopeignore','a.py')
        self.cli('outline','a.py',expect=1)

    def test_import_and_test_paths(self):
        self.backend()
        self.put('api/tests/test_billing.py','')
        self.assertIn('api/billing/models.py',self.cli('deps','api/billing/tasks.py'))
        self.assertIn('test_billing.py',self.cli('tests','api/billing/models.py'))
        self.put('web/app.ts',"import { x } from './client'")
        self.put('web/client.ts','export const x = 1')
        self.assertIn('web/client.ts',self.cli('deps','web/app.ts'))

    def test_install_without_git(self):
        dest=self.home/'new project'
        dest.mkdir()
        self.cli('install','--agents','generic','--target',dest)
        self.assertTrue((dest/'AGENTS.md').exists())
        self.cli('verify','--target',dest)
        self.cli('map','--target',dest,expect=1)

    def test_missing_git(self):
        self.env['PATH']=str(self.home)
        self.cli('map',expect=1)
        self.cli('install','--no-map','--agents','generic')

    def test_interactive(self):
        p=subprocess.run([sys.executable,KIT/'kit.py','install','--interactive'],env=self.env,cwd=self.repo,
                         input='minimal\ngeneric\ny\n',text=True,capture_output=True)
        self.assertEqual(p.returncode,0,p.stderr)
        self.assertIn('minimal',self.cli('verify'))


    def test_legacy_global_preserved(self):
        old=self.home/'.codex/AGENTS.md'
        old.parent.mkdir()
        content=b'<!-- ss-dev-guide:previous -->\noriginal'
        old.write_bytes(content)
        self.cli('install','--global','--agents','codex',expect=1)
        self.assertEqual(old.read_bytes(),content)
        self.assertFalse((self.home/'.scopekit').exists())

    def test_existing_rule_without_trailing_newline(self):
        rule=self.repo/'AGENTS.md'
        rule.write_bytes(b'original \r\nleave alone')
        self.cli('install','--agents','cursor')
        self.cli('update','--profile','minimal')
        self.cli('uninstall')
        self.assertEqual(rule.read_bytes(),b'original \r\nleave alone')

    def test_map_conflict_preflight(self):
        self.backend()
        self.cli('map','--write')
        cache=next(self.home.glob('.scopekit-state/*/map.md'))
        cache.write_text('User notes')
        self.cli('install','--agents','codex',expect=1)
        self.assertFalse((self.repo/'AGENTS.md').exists())
        self.assertEqual(cache.read_text(),'User notes')
        self.cli('map','--force','--write')
        self.cli('install','--agents','codex')
        self.cli('verify')

    def test_personal_vs_project(self):
        self.cli('install','--agents','codex','--global','--profile','minimal','--no-map')
        output=self.cli('install','--agents','cursor','--profile','frontend')
        self.assertIn('Personal ScopeKit',output)
        self.assertIn('Both scopes',self.cli('doctor'))
        self.assertIn('designer',json.loads(self.cli('route','design a portfolio','--json'))['skills'])
        self.assertNotIn('designer',json.loads(self.cli('route','design a portfolio','--global','--json'))['skills'])

if __name__=='__main__': unittest.main()
