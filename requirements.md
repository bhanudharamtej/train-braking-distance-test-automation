# Requirements

| ID | Requirement |
|----|-------------|
| REQ-01 | The system shall return stopping distance (m) = reaction distance + braking distance. |
| REQ-02 | Speed shall be accepted in the range 0–160 km/h; values outside shall be rejected with ValueError. |
| REQ-03 | Service-brake deceleration shall be accepted in the range 0.3–1.5 m/s²; values outside shall be rejected. |
| REQ-04 | Track gradient shall be accepted in the range −40 to +40 ‰; values outside shall be rejected. |
| REQ-05 | Reaction time shall be accepted in the range 0–5 s; values outside shall be rejected. |
| REQ-06 | A downhill gradient shall increase, and an uphill gradient decrease, the stopping distance. |
| REQ-07 | Non-numeric inputs (text, None, bool, NaN) shall be rejected with TypeError/ValueError. |
| REQ-08 | At 0 km/h the stopping distance shall be 0 m. |
| REQ-09 | Stopping distance shall increase with speed (monotonic). |
