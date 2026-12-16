# Run, demo, app

## 1. RapidMiner (do this today)
1. Put `aqi_prepared.csv` and `aqi_next_day.rmp` in one folder.
2. AI Studio: File > Import Process > `aqi_next_day.rmp`.
3. Click **Read CSV** and re-select the csv file (full path).
4. Run. You get three performance tables: Logistic Regression, Decision Tree, Random Forest.
5. In each table check the positive class is **Yes**. If it says No, precision and recall describe the wrong class.
6. Slide 6 already has the AI Studio numbers. AI Studio treats **No** as the positive class, so read the **pred. Yes** row and **true Yes** column for precision and recall.

Data preparation (next-day target, 7-day average, month, year) was done in Python. Say so if asked. Missing-value filling, splitting and modelling happen in RapidMiner.

## 2. Mendix app (bonus)
1. New app from the blank template.
2. Non-persistable entity `Reading`: `AQI` (Decimal), `Avg7` (Decimal), `PM25` (Decimal), `Result` (String).
3. Page with a data view on `Reading`: three inputs, a **Predict** button, and a text showing `Result`.
4. Microflow `Predict` (parameter `Reading`): one Decision with the expression below, then Change Object to set `Result`, with refresh in client.

```
($Reading/AQI <= 197.5 and $Reading/PM25 > 84.12 and $Reading/Avg7 > 134.25)
or ($Reading/AQI > 197.5 and $Reading/Avg7 <= 226.65 and $Reading/PM25 > 95.81)
or ($Reading/AQI > 197.5 and $Reading/Avg7 > 226.65)
```
- true: `Warning: tomorrow is likely Poor or worse. Limit outdoor activity.`
- false: `Tomorrow is likely below the Poor level.`

5. The page needs a `Reading` object to show: open it from a microflow that creates one.

Test cases: (300, 280, 180) gives Warning. (80, 90, 35) gives no warning. Delhi, 30 Nov 2019: (175, 193.3, 96.96) gives Warning, and the next day was 257.

## 3. 5-minute demo
- 0:00 Hook: "AQI tells you about air you already breathed. We warn you a day early." (slides 1-2)
- 0:45 Data and method, stress the time-based split (slide 3)
- 1:30 Winter and city patterns (slides 4-5)
- 2:15 Models against the baseline (slide 6)
- 3:00 Drivers and failures (slides 7-8)
- 3:45 Live demo: open `delhi_demo.html` (works offline). "This is Delhi, 30 November 2019, under 200 for four days. Will tomorrow go above 200?" Let a judge answer, show the two predictions, then the real 257. Then type the same three numbers into the Mendix app.
- 4:30 Takeaway (slide 9)

## Likely judge questions
- **Why barely better than the baseline?** Air pollution is very persistent, so the baseline is strong. F1 goes from 0.820 to 0.830, mainly through fewer false alarms.
- **Why a time split?** A random split puts neighbouring days in both train and test and flatters the model.
- **Why is recall important?** A missed bad day is worse than a false alarm. Be upfront: the baseline's recall (82.2%) is slightly above our Random Forest's (81.7%).
- **Why is the app's model different?** A 3-level tree can be written as rules in Mendix. It was built in Python, so its score (F1 0.852) is not comparable with the AI Studio table.
- **Why does AI Studio say positive class No?** It picked the label order itself; we report the Yes class from the confusion matrix.
- **What is PM2.5?** Particles under 2.5 microns that reach deep into the lungs.
