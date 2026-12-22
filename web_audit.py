#!/usr/bin/env python3
"""Screen trusted local pages in Chromium. Findings are signals for human review."""
import argparse
from html.parser import HTMLParser
import json
from pathlib import Path
import sys
from urllib.parse import urlsplit


class Metadata(HTMLParser):
    def __init__(self):
        super().__init__()
        self.values = {}
        self.in_title = False
        self.svg = 0

    def handle_starttag(self, tag, attrs):
        if tag == 'svg':
            self.svg += 1
        if self.svg:
            return
        fields = dict(attrs)
        if tag == 'title':
            self.in_title = True
        if tag == 'meta':
            key = fields.get('property') or fields.get('name') or ''
            value = fields.get('content') or ''
            self.values[key.lower()] = value.strip()
        if tag == 'link' and 'canonical' in (fields.get('rel') or '').lower().split():
            self.values['canonical'] = (fields.get('href') or '').strip()

    def handle_data(self, data):
        if self.in_title and data.strip():
            self.values['title'] = data.strip()

    def handle_endtag(self, tag):
        if tag == 'svg':
            self.svg = max(0, self.svg - 1)
        if tag == 'title':
            self.in_title = False

    def issues(self):
        required = ('title','description','canonical','og:type','og:title','og:description',
                    'og:url','og:image','og:image:alt','twitter:card')
        missing = [k for k in required if not self.values.get(k)]
        for k in ('canonical', 'og:image', 'og:url'):
            if k not in missing:
                target = urlsplit(self.values[k])
                if target.scheme not in ('https','http') or not target.hostname:
                    missing.append(k + ' needs an absolute URL')
        if self.values.get('twitter:card') not in (None,'','summary_large_image'):
            missing.append('expected a large social card')
        return missing


INSPECT = """() => {
  const root = document.documentElement;
  const count = {smallThin:0, missingAlt:0, codeWithoutSlashedZero:0, runningAnimations:0};
  const suspects = [];
  for (const el of document.body.querySelectorAll('*')) {
    const r = el.getBoundingClientRect();
    if (!r.width || !r.height) continue;
    const s = getComputedStyle(el);
    if (s.visibility !== 'visible') continue;
    if (r.right > root.clientWidth+1 || r.left < -1) {
      if (suspects.length < 6) suspects.push(el.localName);
    }
    if (el.matches('img:not([alt])')) count.missingAlt++;
    if (el.matches('code,pre,kbd,samp') && !s.fontVariantNumeric.includes('slashed-zero')
      && !s.fontFeatureSettings.includes('zero')) count.codeWithoutSlashedZero++;
    if (parseFloat(s.fontSize)<16 && parseFloat(s.fontWeight)<400 &&
        [...el.childNodes].some(n=>n.nodeType===3 && n.textContent.trim())) count.smallThin++;
  }
  count.runningAnimations = document.getAnimations().filter(a=>a.playState==='running').length;
  const overflowPx = Math.max(0,root.scrollWidth - root.clientWidth);
  return {overflowPx, suspects:overflowPx ? suspects : [], ...count};
}"""

HERO = """() => {
  const main = document.querySelector('main,[role="main"]') || document.body;
  const visible = selector => [...main.querySelectorAll(selector)].find(el => {
    const r = el.getBoundingClientRect(), css = getComputedStyle(el);
    return r.width > 0 && r.height > 0 && css.visibility === 'visible' &&
      Number(css.opacity) > 0 && !el.closest('[hidden],[inert],[aria-hidden="true"]');
  });
  const heading = visible('h1,[role="heading"][aria-level="1"]');
  const marked = visible('[data-primary-action]');
  const action = marked || visible('a[href],button:not([disabled]),[role="button"]');
  const box = el => {
    if (!el) return null;
    const r = el.getBoundingClientRect();
    return {top:Math.round(r.top), bottom:Math.round(r.bottom),
      left:Math.round(r.left), right:Math.round(r.right)};
  };
  const h = box(heading), a = box(action), warnings = [];
  if (!h) warnings.push('no visible main heading');
  else if (h.top > innerHeight * 0.45) warnings.push('heading starts low');
  if (!a) warnings.push('no visible action candidate');
  else if (a.bottom > innerHeight || a.top < 0 || a.left < 0 || a.right > innerWidth)
    warnings.push('action outside initial viewport');
  else if (innerHeight - a.bottom < 16) warnings.push('action near lower edge');
  return {height:innerHeight,heading:h,action:a,explicitAction:Boolean(marked),warnings};
}"""

SAMPLE = """mode => new Promise(resolve => {
  const maxY = Math.max(0, document.documentElement.scrollHeight-innerHeight);
  if (mode==='scroll' && !maxY) return resolve({skipped:'no scroll range'});
  const gaps = [];
  let start, prior, done = false;
  const timeout = setTimeout(()=>{
    done = true;
    resolve({skipped:'frame sampling timed out'});
  },6000);
  const frame = time => {
    if (done) return;
    if (start === undefined) start=time;
    if (prior !== undefined) gaps.push(time-prior);
    prior=time;
    const progress = Math.min(1,(time-start)/1800);
    if (mode==='scroll') window.scrollTo({top:Math.round(maxY*progress),behavior:'instant'});
    if (progress<1) return requestAnimationFrame(frame);
    clearTimeout(timeout);
    const worst = Math.max(...gaps);
    resolve({sampleMode:mode, intervals:gaps.length, worstMs:+worst.toFixed(2),
             overBudget:gaps.filter(n=>n>1000/24).length,
             meanCallbackFPS:+(gaps.length*1000/(time-start)).toFixed(1)});
  };
  requestAnimationFrame(frame);
})"""


def origin(url):
    parts = urlsplit(url)
    if parts.username is not None or parts.password is not None:
        raise ValueError('Use a local URL without credentials')
    return (parts.scheme, parts.hostname, parts.port or (443 if parts.scheme == 'https' else 80))


def audit_page(browser, args, width, reduced):
    height = args.height or (844 if width < 768 else 900)
    ctx = browser.new_context(viewport={'width':width,'height':height},
                              reduced_motion='reduce' if reduced else 'no-preference',
                              service_workers='block',accept_downloads=False)
    blocked = []
    errors = []
    allowed = origin(args.url)

    def restrict(route):
        req = route.request
        if req.method in ('GET','HEAD') and origin(req.url) == allowed:
            route.continue_()
        else:
            blocked.append(1)
            route.abort()

    try:
        ctx.route('**/*',restrict)
        if hasattr(ctx,'route_web_socket'):
            ctx.route_web_socket('**/*',lambda socket: socket.close())
        page=ctx.new_page()
        page.set_default_timeout(12000)
        page.on('pageerror',lambda error: errors.append(1))
        response=page.goto(args.url,wait_until='domcontentloaded')
        if not response or not response.ok or origin(page.url) != allowed:
            raise ValueError('Local navigation failed or left the requested origin.')
        page.evaluate('() => Promise.race([document.fonts.ready, new Promise(r=>setTimeout(r,2000))])')
        page.wait_for_timeout(350)
        data = page.evaluate(INSPECT)
        data.update(width=width,reducedMotion=reduced)
        if args.hero: data["hero"]=page.evaluate(HERO)
        if args.public:
            head=Metadata()
            head.feed(response.text())
            data['metadataIssues']=head.issues()
        if args.shots:
            label='reduced' if reduced else 'normal'
            page.screenshot(path=str(args.shots/f'{width}-{label}.png'),full_page=False,timeout=8000)
        if args.motion and not reduced:
            data['frames']=page.evaluate(SAMPLE,args.motion)
            data['overflowPx']=max(data['overflowPx'],page.evaluate(INSPECT)['overflowPx'])
        data.update(blockedRequests=len(blocked),pageErrors=len(errors))
        return data
    finally:
        ctx.close()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('url',nargs='?',help='Trusted loopback HTTP(S) page')
    parser.add_argument('--html',type=Path,help='Only inspect social metadata in a local HTML file, without a browser')
    parser.add_argument('--widths',default='320,390,768,1440',help='Comma-separated viewport widths')
    parser.add_argument('--height',type=int,help='Viewport height in CSS pixels, 240 to 3840')
    parser.add_argument('--hero',action='store_true',help='Report the main heading and primary action bounds before scrolling')
    parser.add_argument('--public',action='store_true',help='Check share metadata in the initial HTML')
    parser.add_argument('--motion',choices=('sample','scroll'),help='Sample callback intervals during an ongoing scene or simulated scroll')
    parser.add_argument('--shots',type=Path,help='New directory for viewport screenshots, may contain private content')
    parser.add_argument('--json',action='store_true')
    parser.add_argument('--strict',action='store_true',help='Exit 1 on issues, missed intervals or incomplete observations')
    args=parser.parse_args()
    if args.html:
        if args.url or args.motion or args.shots or args.hero or args.height is not None:
            parser.error('--html is a standalone metadata check.')
        if not args.html.is_file() or args.html.suffix.lower() not in ('.html','.htm'):
            parser.error('Choose a local .html or .htm file.')
        meta=Metadata()
        meta.feed(args.html.read_text(encoding='utf-8-sig'))
        missing=meta.issues()
        if args.json:
            print(json.dumps({'metadataIssues':missing,'reviewNeeded':bool(missing)}))
        else:
            print('Metadata issues:', ', '.join(missing) if missing else 'none detected. Check actual image and crop.')
        return int(args.strict and bool(missing))
    if args.height is not None and not 240<=args.height<=3840:
        parser.error('Choose a height between 240 and 3840.')
    if not args.url:
        parser.error('Choose a loopback URL or --html FILE.')
    if origin(args.url)[:2] not in [(s,h) for s in ('http','https') for h in ('localhost','127.0.0.1','::1')]:
        parser.error('Use a trusted local dev server on localhost, 127.0.0.1 or [::1].')
    widths=list(dict.fromkeys(int(s) for s in args.widths.split(',')))
    if not 1<=len(widths)<=10 or any(w<240 or w>3840 for w in widths):
        parser.error('Choose 1–10 widths from 240 to 3840.')
    try:
        from playwright.sync_api import sync_playwright, Error
    except ImportError:
        parser.error('Optional Playwright environment missing. See the browser setup in FRONTEND.md.')
    if args.shots:
        args.shots.mkdir(mode=0o700,parents=True,exist_ok=False)
    rows=[]
    with sync_playwright() as pw:
        try:
            options={}
            if not Path(pw.chromium.executable_path).is_file():
                for path in ('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome','/usr/bin/chromium','/usr/bin/google-chrome'):
                    if Path(path).is_file():
                        options['executable_path']=path
                        break
            browser=pw.chromium.launch(headless=True,**options)
            try:
                for width in widths:
                    rows.append(audit_page(browser,args,width,False))
                for width in dict.fromkeys((min(widths),max(widths))):
                    rows.append(audit_page(browser,args,width,True))
            finally:
                browser.close()
        except Error as error:
            parser.error(f'Chromium {type(error).__name__}. Check browser setup, page availability and same-origin requests.')
    flagged=False
    for row in rows:
        frames=row.get('frames',{})
        if (any(row[k] for k in ('overflowPx','missingAlt','pageErrors','smallThin','codeWithoutSlashedZero','blockedRequests'))
            or row.get('hero',{}).get('warnings') or row.get('metadataIssues') or frames.get('overBudget') or frames.get('skipped')
            or (row['reducedMotion'] and row['runningAnimations'])):
            flagged=True
    if args.json:
        print(json.dumps({'reviewNeeded':flagged,'observations':rows},indent=2))
    else:
        for row in rows:
            details={k:v for k,v in row.items() if v and k not in ('width','reducedMotion')}
            print(row['width'],'reduced' if row['reducedMotion'] else 'normal',
                  '·',json.dumps(details) if details else 'no signals detected')
        print('Review signals only. Frame samples measure callbacks, not presented FPS. Check real interactions and focus by hand.')
    return int(args.strict and flagged)


if __name__=='__main__':
    try:
        sys.exit(main())
    except (OSError,ValueError) as exc:
        sys.exit('Stopped: '+str(exc))
