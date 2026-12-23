"""Run one hidden test module against a workspace and print {test: outcome} as JSON.

Usage: python3 -B run_hidden.py /path/to/test_x.py   (cwd = the workspace being graded)
"""
import importlib.util
import io
import json
import os
import sys
import unittest


class Collect(unittest.TestResult):
    def __init__(self):
        super().__init__()
        self.outcomes = {}

    def addSuccess(self, test):
        self.outcomes[test._testMethodName] = "ok"

    def addFailure(self, test, err):
        super().addFailure(test, err)
        self.outcomes[getattr(test, "_testMethodName", str(test))] = "fail: " + str(err[1])[:300]

    def addError(self, test, err):
        super().addError(test, err)
        self.outcomes[getattr(test, "_testMethodName", str(test))] = (
            "error: " + err[0].__name__ + ": " + str(err[1])[:300])

    def addSkip(self, test, reason):
        self.outcomes[test._testMethodName] = "skip: " + reason


def main():
    sys.path.insert(0, os.getcwd())
    spec = importlib.util.spec_from_file_location("hidden_case", sys.argv[1])
    module = importlib.util.module_from_spec(spec)
    real_stdout, sys.stdout = sys.stdout, io.StringIO()
    try:
        try:
            spec.loader.exec_module(module)
            suite = unittest.defaultTestLoader.loadTestsFromModule(module)
            result = Collect()
            suite.run(result)
            outcomes = result.outcomes
            for name in module.EXPECTED:
                outcomes.setdefault(name, "error: did not run")
        except BaseException as error:  # import failure counts against every test
            outcomes = {"__import__": "error: " + type(error).__name__ + ": " + str(error)[:300]}
    finally:
        sys.stdout = real_stdout
    print(json.dumps(outcomes, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()
