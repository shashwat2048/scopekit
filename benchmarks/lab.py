"""Create a disposable local exercise. Never use this example in production."""
from pathlib import Path
import argparse
import subprocess

FILES={
'catalog/__init__.py':'"""Small local example."""\n',
'catalog/service.py':'''BOOKS = {1: "Ocean Floor", 2: "A Long Walk Between Two Distant Towns"}

def get_book(book_id):
    return BOOKS[book_id]

def present(book_id):
    return {"id":book_id,"title":get_book(book_id)}

def search(query):
    return [i for i,title in BOOKS.items() if query.lower() in title.lower()]
''',
'catalog/api.py':'''from .service import present, search

def list_books(query=""):
    return [present(book_id) for book_id in search(query)]
''',
'catalog/stock.py':'''"""Deliberate exercise. Only thread-level coordination in one process is in scope."""
available = {1: 1, 2: 8}

def reserve(book_id, before_write=None):
    n = available.get(book_id,0)
    if n <= 0:
        return False
    if before_write:
        before_write()
    available[book_id] = n - 1
    return True
''',
'tests/test_catalog.py':'''import unittest
from catalog.api import list_books
from catalog.service import present

class Catalog(unittest.TestCase):
    def test_known(self):
        self.assertEqual(present(1),{"id":1,"title":"Ocean Floor"})
    def test_lookup(self):
        self.assertEqual(list_books("OCEAN"),[present(1)])
    def test_unknown(self):
        with self.assertRaises(KeyError):
            present(3)
''',
'web/index.html':'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Reading room</title><link rel="stylesheet" href="style.css">
<main><h1>Reading room</h1><article><h2>A Long Walk Between Two Distant Towns</h2>
<details><summary>View sample</summary><p>We started on the north bank before sunrise.</p></details></article></main></html>''',
'web/style.css':'''main { width: 900px; margin: auto; }
article { padding: 4rem; background: #eee; }
summary { font: 300 12px sans-serif; }''',
'Makefile':"test:\n\tpython3 -m unittest discover -s tests\n",
'README.md':'''# Local practice checkout

In-process Python API and separate static mockup. No server, database or production data.
Run tests from this directory with `python3 -m unittest discover -s tests`.
For a safe demonstration of contention, use a two-party barrier in the optional callback
with a short timeout. Move orchestration outside locks when designing the final test.
'''
}

def create(folder):
    folder.mkdir(parents=True,exist_ok=False)
    for name,body in FILES.items():
        dest=folder/name
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_text(body,encoding="utf-8")
    subprocess.run(["git","init","-q",str(folder)],check=True)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder",type=Path)
    create(p.parse_args().folder)
