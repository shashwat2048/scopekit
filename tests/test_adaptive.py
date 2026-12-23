"""Contracts for optional selection, risk evidence and portable discovery."""
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from engine import frontend, install
from engine.router import route
from engine.skills import CARDS, guide


class Adaptive(unittest.TestCase):
    def test_lookup_verbs_and_neighboring_repairs(self):
        for task in ('Show the tests for billing', 'List the files that handle checkout retries',
                     'List our existing tests for billing'):
            r = route(task)
            self.assertTrue(r['read_only'])
            self.assertEqual(r['skills'], ['repo-map'])
            self.assertEqual(r['risk'], 'high')
        for task in ('List the tests for billing and add a regression test',
                     'Map our repo and add a regression test for duplicate debits'):
            r = route(task)
            self.assertFalse(r['read_only'], task)
            self.assertIn('backend-systems', r['skills'])
        for task in ('Map my repo', 'Create a map of the repo and find tests',
                     'Please create a map of our repository', 'Create a map of a project'):
            r = route(task, mode='quick')
            self.assertEqual(r['skills'], ['repo-map'], task)
            self.assertTrue(r['read_only'], task)
        self.assertFalse(route('Create a map of the repo and update the README')['read_only'])
        answer = route('Please just tell me what this function does')
        self.assertTrue(answer['read_only'])
        self.assertEqual(answer['skills'], [])

    def test_map_object_and_profile(self):
        r = route('Map my reports to the billing API')
        self.assertFalse(r['read_only'])
        self.assertIn('backend-systems', r['skills'])
        r = route('Show the tests for billing', names={'verification'})
        self.assertTrue(r['read_only'])
        self.assertEqual(r['skills'], [])
        self.assertEqual(r['risk'], 'high')

    def test_preserve_request_and_credit_context(self):
        for task in ('Fix a React dialog but leave the code untouched',
                     'Update the login page without touching any files',
                     'Fix a typo without making any changes'):
            self.assertTrue(route(task)['read_only'], task)
        for task in ('Redesign the page. Do not change the copy.',
                     'Redesign the page without making any changes to the copy'):
            r = route(task)
            self.assertFalse(r['read_only'], task)
            self.assertIn('preserve', r['guides'])
        for phrase in ('movie credits', 'film credits', 'opening credits', 'end credits'):
            r = route('Fix a typo in the '+phrase)
            self.assertEqual((r['mode'], r['risk'], r['skills']), ('quick', 'low', []))
        r = route('Fix a typo in the movie credits', paths=['api/wallet/views.py'], mode='quick')
        self.assertEqual(r['risk'], 'high')
        self.assertIn('backend-systems', r['skills'])
        for task in ('Review duplicate wallet deductions for movie credits',
                     'Review credits deducted twice', 'Review billing for the closing credits',
                     'Review year-end credits on an account statement'):
            self.assertIn('backend-systems', route(task)['skills'])

    def test_examples(self):
        cases = json.loads((ROOT/'benchmarks/adaptive.json').read_text(encoding='utf8'))
        for task, paths, skills, risk, read_only, guides in cases:
            with self.subTest(task=task):
                r = route(task, paths=paths)
                self.assertEqual((r['skills'], r['risk'], r['read_only'], r['guides']),
                                 (skills, risk, read_only, guides))

    def test_direct_without_visual_discovery(self):
        with patch.object(frontend, 'package_evidence', side_effect=AssertionError):
            for task in ('Explain this function', 'Rename the local variable i to row',
                         'Find tests for the shadcn checkout button', 'Fix typo in a shadcn label'):
                r = route(task, paths=['ui/grid.tsx'])
                frontend.local_guides(r, ROOT, ['ui/grid.tsx'], CARDS)
                self.assertFalse(r['guides'] or r['resources'])
                self.assertTrue(set(r['skills']) <= {'repo-map'})
        self.assertIn('maintenance', route('Rename a public function across modules')['skills'])
        self.assertIn('how', route('Explain how this function calls the API')['skills'])

    def test_lookup_boundary(self):
        for task in ('Where is the test for refunds?', 'Locate the retry specs',
                     'Find the checkout test for add to cart', 'Show me which tests cover billing'):
            r = route(task, mode='quick')
            self.assertTrue(r['read_only'], task)
            self.assertLessEqual(set(r['skills']), {'repo-map'})
            self.assertIn('assert', ' '.join(r['checks']))
        for task in ('Find the retry tests and write a new one', 'Locate the worker and fix it',
                     'Find and add a regression test', 'Write tests for this API'):
            self.assertFalse(route(task)['read_only'], task)
        for task in ("Find the payment bug, don't fix it", 'Check the wallet debit. Do not patch it.',
                     'Investigate only. Fix duplicate credits', 'Review the worker and never change files'):
            self.assertTrue(route(task)['read_only'], task)

    def test_replay_evidence(self):
        for task in ('Review wallet deductions on redelivery', 'Investigate credits deducted twice',
                     'Review duplicate debits in the UI', 'Review a retried payment'):
            r = route(task, mode='quick')
            self.assertEqual(r['risk'], 'high')
            self.assertTrue(r['read_only'])
            self.assertNotEqual(r['mode'], 'quick')
            self.assertIn('backend-systems', r['skills'])
            for term in ('operation ID','delivery ID','writers','replay','competing','recovery'):
                self.assertIn(term, ' '.join(r['checks']))
        r = route('Fix spelling', paths=[r'src\wallet\tasks.py'], mode='quick')
        self.assertEqual(r['risk'], 'high')
        self.assertIn('backend-systems', r['skills'])
        r = route('/designer fix duplicate payment in UI and API', names={'designer','ss-fullstack'})
        self.assertEqual(r['skills'], ['designer','ss-fullstack'])
        self.assertFalse(r['guides'])
        self.assertIn('operation ID', ' '.join(r['checks']))

    def test_questions_and_scoped_prohibitions(self):
        for task in ("What does this function do?", "Explain this helper."):
            self.assertTrue(route(task)['read_only'])
            self.assertFalse(route(task)['skills'])
        for task in ("Explain the fix for a payment bug", "Check whether a wallet was debited twice",
                     "Find the cause of duplicate payments"):
            r = route(task)
            self.assertTrue(r['read_only'], task)
            self.assertIn('backend-systems', r['skills'])
        self.assertTrue(route("Review the page and change nothing")['read_only'])
        self.assertTrue(route("Do not edit the copy")['read_only'])
        self.assertFalse(route("Review the API and add tests")['read_only'])
        r = route("Redesign the website. Do not change the copy.")
        self.assertFalse(r["read_only"])
        self.assertIn("preserve",r["guides"])
        r = route("Fix duplicate payment in the login UI and API")
        self.assertIn("ss-fullstack", r["skills"])
        self.assertIn("backend-systems", r["skills"])

    def test_map_is_only_a_tie_breaker(self):
        with patch("kit.detected_stack", return_value="Backend") as cached:
            for task in ("Fix typo", "Locate the test for refunds", "Explain this function", "Build a dialog"):
                route(task, stack=cached)
            cached.assert_not_called()
            self.assertEqual(route("Add a filter", stack=cached)["skills"], ["backend-systems"])
            cached.assert_called_once()

    def test_adapter_matrix(self):
        names = ['backend-systems','how','ss-frontend']
        for shared, adapters in ((False,install.PROJECT),(True,install.GLOBAL)):
            prefix = '~/.scopekit' if shared else '.scopekit'
            for agents in [[a] for a in adapters] + [['cursor','codex','claude'], list(adapters)]:
                for native in ('off','agents','claude'):
                    files, blocks = install.render(dict(skills=names, agents=agents, native=native),shared)
                    hooks = {adapters[a] for a in agents}
                    self.assertEqual(set(blocks), {h for h in hooks if not h.startswith('.scopekit/')})
                    for hook in hooks:
                        body = blocks.get(hook, files.get(hook)).decode()
                        self.assertIn('failure', body)
                        self.assertIn('read-only', body)
                        if not shared and hook != 'AGENTS.md' and 'AGENTS.md' in hooks:
                            self.assertIn('if needed', body.lower())
                            self.assertEqual(body.count('.scopekit/CORE.md'), 1)
                            self.assertNotIn('SKILL.md', body)
                        else:
                            self.assertIn(guide(names,prefix), body)
                    wrappers = {p for p in files if p.endswith('/SKILL.md') and not p.startswith('.scopekit/')}
                    expected = set() if native=='off' else {f'.{native}/skills/{n}/SKILL.md' for n in names}
                    self.assertEqual(wrappers, expected)
                    for p in wrappers:
                        self.assertIn(prefix+'/skills/'+p.split('/')[2]+'/SKILL.md',files[p].decode())
