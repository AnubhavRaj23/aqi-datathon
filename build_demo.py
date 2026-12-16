"""Puts the test-year data and the Random Forest's predictions into demo.html. Run: python build_demo.py"""
import json, re
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.pipeline import make_pipeline

F = ["AQI", "AQI_7day_avg", "PM2.5", "PM10", "NO2", "CO", "SO2", "O3", "Month"]
d = pd.read_csv("aqi_prepared.csv", parse_dates=["Date"])
train, test = d[d.Year <= 2018], d[d.Year >= 2019].copy()
# Same Random Forest as crosscheck.py: trained on 2015-2018 only.
model = make_pipeline(SimpleImputer(), RandomForestClassifier(200, max_depth=10, min_samples_leaf=10, random_state=1, n_jobs=-1))
model.fit(train[F], train.Tomorrow_Unhealthy == "Yes")
test["p"] = (model.predict_proba(test[F])[:, 1] * 100).astype(int)

days = pd.date_range("2019-01-01", "2020-07-01")  # last day is only an outcome, never predicted from
aqi = pd.read_csv("city_day.csv", parse_dates=["Date"]).pivot(index="Date", columns="City", values="AQI").reindex(days)
p = test.pivot(index="Date", columns="City", values="p").reindex(days)
after = aqi.shift(-1).stack().reindex(pd.MultiIndex.from_frame(test[["Date", "City"]]))
assert ((after > 200).values == (test.Tomorrow_Unhealthy == "Yes").values).all(), "next-day AQI does not match the label"

pack = lambda s: ",".join("" if pd.isna(v) else str(int(v)) for v in s)
data = json.dumps({c: [pack(aqi[c]), pack(p[c])] for c in p.columns})
html = open("demo.html", encoding="utf-8").read()
html, n = re.subn(r'(<script id="data" type="application/json">).*?(</script>)', lambda m: m[1] + data + m[2], html, flags=re.S)
assert n == 1, "data slot not found in demo.html"
open("demo.html", "w", encoding="utf-8", newline="\n").write(html)
wrong = ((test.p >= 50) != (test.Tomorrow_Unhealthy == "Yes")).sum()
print(f"{len(test)} calls, same-as-today wrong {((test.AQI > 200) != (test.Tomorrow_Unhealthy == 'Yes')).sum()}, model wrong {wrong}")
