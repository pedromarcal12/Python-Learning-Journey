# Predicting Coffee Quality with Machine Learning

Can you predict how a coffee will score from where and how it was grown?

This project uses about 1,300 professionally graded coffees to find out. It compares three models, checks them with cross-validation, and presents the results in a Power BI report.

![Dashboard](images/dashboard.png)

> **Status:** first version. The Power BI report and model improvements are still in progress.

---

## Summary

- **Question:** how much of a coffee's total cup score can be predicted from its origin, variety, processing method, altitude and grading data?
- **Best model:** a random forest, with an average error of **1.58 points** (5-fold cross-validation), compared with **1.83 points** for a baseline that always guesses the average. That is roughly a 14% reduction in error.
- **Takeaway:** origin and processing carry real information about quality, but they explain only part of it. Most of what makes a coffee score well (the farm, the harvest, the roast, the tasting itself) is not in this dataset.

## Results

Cross-validated results (5 folds, shuffled). Lower MAE is better.

| Model | MAE (points) | Spread across folds |
|---|---|---|
| Baseline (always predicts the average) | 1.83 | ± 0.11 |
| Linear regression | 1.78 | ± 0.28 |
| **Random forest** | **1.58** | ± 0.08 |

Results on a single 80/20 train/test split, for reference:

| Model | MAE | R² |
|---|---|---|
| Baseline | 1.85 | 0.00 |
| Linear regression | 1.71 | 0.17 |
| Random forest | 1.57 | 0.27 |

**How to read this:** MAE is the average number of points the prediction is off by. R² shows how much of the variation in scores the model explains (0 = no better than guessing the average). The random forest explains roughly a quarter of the variation. The improvement over the baseline is much larger than the fold-to-fold variation, so it is a real effect and not luck. Linear regression's advantage over the baseline is smaller than its own spread, so I do not claim it beats the baseline.

## Data

- **Source:** Coffee Quality Database, based on ratings from the Coffee Quality Institute. [add the link where you downloaded it]
- **Size:** 1,339 coffees and 44 columns before cleaning.
- **Target:** `total_cup_points`, the overall quality score.

### Features used

`species`, `country_of_origin`, `variety`, `processing_method`, `color`, `altitude_mean_meters`, `harvest_year`, `moisture`, `category_one_defects`, `category_two_defects`, `quakers`

These are all known before the coffee is tasted.

### Columns deliberately left out

| Columns | Why |
|---|---|
| `aroma`, `flavor`, `aftertaste`, `acidity`, `body`, `balance`, `uniformity`, `clean_cup`, `sweetness`, `cupper_points` | They add up to the total score. Using them would leak the answer and make the model look far better than it is (data leakage). |
| Owner, farm, mill, company, producer, lot and ICO numbers | Identifiers and names, not properties of the coffee. Many are unique per row, so a model would memorise them. |
| Certification, grading date, expiration, bag columns | Administrative information. |
| `altitude`, `altitude_low_meters`, `altitude_high_meters` | Already covered by `altitude_mean_meters`. |
| `region` | Too many distinct values for a first model. |

## Method

1. **Cleaning**
   - Standardised column names.
   - Removed rows with a total score of 0 (data entry errors).
   - Treated altitudes above 5,000 m as typos and set them to missing.
   - Extracted a numeric harvest year from text.
2. **Preprocessing** (inside a scikit-learn pipeline, so nothing is learned from the test data)
   - Missing numbers filled with the median.
   - Missing categories labelled "missing".
   - Categories converted to 0/1 columns (one-hot encoding).
3. **Models:** a baseline that predicts the mean, linear regression, and a random forest (300 trees).
4. **Evaluation:** a held-out 20% test set, plus 5-fold cross-validation with shuffling.

### A note on method

My first cross-validation run gave misleading results: all three models scored about the same, with huge swings between folds. The cause was that the file is ordered by score, and the folds were cut without shuffling, so each fold held a very different slice of the data. Adding shuffling fixed it, and the model ranking became stable. The cross-validated numbers above are the ones I trust.

## Dashboard

A Power BI report presents the results (model comparison, actual vs predicted scores, and error breakdowns). The file is in the repo: `coffee-quality-dashboard.pbix`. The screenshot at the top of this README shows the current version.

## Limitations

- Small dataset (about 1,300 coffees), with several features partly missing.
- The model has no information about farming practice, roast, harvest conditions or the tasting itself.
- Many countries and varieties have only a few examples, so results for those groups are noisy.
- Feature importance shows what the model relies on, not what causes quality.

## Next steps

- Error analysis: look at where the model misses by the largest margin and why.
- Try other models (gradient boosting) and tune the random forest.
- Add the `region` information in a grouped form.
- Finish the multi-page Power BI report.

## Project structure

```
├── data/                          # raw dataset (CSV)
├── notebooks/                     # analysis and modelling notebook
├── outputs/                       # CSVs exported for Power BI
├── images/                        # charts and dashboard screenshots
├── coffee-quality-dashboard.pbix  # Power BI report
├── requirements.txt
└── README.md
```

## How to run

```bash
git clone https://github.com/[your-username]/[your-repo].git
cd [your-repo]
pip install -r requirements.txt
jupyter notebook
```

Open the notebook in `notebooks/` and run all cells from the top. Place the dataset CSV in `data/` first.

**Built with:** Python, pandas, scikit-learn, matplotlib, Power BI.

## About

I'm a computer science graduate with a background in coffee, looking for a junior data analyst role in Dublin. Feedback is welcome, and you can reach me on [LinkedIn link].
