# Does physics help predict NBA shots when data is scarce?

*Draft proposal, updated December 24, 2026. Ziyad*


**Question.** Do features based on projectile motion improve predictions of whether an NBA shot goes in, and does the benefit depend on how much training data the model has?

**Why it matters.** The best NBA shot models use ball-tracking or player-pose data that the public can't get. Public data gives only where and when a shot was taken. Physics could give a model knowledge that a small dataset can't teach it, which would matter most where data is scarce: a rookie, a player with few attempts from a spot, or a league with little data. My model uses only information known before the shot, not the ball's flight after release.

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

- **Distance carries most of the signal.** Adding shot angle lowers log loss by just 0.0001 to 0.0002, and corner 3s go in more often because they're shorter, not because of where they are.
- **The curve is hard to fit.** Players make 76% at the rim, 45% by 4 feet, then about 40-45% out to 20 feet, a drop too sharp for logistic regression. Adding distance squared helps overall, but that curve turns upward after 21 feet and predicts 48% from 32+ feet, against an actual 31%. Boosting stays within 2 points of the real rate from 0 to 10 feet.
- **Tip-ins break the pattern.** The 17,724 shots logged at 0 feet are 98% tip-ins and putbacks, and they go in 63% of the time, against 84% just past 0 feet.

**Pilot: physics features with little training data.** My first physics feature measures margin for error: how far off the launch speed can be on a shot that still swishes, using the easiest arc from that distance (8-foot release, no air resistance). It covers only 10 to 35 feet, so the pilot does too. Each model trained on random samples of 100 to 50,000 shots, with small samples repeated up to 30 times:

| Training shots | 100 | 300 | 1,000 | 5,000 | 50,000 |
|---|---|---|---|---|---|
| Guess the average | 0.6702 | 0.6664 | 0.6654 | 0.6651 | 0.6650 |
| Logistic: distance | 0.6772 | 0.6653 | 0.6636 | 0.6628 | 0.6626 |
| Logistic: physics | 0.6774 | 0.6653 | 0.6636 | 0.6628 | 0.6626 |
| Boosting | 0.7211 | 0.7295 | 0.7186 | 0.6803 | 0.6631 |
| Boosting, only goes down | 0.6812 | 0.6694 | 0.6659 | 0.6634 | 0.6626 |

**Physics and plain distance tie at every size.** Between 10 and 35 feet the two are nearly interchangeable (correlation −0.999), so the feature tells the model nothing new. Flexible boosting does worse than guessing the average through 5,000 shots and beats it only at 50,000. The small-sample edge over flexible boosting comes from using a simple curve that always decreases, not from physics, so the results don't support the hypothesis in this form.

## Next steps

Physics can only help if it brings information distance doesn't. I plan to test:

1. **Physics that depends on more than distance:** the backboard (bank shots from the wings, none from the corners), release height from the shooter's height, and an "at the hoop" flag for tip-ins.
2. **A physics model of the shooter, not the shot:** estimate each player's typical error in launch speed and angle from their makes and misses, since individual players are where data is truly scarce.
3. **Fairer baselines:** regularized logistic regression for small samples, log distance (which ties physics now), and boosting forced to only go down, which any physics model has to beat.
4. **Sensitivity checks:** release heights of 7 and 9 feet, and higher arcs than the minimum-speed one.

## Measuring success

I'll score models by log loss and Brier score on the 2024-25 season, because accuracy can't separate guessing "miss" every time from guessing the average (both get 52.9%). Physics counts as helping only if it beats the strongest baseline at small sizes by more than the variation between random samples.

## Limitations

- The data has no measured release speed, angle, height or defender distance. Physics features are calculated from location, so they add structure, not new measurements.
- The swish-only physics is conservative: real shots also go in off the rim and backboard.
- Most of what's predictable is near the rim, where this physics model doesn't apply.
