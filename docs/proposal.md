# Does physics help predict NBA shots when data is scarce?

*Draft proposal, December 21, 2026. Ziyad*

**Question.** Do features based on projectile motion improve shot predictions, and does the benefit depend on how much training data the model has?

**Why it matters.** Models that predict NBA shots already exist, and some use ball-tracking data that the public cannot get. Public data gives only the location and situation of a shot. Physics could add knowledge that a small dataset cannot teach a model, which would matter most for players or leagues with few recorded shots.

**Hypothesis.** With a few hundred training shots, physics features will improve predictions. With 50,000, the benefit will vanish, because the model can learn the same pattern from the data.

**Data.** 655,448 NBA regular-season shots from 2022-23 to 2024-25. The main test uses the roughly 360,000 shots from 10 to 35 feet, since projectile motion does not describe layups and dunks well.

**Method.** Train on 2022-23 and 2023-24, and test on 2024-25. Compare four models at 300, 1,000, 5,000 and 50,000 training shots, repeating each with many random samples:

1. Baseline: predict the average field goal percentage every time
2. Logistic regression on distance and angle
3. Gradient boosting on distance and angle
4. Logistic regression with physics features added, such as how much release-angle error a shot can survive from that distance

**Measuring success.** The main measures are log loss and Brier score, which judge the predicted probabilities. Physics helps if model 4 beats both models 2 and 3 at small sizes by more than the variation between random samples. If it does not, that is also a result.

**Main limitation.** The data has no measured release angle or speed, so the physics features are calculated from location. They add structure, not new information. The NBA average also stays near 40-45% from 4 to 20 feet, which suggests that defense and shot selection matter as well as distance.
