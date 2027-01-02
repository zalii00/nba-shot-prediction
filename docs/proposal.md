# Does physics help predict NBA shots when data is scarce?

*Draft proposal, updated January 2, 2027. Ziyad Ali, The Pingry School, Grade 11*


**Question.** Do features based on projectile motion improve predictions of whether an NBA shot goes in, and does the benefit depend on how much training data the model has?

**Why it matters.** The strongest NBA shot models are built on ball-tracking or player-pose data that isn't public. Anyone outside that circle knows just the location and time of each shot. Physics might fill part of that gap by giving a model things it couldn't learn from a small dataset. That would help most when there are few shots to learn from, like a rookie's first season, a spot a player rarely shoots from, or a league that records little data. I only use what is known before the shot goes up, so nothing about the ball's path after release is included. I grew up playing basketball and plan to study data science, and this project lets me do both.

**Hypothesis.** I started by testing whether physics features beat models that learn the shape of the data themselves when training data is scarce. The pilot supports that only against flexible models, and any simple, always-decreasing curve does as well. My revised hypothesis: **physics features that add information beyond distance will beat the strongest simple baselines when training data is scarce**, and the benefit will shrink as data grows.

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

Physics can only help if it brings information distance doesn't.

**Tested: a physics model of the shooter, not the shot** (notebook 05). Each player gets a typical launch-speed error, fit to their 2022-24 shots from 10 to 35 feet, and is scored on their 2024-25 shots. The standard to beat is a player adjustment in log-odds, shrunk toward the league average with its strength chosen on a validation season.

| Past shots by the player | None | 1-99 | 100-299 | 300+ | All |
|---|---|---|---|---|---|
| League curve only | 0.6434 | 0.6473 | 0.6572 | 0.6668 | 0.6626 |
| Raw player adjustment | 0.6434 | 0.6759 | 0.6559 | 0.6665 | 0.6639 |
| Shrunk player adjustment | 0.6434 | **0.6457** | **0.6554** | **0.6662** | **0.6618** |
| Physics shooter, shrunk | 0.6435 | 0.6463 | 0.6559 | **0.6662** | 0.6619 |

Knowing the shooter helps, but only with shrinkage: without it, players with under 100 past shots get worse predictions than ignoring who's shooting. The physics shooter model ties the standard approach for players with 300+ past shots and is slightly worse for players with fewer (95% intervals for the gap stay above zero). So physics doesn't help most where data is scarce, at least in this form. Fit to the league, it does estimate something physical: a typical NBA shooter's launch speed is off by about 1.4%.

**Main next step:** let a player's edge depend on shot type (catch-and-shoot vs. off the dribble, corner vs. above the break), and add an aim-angle error alongside the speed error.

**Also planned:**

1. **Physics that depends on more than distance:** the backboard (bank shots from the wings, none from the corners), release height from the shooter's height, and an "at the hoop" flag for tip-ins.
2. **Fairer baselines:** regularized logistic regression, log distance (which ties physics now) and boosting forced to only go down. With its penalty chosen on a validation season (2023-24), regularized logistic regression reliably beats guessing the average even at 100 shots: a gain of about 0.0015 log loss (95% interval 0.0011 to 0.0019), winning in 80% of samples. Physics ties it.
3. **Sensitivity checks:** higher arcs than the minimum-speed one. Release heights of 7 and 9 feet are already checked and don't change the pilot result.
4. **Players and team matchups** (notebook 06). Each shot's opponent is recovered from the shooter's team and the home/away teams. On all 215,599 test shots, league boosting scores 0.65157 log loss and a shrunk player adjustment scores 0.65046. Letting that player adjustment change by shot type (rim, short 2, mid-range, corner 3, above-break 3), with the type effect shrunk toward the player's overall effect, scores 0.64987. Without shrinkage it scores 0.65831, worse than ignoring the shooter. Team defense carries over from year to year, but after shrinkage it moves opponent FG% by only about 1 point (standard deviation). Defense alone barely changes log loss (0.65148; the 95% interval for the gain includes zero). The combination of shot type and defense is best here, at 0.64975 log loss and 0.22923 Brier, a gain of 0.00071 over the shrunk player baseline. A physics version that lets a tougher defense raise launch-speed error, tested on 10-35 foot shots, ties the physics shooter model (0.66190 against 0.66193) and still trails the shrunk player adjustment (0.66184).

## Measuring success

I'll score models by log loss and Brier score on the 2024-25 season, because accuracy can't separate guessing "miss" every time from guessing the average (both get 52.9%). Physics counts as helping only if it beats the strongest baseline at small sizes by more than the variation between random samples.

## Limitations

- The data has no measured release speed, angle, height or defender distance. Physics features are calculated from location, so they add structure, not new measurements.
- The swish-only physics is conservative: real shots also go in off the rim and backboard.
- Most of what's predictable is near the rim, where this physics model doesn't apply.
