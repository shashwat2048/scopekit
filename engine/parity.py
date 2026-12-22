"""Compare exported HTML snapshots. Purely local, no browser or script execution."""
from collections import Counter
from html.parser import HTMLParser
import json
from pathlib import Path

from . import nav

def clean(value):
    return " ".join(value.split())

class Copy(HTMLParser):
    """Preserve text within blocks across inline formatting. Allow whole blocks to move."""
    boundaries=set("article aside blockquote br button dd details div dl dt fieldset figcaption figure footer form h1 h2 h3 h4 h5 h6 header hr label li main nav ol option p pre section summary table td th title tr ul".split())
    ignored={"script","style","template","svg","noscript"}
    def __init__(self):
        super().__init__()
        self.skip=[]
        self.parts=[]
        self.in_title=False
        self.links=[]
        self.items={k:Counter() for k in ("text","links","labels","actions")}

    def flush(self):
        value=clean("".join(self.parts))
        if value and self.in_title: self.items["labels"][("title",value)]+=1
        elif value: self.items["text"][value]+=1
        self.parts.clear()

    def handle_starttag(self,tag,attrs):
        if tag in self.ignored: self.skip.append(tag)
        if self.skip: return
        if tag in self.boundaries: self.flush()
        if tag=="title": self.in_title=True
        a=dict(attrs)
        if tag=="a" and "href" in a:
            self.links.append((a.get("href") or "",[]))
        for key in ("alt","aria-label","placeholder"):
            if a.get(key): self.items["labels"][(key,clean(a[key]))]+=1
        if tag=="form":
            self.items["actions"][((a.get("method") or "get").lower(),a.get("action") or "")]+=1
        if tag=="input" and (a.get("type") or "").lower() in {"button","submit","reset"}:
            self.items["labels"][("value",clean(a.get("value") or ""))]+=1

    def handle_endtag(self,tag):
        if self.skip:
            if self.skip[-1]==tag: self.skip.pop()
            return
        if tag in self.boundaries: self.flush()
        if tag=="title": self.in_title=False
        if tag=="a" and self.links:
            href,parts=self.links.pop()
            self.items["links"][(href,clean("".join(parts)))]+=1

    def handle_data(self, data):
        if not self.skip:
            self.parts.append(data)
            if self.links: self.links[-1][1].append(data)

def snapshot(folder):
    if folder.is_symlink() or not folder.exists():
        raise ValueError("Choose an existing HTML file or snapshot directory, without links.")
    single=folder.is_file()
    if single: paths=[folder]
    else:
        paths=(p for p in folder.rglob("*") if p.suffix.lower() in {'.htm','.html'})
    result={}
    total=0
    for p in paths:
        key=p.name if single else p.relative_to(folder).as_posix()
        if p.suffix.lower() not in {'.htm','.html'} or not nav.wanted(key):
            raise ValueError('Use a dedicated directory of ordinary HTML snapshots')
        if p.is_symlink() or not p.is_file() or (not single and p.resolve()!=folder.resolve()/key):
            raise ValueError("Indirect snapshot path")
        total+=p.stat().st_size
        if len(result)>=500 or total>50_000_000 or p.stat().st_size>nav.MAX_BYTES:
            raise ValueError("Limit snapshots to 500 pages, 2 MB each and 50 MB in total.")
        parser=Copy()
        data=p.read_text(encoding='utf-8-sig')
        if '\x00' in data: raise ValueError("Expected a text snapshot")
        parser.feed(data)
        parser.close()
        parser.flush()
        result["page" if single else key]=parser.items
    if not result: raise ValueError("No HTML snapshots found")
    return result

def compare(before,after):
    if before.is_file()!=after.is_file():
        raise ValueError("Compare two HTML files or two directories")
    if before.resolve()==after.resolve():
        raise ValueError("Provide independent source and candidate snapshots")
    source,candidate=snapshot(before),snapshot(after)
    changes={}
    for k in sorted(source.keys() & candidate.keys()):
        rows={}
        for field,original in source[k].items():
            new=candidate[k][field]
            if original!=new:
                rows[field]={"missing":sum((original-new).values()),"added":sum((new-original).values())}
        if not source[k]["text"] or not candidate[k]["text"]:
            rows["empty_text"]=True
        if rows: changes[k]=rows
    missing=sorted(source.keys()-candidate.keys())
    extra=sorted(candidate.keys()-source.keys())
    return {"source_pages":len(source),"candidate_pages":len(candidate),"missing_pages":missing,
            "extra_pages":extra,"changed":changes,"review_needed":bool(changes or missing or extra)}

def run(args):
    result=compare(args.before,args.after)
    if args.json:
        print(json.dumps(result,indent=2))
    else:
        print(f"Source {result['source_pages']} pages · candidate {result['candidate_pages']} pages")
        for field in ("missing_pages","extra_pages","changed"):
            if result[field]: print(field,json.dumps(result[field],ensure_ascii=True))
        print("Review differences." if result["review_needed"] else "No differences in checked fields.")
        print("Check rendered visibility, behavior, media, reading order and Figma separately.")
    return int(result['review_needed'])
