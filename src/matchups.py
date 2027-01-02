"""Player, shot-type and team-defense adjustments for shot make probability.

The data has no opponent column. Each shot's defending team is recovered from
the shooter's team plus HOME_TEAM and AWAY_TEAM.

Shot types come from BASIC_ZONE, which is a court location, not a label written
after the shot. ACTION_TYPE is not used.
"""
import numpy as np
import pandas as pd
from scipy.optimize import minimize_scalar
from scipy.special import expit

# BASIC_ZONE is known from location before the shot. Left and right corner 3s
# are one type: both are short 3s, and notebook 02 found location adds little
# once distance is known.
ZONE_TO_SHOT_TYPE = {
    "Restricted Area": "rim",
    "In The Paint (Non-RA)": "short 2",
    "Mid-Range": "mid-range",
    "Left Corner 3": "corner 3",
    "Right Corner 3": "corner 3",
    "Above the Break 3": "above-break 3",
}
SHOT_TYPES = ("rim", "short 2", "mid-range", "corner 3", "above-break 3")


def clip_prob(p):
    """Keep probabilities away from 0 and 1 so log-odds stay finite."""
    return np.clip(np.asarray(p, dtype=float), 1e-9, 1 - 1e-9)


def shot_loss(y, p):
    """Log loss of each shot. The mean of this is the usual log-loss score."""
    p = clip_prob(p)
    y = np.asarray(y, dtype=float)
    return -(y * np.log(p) + (1 - y) * np.log(1 - p))


def team_abbreviations(shots):
    """Map each team name to its abbreviation.

    A team always appears as either HOME_TEAM or AWAY_TEAM in its own games.
    The abbreviation that shows up in every one of those games is that team.
    """
    name_to_abbr = {}
    for name, group in shots.groupby("TEAM_NAME"):
        games = group.groupby("GAME_ID")[["HOME_TEAM", "AWAY_TEAM"]].first()
        shared = None
        for home, away in games.itertuples(index=False):
            pair = {home, away}
            shared = pair if shared is None else shared & pair
        if shared is None or len(shared) != 1:
            raise ValueError(f"Could not match {name} to one abbreviation.")
        name_to_abbr[name] = shared.pop()
    return name_to_abbr


def add_matchup_columns(shots):
    """Add the defending team and a shot-type label to a shots table.

    opp_name:   the other team in the game
    shot_type:  rim, short 2, mid-range, corner 3 or above-break 3
    player_type: player ID and shot type, used as one group key
    """
    out = shots.copy()
    name_to_abbr = team_abbreviations(out)
    abbr_to_name = {abbr: name for name, abbr in name_to_abbr.items()}
    shooter_abbr = out["TEAM_NAME"].map(name_to_abbr)
    opp_abbr = np.where(shooter_abbr.eq(out["HOME_TEAM"]), out["AWAY_TEAM"], out["HOME_TEAM"])
    out["opp_abbr"] = opp_abbr
    out["opp_name"] = pd.Series(opp_abbr, index=out.index).map(abbr_to_name)
    out["shot_type"] = out["BASIC_ZONE"].map(ZONE_TO_SHOT_TYPE)
    out["player_type"] = out["PLAYER_ID"].astype(str) + " | " + out["shot_type"].astype(str)
    if out["opp_name"].isna().any():
        raise ValueError("Some shots could not be matched to an opponent.")
    return out


def fit_logodds_shifts(data, group_col, logodds, tau):
    """One log-odds shift per group, shrunk toward zero.

    tau sets the shrinkage: smaller tau pulls harder toward zero.
    tau = np.inf means no shrinkage. Same penalty as notebook 05: b^2 / (2 tau^2).
    Groups missing from `data` are left out; callers treat them as shift 0.
    """
    y = data["made"].to_numpy()
    z0 = np.asarray(logodds, dtype=float)
    groups = data[group_col].to_numpy()
    penalty = 0.0 if np.isinf(tau) else 1.0 / (2.0 * tau**2)
    table = pd.DataFrame({"group": groups, "y": y, "z": z0})
    shifts = {}
    for group, part in table.groupby("group", sort=False):
        yg, zg = part["y"].to_numpy(), part["z"].to_numpy()
        shifts[group] = minimize_scalar(
            lambda b, yg=yg, zg=zg: shot_loss(yg, expit(zg + b)).sum() + penalty * b**2,
            bounds=(-4, 4),
            method="bounded",
        ).x
    return pd.Series(shifts, dtype=float)


def apply_logodds_shifts(data, group_col, logodds, shifts):
    """Add each group's shift to the log-odds and turn the result back into a probability.

    A group with no past shots gets shift 0, so it keeps the league prediction.
    """
    shift = data[group_col].map(shifts).fillna(0.0).to_numpy(dtype=float)
    return expit(np.asarray(logodds, dtype=float) + shift)


def logodds_to_fg_points(shift, league_fg):
    """Approximate a log-odds shift as a change in FG%, in percentage points.

    Near the league make rate, a small shift b changes probability by about
    p * (1 - p) * b.
    """
    return 100.0 * league_fg * (1.0 - league_fg) * np.asarray(shift, dtype=float)
