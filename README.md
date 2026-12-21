# NBA Shot Prediction

An independent research project asking whether physics-based features help predict NBA shots, especially when training data is limited.

**Status:** data loaded and explored. No models yet.

![Field goal percentage by distance](figures/fg_by_distance.png)

## Setup

The raw data is not stored on GitHub. Download the 2023, 2024 and 2025 zip files from [DomSamangy/NBA_Shots_04_25](https://github.com/DomSamangy/NBA_Shots_04_25) into `data/raw/`, then run:

```bash
bash setup.sh
.venv/bin/jupyter lab notebooks/01_load_and_explore.ipynb
```

## What is here

| Path | Contents |
|---|---|
| `docs/proposal.md` | Research question, hypothesis and method |
| `docs/data_dictionary.md` | What each column means, plus known quirks |
| `notebooks/` | Analysis, numbered in order |
| `src/shots.py` | Loads the data |
| `journal.md` | Dated research log |

## Data

NBA.com shot data, collected by [Dom Samangy](https://github.com/DomSamangy/NBA_Shots_04_25).
