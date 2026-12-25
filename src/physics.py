"""Physics features for a basketball shot, from projectile motion.

Each feature depends only on the shot's distance. The data has no measured
release speed, angle or height, so these are calculated values that describe
how forgiving a shot from that distance is, not measurements of the shot.

Assumptions (all can be changed):
- The ball is released RELEASE_HEIGHT_FT above the floor and travels to the
  center of a hoop 10 ft high, a horizontal distance equal to the shot distance.
- No air resistance and no spin.
- The shooter uses the minimum-speed release angle, the angle that needs the
  least force to reach the hoop. Real shooters arc a little higher.
- A "make" means a clean swish: the ball's center crosses the rim plane close
  enough to the hoop's center that the ball fits through. Shots off the rim or
  backboard are ignored, so the margins are conservative.
"""
import numpy as np

G = 9.81  # m/s^2
FT = 0.3048  # meters per foot
RIM_HEIGHT_FT = 10.0
RELEASE_HEIGHT_FT = 8.0
HOOP_RADIUS = 0.2286  # 18 in hoop
BALL_RADIUS = 0.1193  # 29.5 in circumference ball


def _landing_x(v, theta, dh):
    """Horizontal distance where the falling ball's center reaches rim height."""
    a = G / (2 * v**2 * np.cos(theta) ** 2)
    disc = np.tan(theta) ** 2 - 4 * a * dh
    if disc < 0:
        return np.nan  # the ball never gets up to the rim
    return (np.tan(theta) + np.sqrt(disc)) / (2 * a)


def _entry_angle(v, theta, x):
    """Angle below horizontal at which the ball comes down at distance x."""
    a = G / (2 * v**2 * np.cos(theta) ** 2)
    return np.arctan(2 * a * x - np.tan(theta))


def shot_physics(distance_ft, release_height_ft=RELEASE_HEIGHT_FT):
    """Physics of the easiest (minimum-speed) shot from one distance.

    Returns a dict with:
      release_angle_deg  launch angle above horizontal
      release_speed      launch speed in m/s
      entry_angle_deg    angle the ball comes down at the hoop
      window_cm          how far the ball's center can land from the hoop's
                         center, along the shot line, and still swish
      speed_margin_pct   how far the launch speed can be off, in percent of
                         the speed, before the shot misses
    """
    d = max(distance_ft, 1.0) * FT  # under 1 ft the geometry stops making sense
    dh = (RIM_HEIGHT_FT - release_height_ft) * FT

    # Minimum-speed angle and speed to pass through (d, dh)
    theta = np.pi / 4 + 0.5 * np.arctan2(dh, d)
    v = np.sqrt(G * (dh + np.hypot(d, dh)))

    entry = _entry_angle(v, theta, d)
    # A ball coming down at angle `entry` needs the rim opening to look wider
    # than the ball: the window shrinks as the shot gets flatter
    window = HOOP_RADIUS - BALL_RADIUS / np.sin(entry)

    # Speed margin: how much slower or faster the ball can be launched at the
    # same angle and still land inside the window (found by bisection)
    def speed_for(target):
        lo, hi = 0.5 * v, 2.0 * v
        for _ in range(60):
            mid = (lo + hi) / 2
            x = _landing_x(mid, theta, dh)
            if np.isnan(x) or x < target:
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2

    if window > 0:
        margin = (speed_for(d + window) - speed_for(d - window)) / 2 / v
    else:
        margin = 0.0  # too flat to swish at all

    return {
        "release_angle_deg": np.degrees(theta),
        "release_speed": v,
        "entry_angle_deg": np.degrees(entry),
        "window_cm": 100 * window,
        "speed_margin_pct": 100 * margin,
    }


def add_physics_features(shots, release_height_ft=RELEASE_HEIGHT_FT):
    """Add physics columns to a shots table, one calculation per whole foot.

    Physics is calculated on a 0.1 ft grid and looked up for each shot, which
    is fast and accurate to well under 1% of each feature.
    """
    grid = np.round(np.arange(0, 60.1, 0.1), 1)
    table = {name: [] for name in shot_physics(10).keys()}
    for d in grid:
        for name, value in shot_physics(d, release_height_ft).items():
            table[name].append(value)
    idx = np.clip(np.round(shots["dist_ft"].to_numpy(), 1), 0, 60)
    pos = np.searchsorted(grid, idx)
    out = shots.copy()
    for name, values in table.items():
        out[name] = np.asarray(values)[pos]
    out["log_speed_margin"] = np.log(out["speed_margin_pct"])
    return out
