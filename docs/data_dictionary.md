# Data dictionary

**Source:** NBA.com shot data, collected by Dom Samangy: https://github.com/DomSamangy/NBA_Shots_04_25
**Files used:** `NBA_2023_Shots.csv.zip`, `NBA_2024_Shots.csv.zip`, `NBA_2025_Shots.csv.zip`, in `data/raw/`
**Size:** 655,448 regular-season shots, 2022-23 to 2024-25. One row is one shot attempt.

## Columns to use

| Column | Meaning |
|---|---|
| `SHOT_MADE` | True if the shot went in. **This is what the model predicts.** |
| `SEASON_1`, `SEASON_2` | Season, as the year it ends (2025) and as a label (2024-25) |
| `GAME_ID`, `GAME_DATE` | Which game, and when |
| `PLAYER_ID`, `PLAYER_NAME` | Who shot. Use the ID, since names can repeat. |
| `TEAM_ID`, `TEAM_NAME` | The shooter's team |
| `HOME_TEAM`, `AWAY_TEAM` | Team abbreviations |
| `LOC_X`, `LOC_Y` | Shot location in feet. The hoop's center is at (0, 5.25). |
| `SHOT_DISTANCE` | Feet from the hoop, rounded down to a whole number |
| `SHOT_TYPE` | 2PT or 3PT |
| `BASIC_ZONE`, `ZONE_NAME`, `ZONE_ABB`, `ZONE_RANGE` | Named court areas. These repeat the location in words. |
| `QUARTER` | 1 to 4, then 5 and up for overtime |
| `MINS_LEFT`, `SECS_LEFT` | Time left in the quarter |

## Columns to keep out of the model

| Column | Why |
|---|---|
| `EVENT_TYPE` | It says "Made Shot" or "Missed Shot", which is the answer. |
| `ACTION_TYPE` | Shot description, such as "Driving Layup Shot". It is recorded after the shot, so it may leak the result. |

## Columns added by `src/shots.py`

| Column | Meaning |
|---|---|
| `made` | `SHOT_MADE` as 1 or 0 |
| `dist_ft` | Exact distance from the hoop's center, in feet |
| `angle_deg` | 0 is straight on, 90 is level with the hoop, over 90 is behind it |

## Columns added by notebook 02 (in `data/clean/shots.parquet`)

| Column | Meaning |
|---|---|
| `secs_left` | Seconds left in the period |
| `heave` | True for shots from 40 feet or more |
| `buzzer` | True for shots with 2 seconds or less left in the period |
| `overtime` | True for shots in overtime |
| `in_model` | True unless the shot is a heave or a buzzer shot. Models use only these rows. |

## Physics columns (added by `src/physics.py`, used in notebook 04)

Calculated from distance for the easiest (minimum-speed) shot, released 8 ft high with no air resistance. Not measured.

| Column | Meaning |
|---|---|
| `release_angle_deg` | Launch angle above horizontal |
| `release_speed` | Launch speed, in m/s |
| `entry_angle_deg` | Angle the ball comes down at the hoop |
| `window_cm` | How far the ball's center can land from the hoop's center and still swish |
| `speed_margin_pct` | How far the launch speed can be off, in % of the speed, and still swish |
| `log_speed_margin` | Natural log of `speed_margin_pct`; the feature used in the pilot |

## Quirks

- **Position is missing for 2024-25.** The two older files have `POSITION` and `POSITION_GROUP`, with some blanks. The loader drops both.
- **There are a few exact duplicate rows.** All 37 extra copies are missed tip-ins or putbacks, which can happen twice in one second, so they are kept.
- **Very long shots are mostly heaves.** Shots from 40 feet or more go in about 3% of the time (1,617 attempts).

## What the data does not have

Release angle, release speed, release height, ball path, defender distance, or shot clock. Any physics value in this project is calculated or simulated, never measured.
