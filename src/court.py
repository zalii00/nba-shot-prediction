"""Draw an NBA half court in feet, matching the shot data's coordinates.

The hoop's center is at (0, 5.25) and the baseline is at y = 0.
x runs from -25 (one sideline) to 25 (the other).
"""
import numpy as np
from matplotlib.patches import Arc, Circle, Rectangle

HOOP_Y = 5.25


def draw_court(ax, color="#191919", lw=1.0, alpha=0.55, zorder=3):
    """Draw court lines on a matplotlib axis and set equal scaling."""
    style = dict(color=color, lw=lw, alpha=alpha, zorder=zorder, fill=False)

    # Hoop (rim radius 0.75 ft) and backboard (6 ft wide, 4 ft from the baseline)
    ax.add_patch(Circle((0, HOOP_Y), 0.75, **style))
    ax.plot([-3, 3], [4, 4], color=color, lw=lw * 1.5, alpha=alpha, zorder=zorder)

    # Paint: 16 ft wide, 19 ft deep, with the free throw circle (radius 6 ft)
    ax.add_patch(Rectangle((-8, 0), 16, 19, **style))
    ax.add_patch(Arc((0, 19), 12, 12, theta1=0, theta2=180, **style))
    ax.add_patch(Arc((0, 19), 12, 12, theta1=180, theta2=360, linestyle=(0, (3, 3)), **style))

    # Restricted area: 4 ft arc around the hoop
    ax.add_patch(Arc((0, HOOP_Y), 8, 8, theta1=0, theta2=180, **style))

    # Three-point line: straight corners 22 ft from the hoop, then a 23.75 ft arc
    corner_top = HOOP_Y + np.sqrt(23.75**2 - 22**2)  # where the corner meets the arc
    ax.plot([-22, -22], [0, corner_top], color=color, lw=lw, alpha=alpha, zorder=zorder)
    ax.plot([22, 22], [0, corner_top], color=color, lw=lw, alpha=alpha, zorder=zorder)
    start = np.degrees(np.arctan2(corner_top - HOOP_Y, 22))
    ax.add_patch(Arc((0, HOOP_Y), 47.5, 47.5, theta1=start, theta2=180 - start, **style))

    # Outline of the half court shown
    ax.plot([-25, 25, 25, -25, -25], [0, 0, 47, 47, 0], color=color, lw=lw, alpha=alpha, zorder=zorder)

    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    for side in ax.spines.values():
        side.set_visible(False)
    return ax
