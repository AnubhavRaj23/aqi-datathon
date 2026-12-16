"""Puts the trained Random Forest and the 2019-2020 test days into air_alarm.html. Run: python build_alarm.py"""
import json, re
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer

F = ["AQI", "AQI_7day_avg", "PM2.5", "PM10", "NO2", "CO", "SO2", "O3", "Month"]
d = pd.read_csv("aqi_prepared.csv", parse_dates=["Date"])
train, test = d[d.Year <= 2018], d[d.Year >= 2019].copy()
# Same Random Forest as crosscheck.py: trained on 2015-2018 only, city name not used.
fill = SimpleImputer().fit(train[F])
forest = RandomForestClassifier(200, max_depth=10, min_samples_leaf=10, random_state=1, n_jobs=-1)
forest.fit(fill.transform(train[F]), train.Tomorrow_Unhealthy == "Yes")

# Each tree is written root first, left branch before right: a digit is the input a split uses, "x" is a leaf.
kinds, numbers = [], []
def write(tree, i):
    if tree.children_left[i] < 0:
        kinds.append("x"); share = tree.value[i][0]; numbers.append("%.6g" % (share[1] / share.sum()))
    else:
        kinds.append(str(tree.feature[i])); numbers.append(repr(float(tree.threshold[i])))
        write(tree, tree.children_left[i]); write(tree, tree.children_right[i])
for e in forest.estimators_:
    write(e.tree_, 0)

aqi = pd.read_csv("city_day.csv", parse_dates=["Date"]).set_index(["City", "Date"]).AQI
test["next"] = [aqi[c, t + pd.Timedelta(days=1)] for c, t in zip(test.City, test.Date)]
assert ((test.next > 200) == (test.Tomorrow_Unhealthy == "Yes")).all(), "next-day AQI does not match the label"
test["day"] = (test.Date - pd.Timestamp("2019-01-01")).dt.days
pack = lambda s: ",".join("" if pd.isna(v) else repr(float(v)).removesuffix(".0") for v in s)
seen = set(train.City)
data = dict(fill=[float(v) for v in fill.statistics_], kinds="".join(kinds), numbers=",".join(numbers),
            cities=[dict(name=c, seen=c in seen, day=pack(g.day), next=pack(g.next), x=[pack(g[f]) for f in F]) for c, g in test.groupby("City")])

html = open("air_alarm.html", encoding="utf-8").read()
html, n = re.subn(r'(<script id="data" type="application/json">).*?(</script>)', lambda m: m[1] + json.dumps(data) + m[2], html, flags=re.S)
assert n == 1, "data slot not found in air_alarm.html"
open("air_alarm.html", "w", encoding="utf-8", newline="\n").write(html)

p, fine, bad = forest.predict_proba(fill.transform(test[F]))[:, 1], (test.AQI <= 200).values, (test.next > 200).values
for who, accept in (("Office", 1), ("School", 3), ("Asthma", 10)):
    ring = p >= 1 / (1 + accept)
    print(f"{who}: caught {(fine & bad & ring).sum()} of {(fine & bad).sum()} sudden bad days, {(fine & ~bad & ring).sum()} needless alarms on {(fine & ~bad).sum()} fine days")
