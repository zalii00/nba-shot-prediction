# Research journal

Add an entry each session: what you did, what you found, what confused you, and what comes next.

## Monday, December 21, 2026

**Done (with help from Claude)**
- Set up the project folder and Python environment, and published the repo to GitHub (private)
- Loaded three seasons: 655,448 shots
- Wrote the data dictionary and a draft proposal
- Plotted field goal percentage against distance
- Fit a logistic regression on distance alone and checked where it fits badly
- Checked the 22-foot bump and the 2024-25 dip

**My observations**
- FG% falls from 76% at the rim to 45% at 4 feet, then stays around 40-45% out to 20 feet. The same 159 players show the same flat pattern, so it is not just better shooters taking longer 2s.
- A logistic regression on distance alone misses by up to 14 points near the rim, because one smooth curve cannot make that sharp bend.
- A 25-foot 3 is worth about 1.08 points per shot, compared with about 0.89 for a 10-foot 2.
- Most of the 2024-25 dip came from where shots were taken, not from worse shooting at the same distances.

**Questions I have**
- How much of the flat stretch from 4 to 20 feet comes from defense? This data has no defender distance.
- Why do 2s from 22 feet go in more often than 2s from 21 feet? Is that real or noise?
- Should the main test really leave out shots under 10 feet, where the distance-only model fits worst?

**Next**
- Tuesday: clean the data, make a court shot chart, skim three papers

**Hours:** 4
