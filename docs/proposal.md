# Does physics help predict NBA shots when data is scarce?

*Draft proposal, updated December 24, 2026. Ziyad*

> **Note to self:** this version was updated with Claude's help to add this week's results. Rewrite it in my own words before sending it to anyone.

**Question.** Do features based on projectile motion improve predictions of whether an NBA shot goes in, and does the benefit depend on how much training data the model has?

**Why it matters.** Models that predict NBA shots already exist, and the best ones use ball-tracking or player-pose data that the public can't get. Public data gives only where and when a shot was taken. Physics could give a model knowledge that a small dataset can't teach it, which would matter most where data is scarce: a rookie, a player with few attempts from a spot, or a league with little data. My model predicts from information known before the shot, unlike tracking models that use the ball's flight after release.

**Hypothesis.** With a few hundred training shots, physics features will beat models that have to learn the shape of the data themselves. With tens of thousands of shots, the benefit will disappear.

**Data.** 655,448 NBA regular-season shots from 2022-23 to 2024-25 (NBA.com data collected by Dom Samangy). The models use 643,791 of them: heaves from 40+ feet and shots in the last 2 seconds of a period are left out, because the clock forces them. Train on 2022-23 and 2023-24, test on 2024-25.

## Results so far

**All distances** (428,192 training shots, scored on 215,599 test shots):

| Model | Log loss | Brier |
|---|---|---|
| Guess the average FG% | 0.6916 | 0.2492 |
| Logistic regression: distance | 0.6653 | 0.2363 |
| Logistic regression: distance + distance squared | 0.6609 | 0.2342 |
| Gradient boosting: distance | **0.6516** | **0.2301** |
| Gradient boosting: distance, forced to only go down | 0.6536 | 0.2308 |

What I learned:

- **Distance does most of the work.** Shot angle improves log loss by only 0.0001 to 0.0002. Once distance is known, court location barely matters: corner 3s go in more often because they're shorter.
- **The hard part is the shape.** FG% falls from 76% at the rim to 45% by 4 feet, then stays near 40-45% out to 20 feet. Logistic regression can't bend that sharply. Distance squared fits better overall but bends back up past 21 feet, predicting 48% from 32+ feet where 31% go in. Boosting follows the real curve within 2 points from 0 to 10 feet.
- **A data quirk:** all 17,724 shots logged at exactly 0 feet sit at the hoop's coordinates, and 98% are tip-ins and putbacks. They go in 63% of the time, against 84% for shots just past 0 feet, mostly drives and dunks. Any model that only gets harder with distance misses this.

**Pilot: physics features with little training data.** My first physics feature is how far a shooter's launch speed can be off and still swish, for the easiest arc from that distance (release at 8 feet, no air resistance). The feature only describes shots from 10 to 35 feet, so the pilot uses those. I trained each model on random samples of 100 to 50,000 shots, repeating small samples up to 30 times:

| Training shots | 100 | 300 | 1,000 | 5,000 | 50,000 |
|---|---|---|---|---|---|
| Guess the average | 0.6702 | 0.6664 | 0.6654 | 0.6651 | 0.6650 |
| Logistic: distance | 0.6772 | 0.6653 | 0.6636 | 0.6628 | 0.6626 |
| Logistic: physics | 0.6774 | 0.6653 | 0.6636 | 0.6628 | 0.6626 |
| Boosting | 0.7211 | 0.7295 | 0.7186 | 0.6803 | 0.6631 |
| Boosting, only goes down | 0.6812 | 0.6694 | 0.6659 | 0.6634 | 0.6626 |

**The physics feature ties plain distance at every size.** In this range it's almost perfectly correlated with distance (−0.999), so it adds no new information. Flexible boosting is worse than guessing the average even at 5,000 shots, and only pulls ahead at 50,000. So far, the small-sample advantage comes from any simple, always-decreasing curve, not from physics in particular. The hypothesis isn't supported in this form.

## Next steps

Physics can only help if it brings information distance doesn't. I plan to test:

1. **Physics that depends on more than distance:** the backboard (bank shots from the wings, none from the corners), release height from the shooter's height, and an "at the hoop" flag for tip-ins.
2. **A physics model of the shooter, not the shot:** estimate each player's typical error in launch speed and angle from their makes and misses. That's where data is truly scarce, such as rookies or players with few attempts from a spot.
3. **Fairer baselines:** regularized logistic regression for small samples, log distance (which ties physics now), and boosting forced to only go down, which any physics model has to beat.
4. **Sensitivity checks:** release heights of 7 and 9 feet, and higher arcs than the minimum-speed one.

## Measuring success

Log loss and Brier score on the 2024-25 season, which judge the predicted probabilities, not just yes/no calls. Accuracy misleads here: guessing "miss" for every shot gets the same 52.9% accuracy as guessing the average, with far worse log loss. A physics model helps only if it beats the strongest baseline at small sizes by more than the variation between random samples.

## Limitations

- The data has no measured release speed, angle, height or defender distance. Physics features are calculated from location, so they add structure, not new measurements.
- The swish-only physics is conservative: real shots also go in off the rim and backboard.
- Most of what's predictable is near the rim, where this physics model doesn't apply.
