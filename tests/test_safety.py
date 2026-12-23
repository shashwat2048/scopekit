"""Rollback safety, partial profiles, report validation and routing priorities."""
import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'benchmarks')]
from engine import install
from engine.skills import guide, select, PROFILES
from engine.router import route
from run import compare, COLUMNS

class Edges(unittest.TestCase):
    def test_failed_write_restores_original(self):
        with tempfile.TemporaryDirectory() as folder:
            base=Path(folder).resolve()
            state=base/'receipt'
            state.mkdir()
            original=base/'AGENTS.md'
            original.write_bytes(b'Original')
            other=base/'GEMINI.md'
            real=install.atomic
            def inject(path,*args,**kwargs):
                if path==other: raise OSError("simulated disk error")
                real(path,*args,**kwargs)
            with patch.object(install,'atomic',inject):
                with self.assertRaisesRegex(OSError,'disk error'):
                    install.commit(base,state,{'AGENTS.md':(b'Original',b'update'),'GEMINI.md':(None,b'new')},{'test':1})
            self.assertEqual(original.read_bytes(),b'Original')
            self.assertFalse(other.exists())
            self.assertFalse((state/'owned.json').exists())
            self.assertFalse(list(state.glob("undo-*/complete")))

    def test_missing_cross_links(self):
        files,_=install.render(dict(skills=["ui-review","ss-frontend"],agents=["generic"],native="off"),False)
        self.assertFalse(any(b'../designer/' in v for v in files.values()))
        self.assertNotIn("movement",guide(["designer"],".scopekit"))
        for name in PROFILES:
            self.assertLessEqual(len(guide(select(name),"~/.scopekit").encode()),800)

    def test_precedence(self):
        self.assertTrue(route("fix the issue",mode="audit")["read_only"])
        self.assertTrue(route("explain how to fix a typo",mode="quick")["read_only"])
        self.assertEqual(route("build a portfolio with animations")["skills"],["designer","ss-frontend","animator"])
        self.assertFalse(route("critique and improve this UI")["read_only"])

    def test_sample_repository(self):
        with tempfile.TemporaryDirectory() as folder:
            target=Path(folder)/'books'
            subprocess.run([sys.executable,'-I',ROOT/'benchmarks/lab.py',target],check=True)
            subprocess.run([sys.executable,'-m','unittest','discover','-s','tests'],cwd=target,check=True,capture_output=True)
            self.assertIn("Full-stack hints",subprocess.check_output([sys.executable,'-I',ROOT/'kit.py','map'],cwd=target,encoding="utf8"))
            self.assertIn("reserve",subprocess.check_output([sys.executable,'-I',ROOT/'kit.py','find','reserve'],cwd=target,text=True))

    def test_paired_measurements(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/"trials.csv"
            with path.open('w',newline='') as f:
                writer=csv.DictWriter(f,fieldnames=COLUMNS)
                writer.writeheader()
                base=dict(scenario="api",pair="1",model="fixture",snapshot="same",conditions="fixed")
                writer.writerow(dict(**base,arm="baseline",calls="3"))
                f.flush()
                with self.assertRaises(ValueError): compare(path)
                writer.writerow(dict(**base,arm="scopekit",calls="2"))
                f.flush()
                self.assertEqual(compare(path)['calls']['paired_difference'],-1)
                writer.writerow(dict(**base,arm="scopekit",calls="1"))
                f.flush()
                with self.assertRaises(ValueError): compare(path)

if __name__=='__main__': unittest.main()
