"""Reproduce historical report-checker limitations on synthetic records only."""
import argparse
import ast
from pathlib import Path
import runpy
import subprocess

import numpy as np

PIN = "3056a37b71f5535a79ca0dcf1ae13bbdacb373a3"


def audit(root):
    fixture = runpy.run_path(str(root / "tests/test_kd_schedule_controls.py"))
    make = fixture["round_record"]
    check = fixture["verify_policy_record"]
    # The stock fixture gives every source accuracy 0.8. Small wins ties.
    check(make(1, teacher="small"), "adaptive_only")
    inferior = make(1)
    inferior["clusters"]["deep"]["pre_kd_validation"]["accuracy"] = 0.6
    cases = {"inferior teacher": inferior, "wrong tie winner": make(1),
             "ineligible teacher": make(1), "unjustified skip": make(1, teacher=None),
             "impossible accuracy": make(1, teacher="small")}
    stale = cases["ineligible teacher"]["clusters"]["deep"]
    stale["retained_previous_model"] = True
    stale["kd"] = {"performed": False, "reason": "no_accepted_uploads"}
    for cluster in cases["unjustified skip"]["clusters"].values():
        cluster["kd"] = {"performed": False, "reason": "no_eligible_teacher"}
        cluster["post_kd_validation"] = cluster["pre_kd_validation"]
    bad = cases["impossible accuracy"]["clusters"]["deep"]
    bad["kd"]["candidate_validation"]["accuracy"] = 1.5
    for name, record in cases.items():
        try:
            check(record, "adaptive_only")
        except ValueError as exc:
            print(name, "rejected", exc)
        else:
            print(name, "ACCEPTED by historical verifier")

    # Exercise only the pure decision helper, without importing TensorFlow.
    path = root / "src/ead_dc_fl/models_and_kd.py"
    tree = ast.parse(path.read_text(encoding="utf-8-sig"))
    node = next(n for n in tree.body if isinstance(n, ast.FunctionDef)
                and n.name == "commit_or_revert")
    scope = {"np": np}
    exec(compile(ast.Module(body=[node], type_ignores=[]), str(path), "exec"), scope)

    class Student:
        state = "candidate"

        def set_weights(self, state):
            self.state = state

    for value, expected in [(0.7, False), (0.8, True), (0.9, True),
                            (float("nan"), None), (1.5, None)]:
        student = Student()
        try:
            decision = scope["commit_or_revert"](student, "aggregate", 0.8, value)
        except ValueError:
            decision = None
        if decision is not expected or student.state != ("candidate" if expected else "aggregate"):
            raise RuntimeError("Unexpected decision or restoration")
    print("PASS five isolated decision checks")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path)
    root = parser.parse_args().checkout.resolve()
    def git(*args):
        return subprocess.check_output(["git", "-C", str(root), *args], text=True).strip()
    if git("rev-parse", "HEAD") != PIN or git("status", "--porcelain"):
        raise SystemExit("Use a clean, trusted checkout at " + PIN)
    audit(root)
