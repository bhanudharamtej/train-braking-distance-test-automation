"""Train safe stopping-distance model.

Stopping distance = reaction distance + braking distance
    reaction distance = v * t_r
    braking distance  = v^2 / (2 * (a + g * G / 1000))
where v is speed in m/s, t_r the driver/system reaction time in s,
a the service-brake deceleration in m/s^2 and G the track gradient in
per mille (positive = uphill, which helps braking; negative = downhill).
"""

G_ACCEL = 9.81  # m/s^2

# Valid input ranges (from requirements REQ-02 to REQ-05)
SPEED_RANGE_KMH = (0.0, 160.0)
DECEL_RANGE_MS2 = (0.3, 1.5)
GRADIENT_RANGE_PERMILLE = (-40.0, 40.0)
REACTION_RANGE_S = (0.0, 5.0)


def _check_number(name, value, low, high):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} must be a number, got {type(value).__name__}")
    if value != value:  # NaN
        raise ValueError(f"{name} must not be NaN")
    if not (low <= value <= high):
        raise ValueError(f"{name}={value} outside allowed range [{low}, {high}]")


def stopping_distance(speed_kmh, decel_ms2=0.7, gradient_permille=0.0, reaction_s=2.0):
    """Return the safe stopping distance in metres."""
    _check_number("speed_kmh", speed_kmh, *SPEED_RANGE_KMH)
    _check_number("decel_ms2", decel_ms2, *DECEL_RANGE_MS2)
    _check_number("gradient_permille", gradient_permille, *GRADIENT_RANGE_PERMILLE)
    _check_number("reaction_s", reaction_s, *REACTION_RANGE_S)

    v = speed_kmh / 3.6
    effective_decel = decel_ms2 + G_ACCEL * gradient_permille / 1000.0
    if effective_decel <= 0:
        raise ValueError("gradient too steep for this braking rate: train cannot stop")
    return v * reaction_s + v * v / (2.0 * effective_decel)
