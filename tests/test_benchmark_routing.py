"""Adjacent prompts, separate from the scored Orderdesk list."""
import unittest
from engine.router import route
from engine.skills import PROFILES


class BenchmarkRouting(unittest.TestCase):
    def test_persistent_changes_and_presentation(self):
        for task in ("Remove my account", "Let customers delete their accounts",
                     "Add an opt_in column to the customers table", "Drop column foo from accounts",
                     "Implement coupon codes for recurring orders"):
            with self.subTest(task=task):
                r = route(task, mode="quick")
                self.assertEqual(r["risk"], "high")
                self.assertIn("backend-systems", r["skills"])
                self.assertFalse(r["read_only"])
                small = route(task, names=PROFILES["minimal"])
                self.assertEqual(small["risk"], "high")
                self.assertLessEqual(set(small["skills"]), PROFILES["minimal"])
        for task in ("Remove the account icon", "Add a column to the dashboard table UI",
                     "Change the label to discount"):
            self.assertNotEqual(route(task)["risk"], "high", task)

    def test_questions_and_followups(self):
        for task, skill in (("Could users bypass the staff check?", "security-review"),
                            ("Should we split the service or keep it and add caching?", "architect"),
                            ("Can users bypass the role check and delete data?", "security-review"),
                            ("Which tests should we add for billing?", "verification"),
                            ("Help me break this down into milestones", "plan"),
                            ("Tell me what's confusing on the product page", "ui-review"),
                            ("Draw me a diagram of the parser", "visualize")):
            r = route(task)
            self.assertTrue(r["read_only"], task)
            self.assertIn(skill, r["skills"], task)
        self.assertFalse(route("Fix the admin check bypass")["read_only"])
        self.assertFalse(route("Can you fix the admin check?")["read_only"])
        self.assertFalse(route("Should we split the service? Then add tests.")["read_only"])
        self.assertFalse(route("Draw a diagram and update the README")["read_only"])
        self.assertFalse(route("Add the missing billing tests")["read_only"])

    def test_failure_symptoms_do_not_grant_permission(self):
        for task in ("The submit button does nothing", "Background import killed by OOM",
                     "Just find the cause of missing records"):
            r = route(task)
            self.assertTrue(r["read_only"], task)
            self.assertIn("diagnose", r["skills"], task)
        self.assertFalse(route("The import dies with OOM, fix it")["read_only"])
        self.assertIn("performance", route("Make the reports load faster")["skills"])
        self.assertIn("animator", route("Add a fade-out to the sidebar")["skills"])
        self.assertNotIn("performance", route("Change the label to Faster")["skills"])

    def test_small_changes_and_larger_neighbors(self):
        for task in ("Bump version to 3.2.1", "Rename variable count to total in stats.py"):
            self.assertEqual(route(task)["skills"], [], task)
        for task in ("Bump lodash to 5.0.0", "Rename variable x to y across the repo",
                     "Split this package into smaller modules", "Remove dead code from the importer"):
            self.assertIn("maintenance", route(task)["skills"], task)
        self.assertIn("backend-systems", route("Rename variable x to y in billing.py")["skills"])
        self.assertIn("docs", route("Write up the deployment process for operations")["skills"])

    def test_mixed_risk_and_question_boundaries(self):
        for task in ("Add a column to the users table and update the profile page",
                     "Update the UI and add a timezone column to the users table",
                     "Implement a delete account button on the profile page"):
            with self.subTest(task=task):
                r = route(task, mode="quick")
                self.assertEqual(r["risk"], "high")
                self.assertIn("backend-systems", r["skills"])
                self.assertIn("ss-fullstack", r["skills"])
        for task in ("Add a column to the dashboard table UI", "Fix the typo in the delete account button"):
            self.assertNotEqual(route(task)["risk"], "high")
        for task in ("Can someone bypass the admin check and then delete data?",
                     "Should we split the monolith, then add a queue?"):
            self.assertTrue(route(task)["read_only"], task)
        self.assertFalse(route("Can someone bypass the admin check? Then fix it.")["read_only"])
