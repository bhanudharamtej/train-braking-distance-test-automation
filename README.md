# Train Braking-Distance Test Automation (Python, pytest)

A Python model of a train's safe stopping distance, tested by an automated
pytest suite designed with boundary value analysis (BVA) and equivalence
partitioning (EP), with requirements traceability and HTML reporting.

## Model
Stopping distance = reaction distance + braking distance

- reaction distance = v × t_r
- braking distance = v² / (2 × (a + g × G/1000))

v = speed (m/s), t_r = reaction time (s), a = service-brake deceleration (m/s²),
G = track gradient (‰, positive uphill).

## Test design
- **9 requirements** (`requirements.md`), each covered by tagged tests (`@pytest.mark.req`).
- **BVA:** min, min+, max−, max and just-outside values for speed (0–160 km/h),
  deceleration (0.3–1.5 m/s²), gradient (−40 to +40 ‰) and reaction time (0–5 s).
- **EP:** valid range, negative values, too-high values, non-numeric types (text, None, bool, list, NaN).
- **Data-driven tests:** expected values read from `data/expected_cases.csv` (hand-verified).
- **Fixtures** for shared train parameters; **markers** for smoke and regression runs.

## Run
```bash
pip install -r requirements.txt
pytest --html=reports/test_report.html --self-contained-html   # full suite
pytest -m smoke                                                 # smoke tests only
```

## Outputs (in `reports/`)
- `test_report.html` – HTML test report
- `test_results.csv` – every test with its requirement and result
- `traceability_matrix.csv` – requirement → number of tests, passed, failed, status

Current result: 35 tests, 35 passed, all 9 requirements PASS.
