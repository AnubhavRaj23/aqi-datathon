# AQI next-day warning (BMSCE AI Datathon 2026, 18 Dec)

Question: will tomorrow's AQI be above 200, using readings up to today?

## Files
- aqi_next_day.rmp: AI Studio (RapidMiner) process, required track
- aqi_prepared.csv: 24,343 rows; train 2015-2018, test 2019-2020
- city_day.csv: raw data (public copy: github.com/adityarc19/aqi-india)
- crosscheck.py: data preparation and Python cross-check
- AQI_slides_final.pptx: 9 slides (limit 8-10); demo is 5 minutes
- AQI_demo_and_app_guide.md: demo script, app steps, judge questions
- mendix/: Mendix 11.17.1 app (edit in Studio Pro, not by hand)

## Results (AI Studio, unhealthy = Yes class)
| Model | Accuracy | F1 |
|---|---|---|
| Baseline: tomorrow = today (Python) | 93.5% | 0.820 |
| Logistic Regression | 94.1% | 0.829 |
| Decision Tree | 93.7% | 0.817 |
| Random Forest (pick) | 94.0% | 0.830 |

## Rules
- Never change a reported number unless it was re-run; keep its source (AI Studio or Python) stated.
- The model is only slightly better than the baseline. Do not overstate it.
- The app uses a 3-level tree built in Python, not the Random Forest.
- The team must be able to explain every change.
