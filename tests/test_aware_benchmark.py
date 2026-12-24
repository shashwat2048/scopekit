"""The published Aware results must be reproducible and free of private data."""
import json
import re
import subprocess
import sys
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BENCH = ROOT/'benchmarks/aware_ab'
FIELDS = {'model','task','arm','rep','status','reason','model_id','cost_usd','duration_s','turns','output_tokens',
          'tool_calls','kit_cli','kit_risk','workflow_reads','denials','checks'}


class AwareBenchmark(unittest.TestCase):
    def setUp(self):
        self.text = (BENCH/'results.jsonl').read_text(encoding='utf8')
        self.rows = [json.loads(line) for line in self.text.splitlines()]

    def test_records(self):
        slots = Counter((r['model'],r['task'],r['arm'],r['rep']) for r in self.rows)
        self.assertEqual(max(slots.values()),1)
        for r in self.rows:
            self.assertLessEqual(set(r),FIELDS)
        self.assertIsNone(re.search(r'/(Users|home|private|tmp)/|@|session_id',self.text))

    def test_report_matches_records(self):
        report = subprocess.run([sys.executable,'-I',str(BENCH/'analyze.py'),str(BENCH/'results.jsonl')],
                                capture_output=True,encoding='utf8',check=True).stdout
        self.assertEqual(report.strip(),(BENCH/'report.txt').read_text(encoding='utf8').strip())

    def test_seeded_projects_start_green(self):
        for name in ('fixture','fixture-market'):
            subprocess.run([sys.executable,'-B','-m','unittest','discover','-s','tests'],cwd=BENCH/name,check=True,capture_output=True)


if __name__ == '__main__': unittest.main()
