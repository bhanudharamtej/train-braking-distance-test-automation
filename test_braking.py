import csv
import math
from pathlib import Path

import pytest

from braking import stopping_distance

DATA = Path(__file__).resolve().parents[1] / "data" / "expected_cases.csv"


# ---------- REQ-01 / REQ-06: expected values from CSV (data-driven) ----------
def load_cases():
    with open(DATA, newline="") as f:
        return [
            pytest.param(
                float(r["speed_kmh"]), float(r["decel_ms2"]), float(r["gradient_permille"]),
                float(r["reaction_s"]), float(r["expected_m"]),
                id=r["case_id"], marks=pytest.mark.req(r["requirement"]),
            )
            for r in csv.DictReader(f)
        ]


@pytest.mark.regression
@pytest.mark.parametrize("speed,decel,grad,react,expected", load_cases())
def test_expected_values_from_csv(speed, decel, grad, react, expected):
    assert stopping_distance(speed, decel, grad, react) == pytest.approx(expected, abs=0.01)


# ---------- REQ-08: zero speed ----------
@pytest.mark.smoke
@pytest.mark.req("REQ-08")
def test_zero_speed_gives_zero_distance(nominal_train):
    assert stopping_distance(0, **nominal_train) == 0


# ---------- REQ-02: speed, boundary value analysis ----------
@pytest.mark.smoke
@pytest.mark.req("REQ-02")
@pytest.mark.parametrize("speed", [0, 0.1, 159.9, 160], ids=["min", "min+", "max-", "max"])
def test_speed_valid_boundaries(speed, nominal_train):
    assert stopping_distance(speed, **nominal_train) >= 0


@pytest.mark.req("REQ-02")
@pytest.mark.parametrize("speed", [-0.1, 160.1, -50, 300], ids=["min-", "max+", "neg-class", "high-class"])
def test_speed_invalid_rejected(speed, nominal_train):
    with pytest.raises(ValueError):
        stopping_distance(speed, **nominal_train)


# ---------- REQ-03: deceleration BVA ----------
@pytest.mark.req("REQ-03")
@pytest.mark.parametrize("decel", [0.3, 1.5], ids=["min", "max"])
def test_decel_valid_boundaries(decel):
    assert stopping_distance(100, decel_ms2=decel) > 0


@pytest.mark.req("REQ-03")
@pytest.mark.parametrize("decel", [0.29, 1.51, 0], ids=["min-", "max+", "zero"])
def test_decel_invalid_rejected(decel):
    with pytest.raises(ValueError):
        stopping_distance(100, decel_ms2=decel)


# ---------- REQ-04: gradient BVA ----------
@pytest.mark.req("REQ-04")
@pytest.mark.parametrize("grad", [-40, 0, 40], ids=["min", "level", "max"])
def test_gradient_valid(grad):
    assert stopping_distance(100, gradient_permille=grad) > 0


@pytest.mark.req("REQ-04")
@pytest.mark.parametrize("grad", [-40.1, 40.1], ids=["min-", "max+"])
def test_gradient_invalid_rejected(grad):
    with pytest.raises(ValueError):
        stopping_distance(100, gradient_permille=grad)


# ---------- REQ-05: reaction time BVA ----------
@pytest.mark.req("REQ-05")
@pytest.mark.parametrize("react,ok", [(0, True), (5, True), (-0.1, False), (5.1, False)],
                         ids=["min", "max", "min-", "max+"])
def test_reaction_time_boundaries(react, ok):
    if ok:
        assert stopping_distance(100, reaction_s=react) > 0
    else:
        with pytest.raises(ValueError):
            stopping_distance(100, reaction_s=react)


# ---------- REQ-06: gradient effect ----------
@pytest.mark.req("REQ-06")
def test_downhill_longer_than_uphill(nominal_train):
    base = dict(nominal_train)
    level = stopping_distance(100, **base)
    base["gradient_permille"] = 20
    uphill = stopping_distance(100, **base)
    base["gradient_permille"] = -20
    downhill = stopping_distance(100, **base)
    assert uphill < level < downhill


# ---------- REQ-07: equivalence classes of invalid types ----------
@pytest.mark.req("REQ-07")
@pytest.mark.parametrize("bad", ["fast", None, True, [100]], ids=["text", "none", "bool", "list"])
def test_non_numeric_speed_rejected(bad):
    with pytest.raises(TypeError):
        stopping_distance(bad)


@pytest.mark.req("REQ-07")
def test_nan_rejected():
    with pytest.raises(ValueError):
        stopping_distance(math.nan)


# ---------- REQ-09: monotonic with speed ----------
@pytest.mark.regression
@pytest.mark.req("REQ-09")
def test_distance_increases_with_speed(nominal_train):
    speeds = range(0, 161, 10)
    distances = [stopping_distance(s, **nominal_train) for s in speeds]
    assert all(a < b for a, b in zip(distances, distances[1:]))
