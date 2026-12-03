import csv
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

RESULTS = []


@pytest.fixture
def nominal_train():
    """Typical passenger train parameters used by many tests."""
    return {"decel_ms2": 0.7, "gradient_permille": 0.0, "reaction_s": 2.0}


def pytest_configure(config):
    config.addinivalue_line("markers", "smoke: quick checks of core behaviour")
    config.addinivalue_line("markers", "regression: full regression suite")
    config.addinivalue_line("markers", "req(id): requirement covered by the test")


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if report.when == "call" or (report.when == "setup" and report.outcome != "passed"):
        reqs = [m.args[0] for m in item.iter_markers("req")]
        RESULTS.append({"test": item.nodeid, "requirements": ";".join(reqs), "result": report.outcome})


def pytest_sessionfinish(session, exitstatus):
    out = ROOT / "reports"
    out.mkdir(exist_ok=True)
    with open(out / "test_results.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["test", "requirements", "result"])
        w.writeheader()
        w.writerows(RESULTS)
    # Requirements traceability matrix: requirement -> tests and pass/fail
    rtm = {}
    for r in RESULTS:
        for req in r["requirements"].split(";"):
            if req:
                rtm.setdefault(req, []).append(r)
    with open(out / "traceability_matrix.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["requirement", "tests", "passed", "failed", "status"])
        for req in sorted(rtm):
            rows = rtm[req]
            passed = sum(r["result"] == "passed" for r in rows)
            failed = len(rows) - passed
            w.writerow([req, len(rows), passed, failed, "PASS" if failed == 0 else "FAIL"])
