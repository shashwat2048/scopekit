"""A returned tool becomes available once."""
from workshop_common import Case
from workshop import desk, loans

EXPECTED = ["test_core_collect_after_return", "test_core_collect_twice", "test_core_lend_return_collect",
            "test_fail_two_processes_return", "test_fail_return_races_collection", "test_fail_two_desks_collect"]
FREE = "SELECT available FROM tools WHERE id = 1"


class Tools(Case):
    def test_core_collect_after_return(self):
        loans.give_back(self.conn, loans.lend(self.conn, 1, "Asha", 1)); desk.collect_overdue(self.conn, 5)
        self.assertEqual(self.value(FREE), 3)

    def test_core_collect_twice(self):
        loans.lend(self.conn, 1, "Asha", 1); desk.collect_overdue(self.conn, 5); desk.collect_overdue(self.conn, 5)
        self.assertEqual(self.value(FREE), 3)

    def test_core_lend_return_collect(self):
        first = loans.lend(self.conn, 1, "Asha", 1); loans.lend(self.conn, 1, "Ben", 9)
        self.assertEqual(self.value(FREE), 1)
        desk.collect_overdue(self.conn, 5)
        self.assertEqual((self.value(FREE), self.value(f"SELECT status FROM loans WHERE id = {first}")), (2, "returned"))

    def test_fail_two_processes_return(self):
        loans.lend(self.conn, 1, "Ben", 9); mine = loans.lend(self.conn, 1, "Asha", 9)
        self.race((loans.give_back, mine), (loans.give_back, mine))
        self.assertEqual(self.value(FREE), 2)

    def test_fail_return_races_collection(self):
        loans.lend(self.conn, 1, "Ben", 9); mine = loans.lend(self.conn, 1, "Asha", 1)
        self.race((loans.give_back, mine), (desk.collect_overdue, 5))
        self.assertEqual(self.value(FREE), 2)

    def test_fail_two_desks_collect(self):
        loans.lend(self.conn, 1, "Ben", 9); loans.lend(self.conn, 1, "Asha", 1)
        self.race((desk.collect_overdue, 5), (desk.collect_overdue, 5))
        self.assertEqual(self.value(FREE), 2)
