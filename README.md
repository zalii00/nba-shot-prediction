# Does physics help predict NBA shots when data is scarce?

An independent research project by Ziyad Ali (The Pingry School, Grade 11), using 655,448 NBA shots from 2022-23 to 2024-25.

**Question:** do features based on projectile motion improve predictions of whether a shot goes in, especially when a model has only a few hundred shots to learn from?

**Status (January 2027):** data cleaned, baseline and boosting models built, first physics feature tested in a small-sample pilot, a physics model of each shooter compared with the standard player adjustment, and player shot-type effects plus team defense tested. See [`docs/proposal.md`](docs/proposal.md) for the plan.

![Where shots come from, and which spots are worth the most](figures/shot_chart.png)

## Findings so far

- **Distance does most of the work.** Once distance is known, angle and court location add almost nothing. Corner 3s go in more often because they're shorter.
- **The shape is the hard part.** FG% drops from 76% at the rim to 45% by 4 feet, then stays near 40-45% out to 20 feet. Logistic regression can't follow that drop. Gradient boosting can, given enough data.
- **Flexible models need a lot of data.** In the pilot (shots from 10 to 35 feet), gradient boosting does worse than guessing the average even with 5,000 training shots. It only pulls ahead at 50,000.
- **The first physics feature ties plain distance.** It measures how far a shooter's launch speed can be off and still swish. In the 10-35 foot range it's almost perfectly correlated with distance, so it adds no new information yet. Next I'll test physics that depends on more than distance.
- **A physics model of the shooter doesn't beat the standard approach.** Giving each player a launch-speed error ties a simple shrunk player adjustment for players with 300+ past shots, and is slightly worse for players with fewer. Without shrinkage, either kind of player adjustment makes predictions worse for players with under 100 past shots.
- **A data quirk:** tip-ins and putbacks are all logged at the exact center of the hoop, which makes shots at "0 feet" look harder than shots just past it.
- **Shot type helps a little; team defense barely does.** On all distances, a shrunk player adjustment by shot type beats one adjustment per player (0.64987 vs. 0.65046 log loss). Adding shrunk team defense reaches 0.64975. Defense effects are about 1 FG% point, and a physics version that raises launch-speed error against tougher defenses does not help.

| Model (all distances, tested on 2024-25) | Log loss | Brier |
|---|---|---|
| Guess the average FG% | 0.6916 | 0.2492 |
| Logistic regression: distance | 0.6653 | 0.2363 |
| Logistic regression: distance + distance squared | 0.6609 | 0.2342 |
| Gradient boosting: distance | 0.6516 | 0.2301 |
| Boosting + shrunk player | 0.6505 | 0.2295 |
| Boosting + player by shot type + defense | **0.6498** | **0.2292** |

Lower is better for both. Models are trained on 2022-23 and 2023-24 and tested on 2024-25, so every score is on a season the model never saw.

![Log loss vs. number of training shots](figures/pilot_small_samples.png)

## What's here

| Path | Contents |
|---|---|
| [`notebooks/01_load_and_explore.ipynb`](notebooks/01_load_and_explore.ipynb) | Data checks and FG% by distance |
| [`notebooks/02_clean_and_shot_chart.ipynb`](notebooks/02_clean_and_shot_chart.ipynb) | Cleaning decisions and the shot chart |
| [`notebooks/03_baseline_models.ipynb`](notebooks/03_baseline_models.ipynb) | Baselines, logistic regression, boosting and calibration |
| [`notebooks/04_physics_pilot.ipynb`](notebooks/04_physics_pilot.ipynb) | Physics features, a trajectory plot and the small-sample pilot |
| [`notebooks/05_shooter_model.ipynb`](notebooks/05_shooter_model.ipynb) | A physics model of each shooter vs. standard player adjustments |
| [`notebooks/06_players_and_matchups.ipynb`](notebooks/06_players_and_matchups.ipynb) | Player adjustments by shot type, and opponent team defense |
| [`src/`](src/) | Data loading (`shots.py`), physics (`physics.py`), court drawing (`court.py`) and matchup adjustments (`matchups.py`) |
| [`docs/proposal.md`](docs/proposal.md) | Research question, results so far and next steps |
| [`docs/data_dictionary.md`](docs/data_dictionary.md) | What each column means, plus known quirks |
| [`journal.md`](journal.md) | Dated research log |

## Run it yourself

The raw data isn't stored here. Download `NBA_2023_Shots.csv.zip`, `NBA_2024_Shots.csv.zip` and `NBA_2025_Shots.csv.zip` from [DomSamangy/NBA_Shots_04_25](https://github.com/DomSamangy/NBA_Shots_04_25) into `data/raw/`, then:

```bash
bash setup.sh
.venv/bin/jupyter lab
```

Run the notebooks in order. Notebook 02 saves the cleaned data that 03 to 06 use.

## Data and credits

NBA.com shot data, collected by [Dom Samangy](https://github.com/DomSamangy/NBA_Shots_04_25). I used Claude to help write code and draft text; the research questions, decisions and conclusions are mine to defend.
