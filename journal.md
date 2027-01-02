# Research journal

Add an entry each session: what you did, what you found, what confused you, and what comes next.

## Monday, December 21, 2026

**Done**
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

## Tuesday, December 22, 2026

**Done**
- Made three cleaning decisions in notebook 02: left heaves (40+ ft) and buzzer shots (last 2 seconds) out of the models, kept overtime shots, kept duplicate tip-ins
- Saved the clean data: 643,791 shots used in models
- Drew the court and made the shot chart: where shots come from, and points per shot by spot
- Checked whether court location matters beyond distance: by zone, it changes FG% by less than 1 point

**My observations**
- Players avoid long 2s just inside the 3-point line: a shot there is almost as hard as a 3 but worth one point less. Mid-range shots go in 42.15% of the time for 0.84 points per shot, while above-the-break 3s go in 35.94% of the time for 1.08. A long 2 would need to go in about 54% of the time to match that, so players step back behind the line or drive.
- FG% does not fall steadily with distance. Accuracy falls about 22 points within the first several feet, then only about 8 more out to the 3-point line. Distance alone probably separates rim shots from everything else, but does much less among jump shots. Shot type, defender distance and shooter skill likely matter there.

**Papers**

- Using in-game shot trajectories to better understand defensive impact in the NBA (Daly-Grafstein & Bornn, 2019)
  - Data: About 50,000 three-pointers from 2014-15, with SportVU cameras tracking the ball and players 25 times a second. I don't have anything like it: my data has shot location, but no ball path or defender distance.
  - Finding: Tightly contested threes miss more because they land shorter and scatter more, and scoring defenders by shot-make probability is steadier than using opponent 3P%.
  - Connection: Defense changes the ball's path, and my calculated features can't see that. Two shots from the same spot get the same physics values, open or contested.

- Rao-Blackwellizing field goal percentage (Daly-Grafstein & Bornn, 2019)
  - Data: SportVU tracking again, with 47,631 threes from 2014-15 and 49,876 from 2015-16. I have the makes, misses and locations, but not the entry angle, depth or left-right accuracy.
  - Finding: Averaging each shot's make probability, based on its path, predicts a player's future 3P% better than raw 3P%, with the biggest gains in small samples.
  - Connection: The gain comes from measured paths, so it doesn't show that calculated features will work. Mine could still help with little training data by giving the model a useful shape, which is what I'm testing.

**Questions I have**
- Their model uses the ball's path after release. Is that really predicting a shot, or measuring one that has already happened?
- The Rao-Blackwellizing paper compares its 79.6% accuracy with 61% from shot location and defender distance. If that's for threes, guessing "miss" every time would get about 65%, so is accuracy the wrong measure?
- If my physics features are calculated from distance, can they beat a logistic regression that also has distance squared?

**Next**
- Wednesday: start the models. First a baseline that always predicts the average FG%, then logistic regression on distance and angle. Compare log loss and Brier score.

**Hours:** 2

## Wednesday, December 23, 2026: Baseline models

**What I did**
- Split 643,791 shots by season: trained on 2022-23 and 2023-24 (428,192 shots), tested on 2024-25 (215,599).
- Set two baselines, then fit three logistic regressions: distance, distance + angle, and distance + distance squared.
- Checked the calibration of the distance and distance squared models.

**What I found**
- Distance squared scored best, with a log loss of 0.6609, against 0.6653 for distance alone and 0.6916 for guessing the average.
- Adding angle barely helped (0.6652).
- Distance squared was also better calibrated, with an average gap of 3.7 points vs. 5.4.
- Both models guess too low at the rim and too high from about 3 to 6 feet.
- On shots from 32+ feet, distance squared bends back up: it predicts 48%, but only 31% go in.

**Theory, in my own words**
- Sigmoid: It squeezes any score into a number between 0 and 1, so big positive scores land near 1, big negative scores land near 0, and a score of 0 is 50%.
- Coefficient: Each extra foot lowers the log-odds by 0.0449, which cuts the odds of a make by about 4.4%, or about 36% over 10 feet.
- Log loss vs. Brier vs. accuracy: Accuracy only checks which side of 50% a guess falls on, so my two baselines tied at 52.9%, while log loss (0.69 vs. 16.97) and Brier (0.25 vs. 0.47) punished the one that was 100% sure of a miss every time.

**Next**
- Test whether a physics feature that only gets harder with distance beats distance squared on long shots.

**Hours:** 4

## Thursday, December 24, 2026: Gradient boosting and calibration by distance

**What I did**
- Fit gradient boosting on distance, and on distance + angle.
- Compared real and predicted FG% at every foot from 0 to 35 for distance, distance squared and boosting.
- Tried a version of boosting that can only go down with distance, and checked where it loses accuracy.

**What I found**
- Boosting on distance alone is the best so far: 0.6516 log loss, against 0.6609 for distance squared. Angle barely helped again (0.6514).
- Boosting follows the drop near the rim, staying within 2 points of real FG% at every foot from 0 to 10.
- On long shots it goes flat at 29.9% from 31 feet, close to the 29% that go in. Distance squared climbs to 52% at 35 feet.
- Forcing boosting to only go down cost a little (0.6536). Nearly all of it comes from inside the first foot: shots logged at exactly 0 feet go in 63% of the time, but shots just past 0 go in 87%.

**Next**
- Consider an "at the hoop" flag (from location only) for tip-ins and putbacks, for both boosting and the physics model.
- Test whether a physics feature that only gets harder with distance beats distance squared on long shots.

**Hours:** 4 to 5

## Saturday, December 26, 2026: Physics pilot and experiments

**Done**
- Thursday night: built the first physics feature (speed margin for the easiest arc from each distance) and ran a small-sample pilot from 100 to 50,000 training shots, on shots from 10 to 35 feet.
- Updated the proposal with the results, rewrote most of it in my own words, and rewrote the README for professors.
- Today: tested regularized logistic regression with tiny samples, and release heights of 7 and 9 feet.

**What I found**
- The physics feature ties plain distance at every training size. From 10 to 35 feet it's −0.999 correlated with distance, so it adds no new information yet.
- Flexible boosting is worse than guessing the average even at 5,000 shots, and only pulls ahead at 50,000.
- Regularization (`C=0.01`) helps with 100 shots, but the gain is small and `C` was chosen on the test season, so it needs a fairer check.
- Release height changes the margins near the basket but not the result.

**Questions I have**
- Can a model of each shooter's launch error estimate a player's shooting from only a few hundred shots?
- How should I choose `C` fairly: a validation split inside the training seasons?

**Next**
- Finish the proposal (byline), decide whether to make the repo public, and pick 5 to 8 professors by January 3.

**Hours:** 2

## Sunday, December 27, 2026: Shooter model

**Done (with help from Claude, who wrote most of the code and first drafts)**
- Built a physics model of each shooter and compared it with standard player adjustments on 119,912 shots from 2024-25.
- Rechecked regularized logistic regression, with its penalty chosen on 2023-24 instead of the test season.
- Corrected three claims in notebook 05's write-up.

**What I found**
- The shrunk player adjustment was best overall (log loss 0.66184), just ahead of shrunk physics (0.66193) and the league curve (0.66257).
- Physics ties for players with 300+ past shots and is slightly worse for those with 1-299.
- Without shrinkage, players with 1-99 past shots get worse predictions than ignoring the shooter.
- Regularized logistic regression beats guessing the average even at 100 training shots, by about 0.0015.

**What surprised me**
- I thought the physics model would really help where there's less data. Instead, it did slightly worse than the simple player adjustment for players with under 300 past shots, and only tied it for players with more.

**Next**
- Let a player's edge depend on shot type, and add an aim-angle error.
- Pick 5 to 8 professors by January 3.

**Hours:** 3

## Saturday, January 2, 2027: Players and team matchups

**Done**
- Built notebook 06: shot-type player adjustments, team defense, the combination, and a physics defense check.
- Recovered each shot's opponent from the shooter's team and the home/away teams. The data has no opponent column.
- Chose shrinkage on 2023-24, then scored 2024-25. Compared against notebook 05's shrunk player adjustment, re-run on all distances, and against gradient boosting on distance.

**What I found**
- Shrunk shot-type adjustments beat one player adjustment: 0.64987 log loss against 0.65046. Without shrinkage, shot type scores 0.65831.
- Team defense is real and carries over, but small: about 1 point of FG% after shrinkage. Defense alone does not clearly beat the league curve.
- Best model in the notebook: shot type plus defense, 0.64975 log loss and 0.22923 Brier.
- Physics defense on 10-35 foot shots ties the physics shooter model and does not beat the shrunk player adjustment.

**Next**
- Fill in my notes in notebook 06.
- Double-check the team-defense ranking, especially teams that look milder or harsher than I expected.

**Hours:** 4
