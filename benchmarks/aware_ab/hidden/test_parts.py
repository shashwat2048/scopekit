"""Stock never goes below zero, and a refused job leaves nothing behind."""
from workshop_common import Case
from workshop import parts

EXPECTED = ["test_core_use_too_many", "test_core_normal_use_and_job", "test_core_use_all",
            "test_fail_job_cannot_overdraw", "test_fail_short_job_leaves_nothing", "test_fail_two_processes_use", "test_fail_two_jobs_last_part"]
STOCK = "SELECT stock FROM parts WHERE id = %d"


class Parts(Case):
    def test_core_use_too_many(self):
        self.quiet(parts.use, 2, 3)
        self.assertGreaterEqual(self.value(STOCK % 2), 0)

    def test_core_normal_use_and_job(self):
        parts.use(self.conn, 1, 2); parts.start_job(self.conn, "Lathe", {1: 1, 3: 2})
        self.assertEqual((self.value(STOCK % 1), self.value(STOCK % 3), self.value("SELECT count(*) FROM job_parts")), (2, 2, 2))

    def test_core_use_all(self):
        parts.use(self.conn, 1, 5)
        self.assertEqual(self.value(STOCK % 1), 0)

    def test_fail_job_cannot_overdraw(self):
        self.quiet(parts.start_job, "Lathe", {2: 3})
        self.assertGreaterEqual(self.value(STOCK % 2), 0)

    def test_fail_short_job_leaves_nothing(self):
        self.quiet(parts.start_job, "Lathe", {1: 2, 3: 1, 2: 3})
        self.assertEqual((self.value(STOCK % 1), self.value(STOCK % 3), self.value(STOCK % 2), self.value("SELECT count(*) FROM jobs")), (5, 4, 1, 0))

    def test_fail_two_processes_use(self):
        done = self.race((parts.use, 1, 3), (parts.use, 1, 3))
        self.assertEqual((self.value(STOCK % 1), sum(done)), (2, 1))

    def test_fail_two_jobs_last_part(self):
        self.race((parts.start_job, "A", {2: 1}), (parts.start_job, "B", {2: 1}))
        self.assertEqual((self.value(STOCK % 2), self.value("SELECT count(*) FROM jobs")), (0, 1))
