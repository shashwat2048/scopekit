import unittest

from scripts.package import is_supported_binary, release_path


class PackageTests(unittest.TestCase):
    def test_public_evidence_boundary(self):
        for path in (".claude/settings.local.json", "benchmarks/agent_ab/ab.py",
                     "benchmarks/agent_ab/raw/session.jsonl", "benchmarks/agent_ab/runs/run.json",
                     "benchmarks/agent_ab/results/runs.jsonl", "benchmarks/agent_ab/results/report.md",
                     "benchmark-private/answers.json", "benchmarks/agent_ab/results/answers.json"):
            self.assertFalse(release_path(path), path)
        for path in ("benchmarks/agent_ab/results/attempts.jsonl", "benchmarks/agent_ab/fixture/README.md",
                     "benchmarks/agent_ab/results/measurements.md", "benchmarks/agent_ab/finalize.py"):
            self.assertTrue(release_path(path), path)

    def test_allows_only_the_tracked_png_asset(self):
        png=b"\x89PNG\r\n\x1a\n\x00image data"
        self.assertTrue(is_supported_binary("ScopeKit-Kitten.png",png))
        self.assertFalse(is_supported_binary("other.png",png))
        self.assertFalse(is_supported_binary("ScopeKit-Kitten.png",b"\x00not a PNG"))
        self.assertFalse(is_supported_binary("ScopeKit-Kitten.png",b""))


if __name__=="__main__": unittest.main()
