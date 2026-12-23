"""Offline component tests. Set SCOPEKIT_BROWSER_TEST=1 for a real local Chromium fixture."""
import json
from pathlib import Path
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

KIT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(KIT))
from web_audit import INSPECT, SAMPLE

PAGE = """<!doctype html><html lang="en"><head>
<title>Ink studio</title><meta name="description" content="Browse works">
<link rel="canonical" href="https://example.org/">
<meta property="og:title" content="Ink studio"><meta property="og:type" content="website">
<meta property="og:description" content="Browse works"><meta property="og:url" content="https://example.org/">
<meta property="og:image" content="https://example.org/cover.png">
<meta property="og:image:alt" content="Studio etchings"><meta name="twitter:card" content="summary_large_image">
</head><body><main style="width:900px;height:2000px"><code>test</code></main></body></html>"""


class Frontend(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.tmp=Path(temp.name)
        self.env={k:v for k,v in os.environ.items() if k not in ('CLAUDE_CONFIG_DIR','CODEX_HOME')}
        self.env.update(HOME=str(self.tmp),USERPROFILE=str(self.tmp),PYTHONUTF8='1')

    def cli(self,*args,code=0):
        cmd=[sys.executable,KIT/'kit.py',*args]
        run=subprocess.run(cmd,env=self.env,capture_output=True,text=True,cwd=self.tmp)
        self.assertEqual(run.returncode,code,(run.stdout,run.stderr))
        return run.stdout

    def test_inventory(self):
        self.assertEqual(len(list((KIT/'skills').glob('*/SKILL.md'))),27)
        rules=(KIT/'skills/designer/craft.md').read_text()
        self.assertEqual([int(i) for i in re.findall(r'(?m)^(\d+)\.',rules)],list(range(1,18)))
        for p in (KIT/'skills').rglob('*.md'):
            for ref in re.findall(r'\]\(([^):]+\.md)\)',p.read_text()):
                self.assertTrue((p.parent/ref).is_file(),(p,ref))

    def test_catalog(self):
        catalog = self.cli('library').splitlines()
        self.assertEqual(len(catalog), 29)  # original 24 plus five focused references
        old = ['UI Unslop', 'Impeccable', 'Dimensional Drawing', 'Astryx', 'shadcn/ui', 'Canvas UI', 'Liquid Glass', 'Looseleaf', 'GSAP', 'Tegaki', 'Hairline', 'ascii.rest', 'css-doodle', 'Spectral.js', 'GLSL Studies', 'MapToPoster', 'Three.js', 'Pixelcore', 'Anatomy', 'Cloud Lab', 'Antialgorithm', 'Scrolltide AI Studio', 'Visualize', 'Sprite stacking / ply2d']
        self.assertLessEqual(set(old), {re.search(r'\[([^\]]+)\]', row)[1] for row in catalog})
        self.assertEqual(len(self.cli('library','motion').splitlines()),4)
        self.assertIn('greensock',self.cli('library','gsap'))
        self.assertIn('shadcn-ui',self.cli('library','shadcn/ui'))
        self.assertIn('ply2d',self.cli('library','sprite-stacking'))
        self.assertIn('cloud-lab',self.cli('library','cloudlab'))
        self.cli('library','impossible query',code=1)

    @unittest.skipUnless(shutil.which('node'),'Node required for motion tests')
    def test_motion_fallback(self):
        subprocess.run(['node', KIT/'tests/snippets.mjs','timing'],check=True)

    @unittest.skipUnless(shutil.which('node'),'Node required for motion tests')
    def test_motion_preference_and_cleanup(self):
        subprocess.run(['node', KIT/'tests/snippets.mjs','preferences'],check=True)

    @unittest.skipUnless(shutil.which('node'),'Node required for sprite tests')
    def test_sprite_projection(self):
        subprocess.run(['node', KIT/'tests/snippets.mjs','slices'],check=True)

    def test_metadata(self):
        html=self.tmp/'test.html'
        html.write_text(PAGE)
        ok=json.loads(self.cli('audit','--html',html,'--strict','--json'))
        self.assertFalse(ok['reviewNeeded'])
        html.write_text(PAGE.replace('https://example.org/cover.png','cover.png').replace('og:description','other'))
        fail=json.loads(self.cli('audit','--html',html,'--strict','--json',code=1))
        self.assertIn('og:description',fail['metadataIssues'])
        self.assertIn('og:image needs an absolute URL',fail['metadataIssues'])

    def test_restrict_urls(self):
        for url in ('https://example.org','http://localhost.example.org','file:///example.invalid/fixture','http://127.0.0.1.evil.invalid/'):
            self.cli('audit',url,code=2)
        self.cli('audit','http://localhost','--widths','32',code=2)

    @unittest.skipUnless(shutil.which('node'),'Node required for simulated timing tests')
    def test_timings(self):
        script="""
const stamps=[0,16,32,82,98];
for (let t=114;t<=1820;t+=16) stamps.push(t);
globalThis.document={documentElement:{scrollHeight:3000}};
globalThis.innerHeight=900;
globalThis.window={scrollTo:()=>{}};
globalThis.requestAnimationFrame=fn=>setImmediate(()=>fn(stamps.shift()));
""" + '(' + SAMPLE + ')("scroll").then(x=>console.log(JSON.stringify(x)))'
        data=json.loads(subprocess.check_output(['node','-e',script]))
        self.assertEqual(data['overBudget'],1)
        self.assertEqual(data['worstMs'],50)
        self.assertGreater(data['meanCallbackFPS'],50)

    @unittest.skipUnless(shutil.which('node'),'Node required for simulated DOM tests')
    def test_dom_probe(self):
        script="""
const el={localName:'code',matches:x=>x.includes('code'),childNodes:[{nodeType:3,textContent:'entry'}],
          getBoundingClientRect:()=>({left:0,right:370,width:370,height:18})};
globalThis.document={documentElement:{scrollWidth:370,clientWidth:320},
                     body:{querySelectorAll:()=>[el]},getAnimations:()=>[]};
globalThis.getComputedStyle=()=>({fontSize:'12px',fontWeight:'300',fontVariantNumeric:'normal',
                                  fontFeatureSettings:'normal',visibility:'visible'});
""" + 'console.log(JSON.stringify(('+INSPECT+')()))'
        data=json.loads(subprocess.check_output(['node','-e',script]))
        self.assertEqual(data['overflowPx'],50)
        self.assertEqual(data['smallThin'],1)
        self.assertEqual(data['codeWithoutSlashedZero'],1)

    @unittest.skipUnless(os.getenv('SCOPEKIT_BROWSER_TEST')=='1','Optional browser fixture')
    def test_browser(self):
        from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
        from threading import Thread
        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                self.send_response(200)
                self.send_header('Content-Type','text/html')
                self.end_headers()
                self.wfile.write(PAGE.encode())
        with ThreadingHTTPServer(('127.0.0.1',0),Handler) as server:
            Thread(target=server.serve_forever,daemon=True).start()
            try:
                cmd=[sys.executable,KIT/'kit.py','audit',f'http://127.0.0.1:{server.server_port}',
                     '--widths','320','--height','585','--hero','--json','--motion','scroll','--public','--shots',self.tmp/'shots']
                result=json.loads(subprocess.check_output(cmd))
                normal,reduced=result['observations']
                self.assertEqual(normal['metadataIssues'],[])
                self.assertEqual(normal['hero']['height'],585)
                self.assertIn('no visible main heading',normal['hero']['warnings'])
                self.assertGreater(normal['overflowPx'],0)
                self.assertTrue(reduced['reducedMotion'])
                self.assertGreater(normal['frames']['intervals'],0)
                self.assertTrue((self.tmp/'shots/320-reduced.png').is_file())
            finally:
                server.shutdown()

if __name__=='__main__':
    unittest.main()
