from pathlib import Path
import json
import sys
import unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from engine.router import route
from engine.skills import CARDS,PROFILES,select,guide

class Routes(unittest.TestCase):
    def test_decision_table(self):
        for task,mode,first,risk,read_only in json.loads((ROOT/"benchmarks/routes.json").read_text()):
            with self.subTest(task=task):
                result=route(task)
                self.assertEqual([result['mode'],next(iter(result['skills']),None),result['risk'],result['read_only']],
                                 [mode,first,risk,read_only])
                self.assertLessEqual(len(result['skills']),3)

    def test_paths_and_escalation(self):
        self.assertEqual(route("update loading state",paths=["client.tsx"])['skills'],['ss-frontend'])
        self.assertEqual(route("update mapping",paths=["web/view.tsx","server/record.go"])['skills'][0],"ss-fullstack")
        high=route("fix typo",paths=["app/migrations/0123.py"],mode="quick")
        self.assertNotEqual(high["mode"],"quick")
        self.assertEqual(high['risk'],'high')
        self.assertTrue(route("review, do not edit",mode="quick")['read_only'])
        self.assertEqual(route("add support for CSV",stack="Backend")['skills'],["backend-systems"])

    def test_profile_constraints(self):
        for key in CARDS:
            self.assertEqual(route("help",manual=key)["skills"],[key])
        for profile in PROFILES:
            names=select(profile)
            for task in ("design a website","review auth permissions","build form and API","write tests","fix a worker bug"):
                self.assertLessEqual(set(route(task,names)["skills"]),set(names))
        self.assertEqual(route("$designer critique this")['skills'],['designer'])
        with self.assertRaises(ValueError): route("help",['plan'],manual='animator')
        with self.assertRaises(ValueError): route("  ")

    def test_core_budget(self):
        text=guide(sorted(CARDS),"~/.scopekit")
        self.assertLess(len(text.encode()),2400)
        self.assertLess(len(text.split()),350)
        self.assertTrue(all(k in text for k in CARDS))
        self.assertNotIn("@KIT@",text)
        self.assertNotIn("@ROUTES@",text)

if __name__=="__main__": unittest.main()
