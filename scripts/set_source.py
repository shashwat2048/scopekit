"""Set all user-visible clone URLs in one explicit maintainer step."""
from pathlib import Path
import argparse
import re

ROOT = Path(__file__).resolve().parents[1]
p = argparse.ArgumentParser(description=__doc__)
p.add_argument('url', help='HTTPS GitHub clone URL ending in .git')
args = p.parse_args()
pattern = r'https://github[.]com/[A-Za-z0-9][A-Za-z0-9-]*/[A-Za-z0-9_.-]+[.]git'
if not re.fullmatch(pattern, args.url):
    p.error('Use an HTTPS GitHub clone URL without embedded credentials')
source = ROOT/'SOURCE'
old = source.read_text(encoding='utf8').strip()
if not re.fullmatch(pattern,old):
    p.error('Restore the previous value in SOURCE first')
edits = {}
for path in (ROOT/'README.md',ROOT/'prompts/SETUP.md',source):
    if path.is_symlink():
        p.error('Unexpected symlink')
    text = path.read_text(encoding='utf8')
    if old not in text:
        p.error('Source mismatch at '+path.name)
    edits[path]=text.replace(old,args.url)
for path,text in edits.items():
    path.write_bytes(text.encode())
print('Updated SOURCE, README and setup prompts. Review the diff before publishing.')
