# Does physics help predict NBA shots when data is scarce?

*Draft proposal, December 21, 2026. Ziyad*

**Question.** Do features based on projectile motion improve shot predictions, and does the benefit depend on how much training data the model has?

**Why it matters.** Models that predict NBA shots already exist, and some use ball-tracking data that the public cannot get. Public data gives only the location and situation of a shot. Physics could add knowledge that a small dataset cannot teach a model, which would matter most for players or leagues with few recorded shots.

**Hypothesis.** With a few hundred training shots, physics features will improve predictions. With 50,000, the benefit will vanish, because the model can learn the same pattern from the data.

**Data.** 655,448 NBA regular-season shots from 2022-23 to 2024-25. The main test uses the roughly 360,000 shots from 10 to 35 feet, since projectile motion does not describe layups and dunks well.

**Early findings.** Field goal percentage falls from 76% at the rim to 45% at 4 feet, then stays around 40-45% out to 20 feet. The same pattern holds within the 159 players who took at least 50 shots in each range, so it is not only better shooters taking longer shots. A logistic regression on distance alone misses by up to 14 points near the rim but by only 1 to 3 points from 25 to 30 feet. This supports limiting the main test to longer shots, but it also shows that distance alone leaves a lot unexplained.

**Method.** Train on 2022-23 and 2023-24, and test on 2024-25. Compare four models at 300, 1,000, 5,000 and 50,000 training shots, repeating each with many random samples:

1. Baseline: predict the average field goal percentage every time
2. Logistic regression on distance and angle
3. Gradient boosting on distance and angle
4. Logistic regression with physics features added, such as how much release-angle error a shot can survive from that distance

**Measuring success.** The main measures are log loss and Brier score, which judge the predicted probabilities. Physics helps if model 4 beats both models 2 and 3 at small sizes by more than the variation between random samples. If it does not, that is also a result.

**Main limitations.** The data has no measured release angle or speed, so the physics features are calculated from location. They add structure, not new information. There is also no defender distance, and the flat stretch from 4 to 20 feet suggests that defense and shot selection matter as well as distance. Finally, the test season differs a little from the training seasons: overall FG% fell from 47.4% to 46.7%, mostly because players took more long shots.
