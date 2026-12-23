"""Synthetic print fair. Keep independent source, rejected mock and delivery trees."""
import json
import os
from pathlib import Path
import platform
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from engine.parity import compare
from engine.router import route
from web_audit import INSPECT, SAMPLE

PAGES = {
    "index": ("Home", "Small press, big ideas.", "A weekend of print, paper and independent publishing."),
    "creators": ("Creators", "Meet the makers.", "Find the risograph table in the east hall and bookbinders by the windows."),
    "safety": ("Safety", "Visit with care.", "Keep the aisles clear. Find first aid at the entrance."),
    "support": ("Support", "Ask the desk.", "Send a question to the fair team."),
}
VIEWS = [(320, 700), (390, 844), (768, 1024), (1024, 585), (1440, 900)]
LOGO = """<svg viewBox="0 0 48 48" width="38" aria-hidden="true">
<path fill="#5537bc" d="M2 3h44L2 46z"/><path fill="#ec582c" d="M46 3v43H2z"/></svg>"""
STYLE = """
*{box-sizing:border-box}
body{margin:auto;max-width:1500px;padding:0 6vw;color:#241e33;background:#faf6ed;font:1rem/1.45 system-ui}
header,nav,strong{display:flex;align-items:center;gap:1rem;flex-wrap:wrap}
header{justify-content:space-between;border-bottom:2px solid;padding:1.25rem 0}
strong{font:bold 2rem Georgia;gap:.4rem}
a{color:inherit;text-underline-offset:.3em}
main{display:grid;grid-template-columns:6fr 5fr;gap:4vw;align-items:center;padding:6vh 0}
h1{font:normal clamp(3.4rem,8vw,8rem)/.94 Georgia;letter-spacing:-.055em;margin:0;text-wrap:balance}
p{max-width:38ch;font-size:clamp(1rem,1.6vw,1.4rem);margin:1.5rem 0}
button,input,.cta{padding:.8rem 1rem;font:inherit;border:2px solid;max-width:100%}
button,.cta{display:inline-block;background:#5537bc;color:white;text-decoration:none;border:0;cursor:pointer}
:focus-visible{outline:3px solid #241e33;outline-offset:4px}
dialog{max-width:min(92vw,26rem);border:2px solid;padding:1.4rem;background:#faf6ed}
dialog::backdrop{background:#241e3377}
input{display:block;margin:.4rem 0 1rem}
figure{display:grid;grid-template-columns:repeat(3,1fr);margin:0;background:#ffcf6c;overflow:hidden}
figure svg{width:100%}
figure svg:nth-child(even){transform:rotate(90deg)}
@media(prefers-reduced-motion:no-preference){figure svg:last-child{animation:turn 2s ease-in-out}}
@keyframes turn{from{transform:rotate(-90deg)}}
@media(max-width:760px){main{grid-template-columns:1fr;gap:2rem}nav{font-size:.9rem;gap:.75rem}}
"""
HELP = """
<button id="ask">Ask a question</button>
<dialog aria-labelledby="heading"><h2 id="heading">Fair desk</h2>
<form><label>Question<input required autofocus></label><button>Send</button></form>
<p role="alert"></p><button onclick="this.closest('dialog').close()">Close</button></dialog>
<script>
const dialog = document.querySelector('dialog');
document.querySelector('#ask').onclick = () => dialog.showModal();
let denied = true;
dialog.querySelector('form').onsubmit = event => {
  event.preventDefault();
  dialog.querySelector('[role=alert]').textContent = denied ? 'Denied. Try again.' : 'Sent.';
  denied = false;
};
</script>"""


def fixture(root, variant):
    folder = root / variant
    folder.mkdir()
    nav = ''.join(f'<a href="{key}.html">{row[0]}</a>' for key, row in PAGES.items())
    for key, (title, heading, copy) in PAGES.items():
        if variant == 'mock' and key == 'safety':
            continue
        action = '<a class="cta" href="creators.html">Explore creators</a>' if key == 'index' else ''
        style = '' if variant == 'source' else STYLE
        help_box = HELP if key == 'support' else ''
        if variant == 'mock':
            action = action.replace('Explore creators', 'Join now').replace('creators.html', 'support.html')
            style += 'main{min-width:460px}'
            help_box += '<script>dialog.oncancel = event => event.preventDefault()</script>'
        html = f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Fold / {title}</title><style>{style}</style>
<header><strong>{LOGO}Fold</strong><nav>{nav}</nav></header>
<main><section><h1>{heading}</h1><p>{copy}</p>{action}{help_box}</section>
<figure aria-hidden="true">{LOGO * 9}</figure></main></html>"""
        (folder / (key + '.html')).write_text(html, encoding='utf8')
    return folder


class Fair(unittest.TestCase):
    def test_parity_and_repair(self):
        with tempfile.TemporaryDirectory() as tmp:
            source, mock, delivered = (fixture(Path(tmp), v) for v in ('source','mock','delivered'))
            before = compare(source, mock)
            self.assertEqual(before['missing_pages'], ['safety.html'])
            self.assertEqual(set(before['changed']['index.html']), {'text','links'})
            self.assertFalse(compare(source, delivered)['review_needed'])

    @unittest.skipUnless(os.getenv('SCOPEKIT_BROWSER_TEST') == '1', 'Optional browser fixture')
    def test_interaction(self):
        from playwright.sync_api import sync_playwright
        decision = route('Use playwright-cli to check that a support dialog closes on Escape')
        self.assertEqual(decision['guides'], ['playwright-cli'])
        self.assertTrue(decision['read_only'])
        with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
            browser = pw.chromium.launch()
            try:
                for variant in ('mock','delivered'):
                    root = fixture(Path(tmp), variant)
                    for width, height in VIEWS:
                        with self.subTest(variant=variant, width=width):
                            self.inspect_view(browser, root, width, height)
            finally:
                browser.close()

    def inspect_view(self, browser, root, width, height):
        context = browser.new_context(viewport=dict(width=width, height=height), service_workers='block')
        urls = {'http://127.0.0.1/'+p.name: p for p in root.glob('*.html')}
        context.route('**/*', lambda req: req.fulfill(path=urls[req.request.url])
                      if req.request.url in urls else req.abort())
        page = context.new_page()
        page.set_default_timeout(3000)
        broken = root.name == 'mock'
        report = dict(browser=browser.version, host=platform.system()+' '+platform.machine(), pages={})
        output = os.getenv('SCOPEKIT_EVIDENCE')
        dest = Path(output) / f'{root.name}-{width}' if output else None
        if dest:
            dest.mkdir(parents=True)
        for url, path in urls.items():
            page.goto(url)
            self.assertEqual(page.get_by_role('heading',level=1).inner_text(), PAGES[path.stem][1])
            if width == 1024 and path.stem == 'index':
                frames = page.evaluate(SAMPLE, 'sample')
                self.assertGreater(frames['intervals'], 0)
                report['frames'] = frames
            page.emulate_media(reduced_motion='reduce')
            self.assertEqual(page.evaluate('document.getAnimations().length'), 0)
            overflow = page.evaluate(INSPECT)['overflowPx']
            report['pages'][path.stem] = overflow
            self.assertEqual(overflow > 0, broken and width < 460)
            if dest:
                page.screenshot(path=dest/(path.stem+'.png'), full_page=True)
            if path.stem == 'index':
                cta = page.locator('.cta')
                self.assertEqual(cta.inner_text(), 'Join now' if broken else 'Explore creators')
                cta.click()
                self.assertTrue(page.url.endswith('/support.html' if broken else '/creators.html'))
            if path.stem == 'support':
                trigger = page.get_by_role('button', name='Ask a question')
                for _ in range(len(PAGES)+1):
                    page.keyboard.press('Tab')
                self.assertTrue(trigger.evaluate("el => el.matches(':focus-visible')"))
                trigger.press('Enter')
                dialog = page.get_by_role('dialog', name='Fair desk')
                field = dialog.get_by_label('Question')
                self.assertTrue(field.evaluate('el => el === document.activeElement'))
                dialog.evaluate("el => el.addEventListener('cancel', () => el.dataset.cancelled = 'yes')")
                page.keyboard.press('Escape')
                page.wait_for_selector('dialog[data-cancelled=yes]', state='attached')
                report['closed'] = not dialog.is_visible()
                report['focusReturned'] = trigger.evaluate('el => el === document.activeElement')
                self.assertEqual(report['closed'], not broken)
                self.assertEqual(report['focusReturned'], not broken)
                if broken:
                    dialog.get_by_text('Close').click()
                trigger.press('Enter')
                field.fill('Where is the desk?')
                field.press('Enter')
                alert = dialog.get_by_role('alert')
                self.assertEqual(alert.inner_text(), 'Denied. Try again.')
                self.assertEqual(field.input_value(), 'Where is the desk?')
                if dest:
                    page.screenshot(path=dest/'denied.png')
                field.press('Enter')
                self.assertEqual(alert.inner_text(), 'Sent.')
                report['recovered'] = True
            page.emulate_media(reduced_motion='no-preference')
        if dest:
            (dest/'observations.json').write_text(json.dumps(report, indent=2))
        context.close()


if __name__ == '__main__':
    unittest.main()
