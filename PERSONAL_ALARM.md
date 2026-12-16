# One forecast. Everyone's own alarm.

**The idea in one breath:** normal air apps give everyone the same warning. Our model forecasts the *chance* that tomorrow's AQI goes above 200, and each person decides how sure it must be before it rings. An asthma patient can be warned at 9%, a school at 25%, an office worker at 50%.

## What is here

| File | What it is |
|---|---|
| `air_alarm.html` | The app. Open it in Chrome or Edge and press F11. Works offline. The real Random Forest (200 trees) runs inside the page. |
| `aqi_personal_alarm.rmp` | The AI Studio version. **Run this before presenting.** |
| `AQI_slides_personal_alarm.pptx` | 10 slides with speaker notes. The original deck is unchanged. |
| `demo.html` | The "Beat the model" game, a fun opener if there is time. |
| `build_alarm.py` | Rebuilds the app's model and data from the CSV files. |

## Results (Python, test years 2019 and 2020)

A *sudden bad day* is fine today (AQI 200 or less) and above 200 tomorrow. There were 359. "Same as today" misses all of them.

| Who | Needless alarms accepted per bad day avoided | Rings at | Sudden bad days caught | Needless alarms | Lowering the AQI limit instead* |
|---|---|---|---|---|---|
| Office worker | 1 | 50% | 114 (32%) | 38, 1 in 235 fine days | 37 |
| School | 3 | 25% | 241 (67%) | 181, 1 in 49 | 136 |
| Asthma patient | 10 | 9% | 318 (89%) | 669, 1 in 13 | 259 |

\* With the same number of needless alarms. Allowing for chance, the forecast catches 12 to 35 percentage points more.

**Cities it has never seen.** Eight cities have no data before 2019, so the model never trained on them. On their 1,994 test days it makes 64 wrong calls against 94 for "same as today".

## Do this first: run AI Studio

1. Open `aqi_personal_alarm.rmp`. It expects the CSV at `D:\anime\AQI_datathon_project\aqi_prepared.csv`, like the old process.
2. Press Run. You should get 7 results:
   - **1 to 3:** Logistic Regression, Decision Tree and Random Forest with PM2.5 included. Logistic Regression should show 1679 and 238 in its top row. These are the corrected scores for slide 5.
   - **4 to 6:** office, school and asthma alarms. In the "pred. Yes" row, "true Yes" is sudden bad days caught and "true No" is needless alarms.
   - **7:** the school alarm in the 8 never-seen cities (Python: 25 of 47 caught, 24 needless).
3. AI Studio builds its forest differently, so expect numbers near the Python ones, not identical. Report each with its source.

This process was checked against RapidMiner's published source code but has **not been run in AI Studio yet**. If results 4 to 7 fail, the app and slides still stand on the Python numbers.

## The 5 minutes

- **0:00 Hook.** "Yesterday's air was fine. Today's is fine. Should a child with asthma play outside tomorrow? Your air app gives them the same answer as it gives me."
- **0:30** Problem, data, winter (slides 2 to 4).
- **1:20** Models (slide 5). "Our Python check showed that AI Studio had dropped PM2.5."
- **1:50** The weak spot that gave us the idea (slide 7).
- **2:15 Open `air_alarm.html`.** It starts on Delhi, 24 January 2020. "AQI 155. The chance is 32%. The office stays quiet. The school and the asthma patient are warned. The next day was 251."
- **2:50** Click **Asthma patient** and move the slider. "You decide. Watch what it catches, and what it costs."
- **3:20** Ask a judge for a city and a day, or press **Show a random sudden bad day**. Choose "Type your own" to use today's real readings.
- **3:50** Choose Guwahati, 21 February 2019. "The model has never seen this city. AQI 105, chance 11%. Only the asthma patient is warned. The next day was 293."
- **4:20** Limits and takeaway (slide 10). "A forecast is not a warning until someone decides how sure is sure enough. We give that decision to the person breathing the air."

## Questions judges may ask

- **Why not just lower the AQI limit to 150?** We tested that. With the same number of needless alarms it catches 259 sudden bad days where the forecast catches 318, and 136 where it catches 241.
- **Where does 1 / (1 + N) come from?** If one missed bad day is as bad as N needless alarms, ringing is worth it once the chance passes 1 / (1 + N). Weather services use the same reasoning; it is called the cost-loss model.
- **Did you tune this on the test data?** No. The levels come from that formula, and the model learned only from 2015 to 2018.
- **Are the percentages right?** Close. On days that are fine today, when it says about 24% it happens 28% of the time; when it says about 60%, 70%. At the low end it is slightly high: says 14%, happens 10%.
- **Is 10 right for asthma?** It is an example. The user sets it. This is not medical advice.
- **Is it running live?** Yes. The forest runs in the page. It gives the same chance as Python on all 11,302 test days.
- **What if I type my own city?** It uses AQI, the 7-day average and PM2.5, and fills the other pollutants with averages, so it is a little less accurate: 574 wrong calls instead of 540. Use Indian (CPCB) AQI, not the US scale.
- **Is the idea new?** The formula is known in weather forecasting. We applied it so that each person sets their own air alarm.

## Optional: add it to the Mendix app

In Studio Pro. Not built yet, so test it before the event.

1. Add `Accept` (Integer, default 1) to `Reading`, and an input for it on the page: "Needless alarms I would accept".
2. In the `Predict` microflow, before the Decision, add **Create Variable** `Chance` (Decimal):

```
if $Reading/AQI <= 197.5 then
  (if $Reading/PM25 <= 84.12 then (if $Reading/AQI <= 149.5 then 0.017 else 0.139)
   else (if $Reading/Avg7 <= 134.25 then 0.277 else 0.638))
else
  (if $Reading/Avg7 <= 226.65 then (if $Reading/PM25 <= 95.81 then 0.446 else 0.808)
   else (if $Reading/AQI <= 285.5 then 0.820 else 0.983))
```

3. Change the Decision to `$Chance >= 1 div (1 + $Reading/Accept)`.

With `Accept` = 1 the app behaves exactly as it does now. This small tree is weaker than the forest: it catches 140, 178 and 293 sudden bad days at 1, 3 and 10, with 77, 138 and 832 needless alarms.
