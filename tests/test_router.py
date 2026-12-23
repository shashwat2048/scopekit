from pathlib import Path
import json
import re
import sys
import unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from engine.router import route
from engine.skills import CARDS,PROFILES,select,guide,index,load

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
        from engine.install import render
        for names in [*PROFILES.values(), {"designer", "why"}, *({n} for n in CARDS)]:
            for shared, prefix in ((False, ".scopekit"), (True, "~/.scopekit")):
                text = guide(names, prefix)
                self.assertLessEqual(len(text.encode()), 800)
                self.assertLessEqual(len(text.split()), 100)
                self.assertIn(prefix+"/INDEX.md", text)
                self.assertIn(prefix+"/skills/NAME/SKILL.md", text)
                listing = index(names)
                self.assertNotRegex(text + listing, r"@[A-Z]+@")
                self.assertLess(len((text+listing).encode()), 2264)
                pattern = re.search(r"Open (\S+) relative to this index", listing)[1]
                listed = re.findall(r"^- ([\w-]+) — .+", listing, re.M)
                self.assertCountEqual(listed, names)
                files, _ = render(dict(skills=sorted(names), agents=["generic"], native="off"), shared)
                self.assertEqual(files[".scopekit/INDEX.md"], listing.encode())
                for name in listed:
                    path = pattern.replace("NAME", name)
                    self.assertEqual(path, f"skills/{name}/SKILL.md")
                    body = load(name)
                    if name == "ui-review" and "designer" not in names:
                        body = body.replace("Use the [designer checklist](../designer/craft.md) for relevant screens. ", "")
                    self.assertEqual(files[".scopekit/"+path], body.encode())
                    self.assertEqual(route("help", names, manual=name)["skills"], [name])


class Resources(unittest.TestCase):
    def test_resource_cases(self):
        for task, primary, read, key in json.loads((ROOT/'benchmarks/resources.json').read_text()):
            with self.subTest(task=task):
                r = route(task)
                self.assertEqual((next(iter(r['skills']), None), r['read_only']), (primary, read))
                self.assertEqual(r['guides'], [key] if key else [])
                self.assertEqual(len(r['resources']), int(bool(key)))
                for names in (PROFILES['minimal'], PROFILES['backend'], {'docs'}):
                    limited = route(task, names)
                    self.assertLessEqual(set(limited['skills']), names)
                    self.assertFalse(limited['resources'] or limited['guides'])

    def test_negative_neighbors(self):
        for task in ('Improve taste skills', 'Review web-design-guidelines2', 'Read myawesome-design-md',
                     'Convert image to codec', 'playwright-client', 'Playwright CLI mentioned only in a log',
                     'Inspect API logs containing playwright-cli', 'Use image-to-code in backend API logs'):
            with self.subTest(task=task):
                r = route(task)
                self.assertFalse(r['resources'] or r['guides'])
                # Names outside word boundaries retain the old 'design' and 'client' hints.
                legacy = {'Read myawesome-design-md': ['designer'], 'playwright-client': ['ss-frontend']}
                if task in legacy:
                    self.assertEqual(r['skills'], legacy[task])
                else:
                    self.assertFalse(set(r['skills']) & {'ss-frontend','designer','ui-review','ss-fullstack'})

    def test_stages_and_risk(self):
        r = route('/web-design-guidelines /image-to-code /taste-skill implement this screenshot')
        self.assertEqual(r['skills'], ['designer','ss-frontend','ui-review'])
        self.assertEqual(set(r['guides']), {'web-design-guidelines','taste-skill','image-to-code'})
        for suffix in ('', ' with Taste Skill', ' with web-design-guidelines', ' and improve UI contrast'):
            r = route('Fix duplicate payment on retry in UI and API' + suffix, mode='quick')
            self.assertEqual(r['skills'], ['diagnose','backend-systems','ss-fullstack'])
            self.assertEqual(r['risk'], 'high')
        r = route('Fix a race condition when two jobs bill twice')
        self.assertEqual(r['skills'], ['diagnose','backend-systems','tdd'])
        self.assertEqual(route('Design a database schema for events')['skills'], ['architect','backend-systems'])
        self.assertTrue(route('Use image-to-code to implement this screenshot. Review only')['read_only'])
        self.assertIn('focus return', ' '.join(route('Use playwright-cli')['checks']))

    def test_review_priority(self):
        r = route('Use image-to-code to implement this screenshot and review with web-design-guidelines')
        self.assertFalse(r['read_only'])
        self.assertEqual(r['skills'], ['ss-frontend','ui-review'])
        r = route('Review only. Use image-to-code to implement a screenshot')
        self.assertTrue(r['read_only'])
        self.assertEqual(r['mode'], 'audit')
        r = route('Use Playwright CLI to check login dialog')
        self.assertEqual(r['skills'], ['ui-review','security-review'])
        self.assertEqual(r['guides'], ['playwright-cli'])
        self.assertTrue(r['read_only'])
        r = route('Use Taste Skill')
        self.assertEqual(len(r['reasons']),len(set(r['reasons'])))
        r = route('/designer fix duplicate payment on retry in UI and API')
        self.assertIn('backend-systems',r['skills'])
        self.assertIn('ss-fullstack',r['skills'])

        many=route('/designer /animator /ss-frontend /ui-review build a homepage')
        self.assertLessEqual(len(many['skills']),3)
        self.assertIn('ui-review',many['skills'])


if __name__ == "__main__":
    unittest.main()
