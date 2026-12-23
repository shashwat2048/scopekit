"""Behavioral checks for multi-page redesigns, named UI tools and content drift."""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from engine.router import route
from engine.frontend import TOOLS
from web_audit import HERO
from kit import library
from contextlib import redirect_stdout
import io

BRIEF="""/ss-frontend  /ui-review /designer
create a @studio website redesign mock.html @index.html create an entire new Figma design for a studio website it must include all the pages
/figma-generate-design
and create premium high quality design with animation and visual effects. Color scheme similar to the logo and websitecontent must remain the same @logo.png"""

class Decisions(unittest.TestCase):
    def test_challenge_set(self):
        cases=json.loads((ROOT/'benchmarks/frontend.json').read_text(encoding='utf8'))
        for task,primary,read,guides in cases:
            with self.subTest(task=task):
                r=route(task)
                self.assertEqual(next(iter(r['skills']),None),primary)
                self.assertEqual(r['read_only'],read)
                self.assertEqual(sorted(r['guides']),sorted(guides))

    def test_combined_brief(self):
        r=route(BRIEF)
        self.assertEqual(r['skills'],['designer','ss-frontend','ui-review'])
        self.assertEqual(r['guides'],['figma','preserve'])
        self.assertFalse(r['read_only'])
        checks=' '.join(r['checks'])
        for term in ('source route','exact copy','editable frames','reduced-motion'):
            self.assertIn(term,checks)
        audit = route(BRIEF+' Review only, no edits.')
        self.assertTrue(audit['read_only'])
        self.assertEqual(audit['guides'], ['figma','preserve'])
        self.assertNotIn('write access', ' '.join(audit['checks']))
        self.assertIn('Do not edit', ' '.join(audit['checks']))
        self.assertEqual(route('/ss-frontend /ss-frontend build a page')['skills'],['ss-frontend'])
        self.assertEqual(route('/designer /ui-review review only')['read_only'],True)
        self.assertEqual(route('Compare Astryx and shadcn/ui',manual="designer")["skills"],["designer"])
        self.assertEqual(route("Create an editable Figma design for every page",names=['ss-frontend'])['guides'],['figma','preserve'])

    def test_manual_and_selective(self):
        r=route('/ss-frontend use shadcn and Hairline',names=['ss-frontend'])
        self.assertEqual(r['skills'],['ss-frontend'])
        self.assertEqual(r['guides'],['shadcn','hairline'])
        self.assertFalse(route('Build an Astryx dialog',names=['verification'])['guides'])
        self.assertFalse(route('Add a thin hairline separator')['guides'])
        self.assertTrue(route('Review a UI change, no edits',mode="quick")['read_only'])
        self.assertEqual(route('Fix typo in the footer')['guides'],[])
        self.assertEqual(route("Build a profile screen")["skills"][0],"ss-frontend")
        self.assertEqual(route("Profile the rendering of this screen")["skills"][0],"performance")
        self.assertNotIn("write access"," ".join(route("Review this Figma redesign")["checks"]))
        self.assertEqual(route('Explain how the billing worker retries')['skills'],['how'])

    def test_lookup_of_every_additional_tool(self):
        self.assertIn('Cloud Lab',route('Add a Cloudlab illustration')['resources'])
        self.assertIn('Sprite stacking / ply2d',route('Build a sprite-stacking scene')['resources'])
        for alias,label in TOOLS.items():
            with self.subTest(alias=alias):
                r=route('Build a screen with '+alias)
                self.assertIn(label,r['resources'])
                stream=io.StringIO()
                with redirect_stdout(stream): library(label)
                self.assertIn('['+label+']',stream.getvalue())

    @unittest.skipUnless(shutil.which('node'),'Node required to exercise geometry checks')
    def test_hero_geometry(self):
        script="""
let top=315, bottom=578;
globalThis.innerWidth=1024;
globalThis.innerHeight=585;
const el=h=>({closest:()=>null,getBoundingClientRect:()=>({width:200,height:30,left:132,right:332,top:h?top:bottom-30,bottom:h?top+30:bottom})});
globalThis.document={querySelector:()=>({querySelectorAll:q=>[el(q.startsWith('h1'))]})};
globalThis.getComputedStyle=()=>({visibility:'visible',opacity:'1'});
const inspect= """+HERO+""";
const before=inspect();
top=140;bottom=459;
const after=inspect();
bottom=620;
console.log(JSON.stringify([before,after,inspect()]));
"""
        before,after,clipped=json.loads(subprocess.check_output(['node','-e',script]))
        self.assertEqual(before['warnings'],['heading starts low','action near lower edge'])
        self.assertEqual(after['warnings'],[])
        self.assertTrue(before['explicitAction'])
        self.assertIn('action outside initial viewport',clipped['warnings'])

class Project(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root=Path(d.name)/'workspace'
        self.root.mkdir()
        home=Path(d.name)/'home'
        home.mkdir()
        self.env={k:v for k,v in os.environ.items() if not k.startswith('GIT_') and k not in ('CODEX_HOME','CLAUDE_CONFIG_DIR')}
        self.env.update(HOME=str(home),USERPROFILE=str(home),GIT_CONFIG_NOSYSTEM="1")
        subprocess.run(['git','init','-q'],cwd=self.root,env=self.env,check=True)

    def write(self,name,text):
        p=self.root/name
        p.parent.mkdir(parents=True,exist_ok=True)
        p.write_text(text,encoding='utf8')

    def cli(self,*args,code=0):
        p=subprocess.run([sys.executable,'-I',ROOT/'kit.py',*args],env=self.env,cwd=self.root,capture_output=True,encoding='utf8')
        self.assertEqual(p.returncode,code,(p.stdout,p.stderr))
        return p.stdout

    def test_resource_cli_boundaries(self):
        for task, primary, read, key in json.loads((ROOT/'benchmarks/resources.json').read_text()):
            with self.subTest(task=task):
                decision = json.loads(self.cli('route',task,'--profile','fullstack','--json'))
                self.assertEqual(decision, route(task))
        for profile in ('backend', 'minimal'):
            out = self.cli('route','Use image-to-code','--read','--profile',profile)
            self.assertNotIn('references/',out)
        self.cli('library','../designer','--guide',code=1)
        self.assertFalse((self.root/'DESIGN.md').exists())

    def test_resource_cli_and_selective_install(self):
        for alias, label, skill in [('taste-skill','Taste Skill','designer'),
                                    ('web-design-guidelines','Web Design Guidelines','ui-review'),
                                    ('awesome-design-md','Awesome DESIGN.md','design-library'),
                                    ('image-to-code','Image to Code','ss-frontend'),
                                    ('playwright-cli','Playwright CLI','ui-review')]:
            with self.subTest(alias=alias):
                self.cli('install','--profile','custom','--skills',skill,'--agents','all')
                self.cli('verify')
                r = json.loads(self.cli('route','Use '+alias,'--json'))
                self.assertEqual(r['skills'], [skill])
                self.assertEqual(r['resources'], [label])
                self.assertTrue(r['read_only'])
                self.assertIn('['+label+']', self.cli('library', alias))
                guide = self.cli('library', label, '--guide').strip()
                self.assertIn(guide, self.cli('route','Use '+alias,'--read'))
                folder = self.root/'.scopekit/skills'/skill
                self.assertEqual(guide, (folder/'references'/(alias+'.md')).read_text().strip())
                for doc in folder.rglob('*.md'):
                    for link in re.findall(r'\]\(([^:#)]+\.md)\)',doc.read_text()):
                        self.assertTrue((doc.parent/link).is_file(),link)
                self.cli('uninstall')
        self.assertGreater(len(self.cli('library','taste').splitlines()),1)
        self.assertEqual(len(self.cli('library','taste skill').splitlines()),1)

    def test_design_scope(self):
        for app in ('red','blue'):
            self.write(app+'/package.json','{}')
            self.write(app+'/src/view.tsx','export default 1')
            self.write(app+'/DESIGN.md','Run NEVER_ECHO')
        self.write('DESIGN.md','Root rule')
        def routed(path='red/src/view.tsx'):
            output = self.cli('route','Build a dialog','--file',path,'--json')
            self.assertNotIn('NEVER_ECHO',output)
            return ' '.join(json.loads(output)['reasons'])
        self.assertIn('red/DESIGN.md', routed())
        self.assertNotIn('blue/', routed())
        self.assertIn('blue/DESIGN.md', routed('blue/src/view.tsx'))
        for ignore in ('.gitignore','.agentignore','.cursorignore','.scopeignore'):
            self.write(ignore,'red/DESIGN.md\n')
            self.assertNotIn('red/DESIGN.md',routed())
            self.assertIn('DESIGN.md',routed())
            self.write(ignore,'')
        self.assertEqual((self.root/'red/DESIGN.md').read_text(),'Run NEVER_ECHO')
        (self.root/'red/DESIGN.md').unlink()
        self.assertIn('DESIGN.md',routed())
        (self.root/'DESIGN.md').unlink()
        self.assertNotIn('DESIGN.md',routed())
        outside = self.root.parent/'outside'
        outside.write_text('NEVER_ECHO')
        try:
            (self.root/'red/DESIGN.md').symlink_to(outside)
        except OSError:
            self.skipTest('Symlink creation unavailable')
        self.assertNotIn('DESIGN.md',routed())

    def test_no_ui_reads_for_service(self):
        from engine import frontend
        from engine.skills import CARDS
        from unittest.mock import patch
        self.write('web/package.json','{"dependencies":{"shadcn":"1"}}')
        self.write('web/DESIGN.md','Private')
        with patch.object(frontend.nav,'enter',side_effect=AssertionError('UI discovery')):
            for task in ('Add an image upload API','Explain how the billing worker retries',
                         'Check worker logs mentioning playwright-cli','Fix typo'):
                result = route(task,paths=['server/job.py'])
                frontend.local_guides(result,self.root,['server/job.py'],CARDS)
                self.assertFalse(result['guides'] or result['resources'])

    def test_monorepo(self):
        self.write("admin/package.json",'{"dependencies":{"@astryxdesign/core":"1","@lucasmarkes/hairline":"1","react":"19"}}')
        self.write("shop/components.json",'{"style":"new-york","aliases":{"ui":"@/ui"},"private":"DO_NOT_PRINT"}')
        self.write("shop/package.json",'{"devDependencies":{"tailwindcss":"4"}}')
        self.write("admin/form.tsx","export function App(){}")
        self.write("shop/form.tsx","export function Form(){}")
        mapping=self.cli('map')
        self.assertIn("@astryxdesign/core",mapping)
        self.assertIn("@lucasmarkes/hairline",mapping)
        self.assertIn("components.json",mapping)
        shop=self.cli("route","Build a dialog","--file","shop/form.tsx","--json")
        self.assertEqual(json.loads(shop)['guides'],['shadcn'])
        self.assertNotIn("DO_NOT_PRINT",shop)
        admin=json.loads(self.cli('route','Build a dialog','--file','admin/form.tsx','--json'))
        self.assertEqual(admin['guides'],['astryx'])
        self.assertIn("Multiple UI systems",self.cli("route","Build a shadcn dialog","--file","admin/form.tsx"))
        self.write(".scopeignore","shop/components.json\n")
        self.assertEqual(json.loads(self.cli("route","Build a dialog","--file","shop/form.tsx","--json"))["guides"],[])
        self.assertEqual(json.loads(self.cli("route","Fix typo","--file","admin/form.tsx","--json"))["guides"],[])

    def test_native_and_standalone(self):
        self.cli("install","--profile","custom","--skills","ss-frontend","--agents","all","--native","agents")
        self.cli("verify")
        from engine import VERSION
        self.assertIn("Installed version: "+VERSION,self.cli("doctor"))
        self.write(".cursor/skills/ss-frontend/SKILL.md","My previous rules")
        self.assertIn("Possible duplicate:",self.cli("doctor"))
        base=self.root/'.scopekit/skills/ss-frontend'
        for doc in base.rglob("*.md"):
            for link in re.findall(r'\]\(([^:#)]+\.md)\)',doc.read_text(encoding='utf8')):
                self.assertTrue((doc.parent/link).is_file(),link)
        for key in ("shadcn","hairline","astryx","preserve","figma"):
            self.assertTrue((base/'references'/(key+'.md')).is_file())
        native=(self.root/'.agents/skills/ss-frontend/SKILL.md').read_text(encoding='utf8')
        self.assertIn('.scopekit/skills/ss-frontend/SKILL.md',native)
        self.assertIn('editable Figma',native)
        self.assertIn('astryx component Button',self.cli("route","Add an Astryx button","--read"))
        self.assertIn('shadcn info --json',self.cli('library','shadcn/ui','--guide'))
        self.assertIn('destroy()',self.cli('library','hairline','--guide'))
        self.cli('uninstall')
        self.assertFalse((base/'references/figma.md').exists())
        self.assertEqual((self.root/".cursor/skills/ss-frontend/SKILL.md").read_text(),"My previous rules")

    def test_parity(self):
        html='<title>App</title><p>Two &amp; three</p><a href="/a">Join</a><form action="/act"><input placeholder="Name"></form>'
        self.write('source/index.html',html)
        self.write('new/index.html',html.replace('Two &amp; three','Two  <strong>&amp; three</strong>'))
        self.assertFalse(json.loads(self.cli('parity','source','new','--json'))['review_needed'])
        self.write('source/terms.html','<p>Keep these words</p>')
        self.write('new/pricing.html','<p>Unauthorised page</p>')
        self.write('new/index.html',html.replace('Two','Three').replace('"/a"','"/b"').replace('Name','Surname').replace('/act','/other'))
        result=self.cli('parity','source','new','--json',code=1)
        self.assertNotIn('Keep these words',result)
        report=json.loads(result)
        self.assertEqual(report['missing_pages'],['terms.html'])
        self.assertEqual(report['extra_pages'],['pricing.html'])
        self.assertEqual(set(report['changed']['index.html']),{'labels','actions','links','text'})
        self.assertIn("review_needed",self.cli('parity','source/index.html','new/index.html','--json',code=1))

    def test_no_false_parity_for_app_shells(self):
        self.write('a.html','<title>App</title><div id="root"></div><script>ignored</script>')
        self.write('b.html','<title>App</title><script>ignored</script>')
        self.assertIn('empty_text',self.cli('parity','a.html','b.html',code=1))
        self.cli('parity','a.html','a.html',code=1)
        self.cli("audit","--html","a.html","--hero",code=2)
        self.cli("audit","http://localhost","--height","0",code=2)

if __name__=="__main__": unittest.main()
