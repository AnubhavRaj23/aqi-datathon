import pandas as pd, numpy as np, json
from sklearn.impute import SimpleImputer
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import *
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
d=pd.read_csv("city_day.csv",parse_dates=["Date"]).sort_values(["City","Date"])
g=d.groupby("City")
nxt=g.AQI.shift(-1); gap=(g.Date.shift(-1)-d.Date).dt.days
d["AQI_7day_avg"]=g.rolling(7,min_periods=3,on="Date").AQI.mean().values.round(1)
d["Month"]=d.Date.dt.month; d["Year"]=d.Date.dt.year
d["Tomorrow_AQI"]=nxt
d=d[(gap==1)&d.AQI.notna()&d.Tomorrow_AQI.notna()].copy()
d["Tomorrow_Unhealthy"]=np.where(d.Tomorrow_AQI>200,"Yes","No")
F=["AQI","AQI_7day_avg","PM2.5","PM10","NO2","CO","SO2","O3","Month"]
d[["City","Date","Year"]+F+["Tomorrow_Unhealthy"]].to_csv("aqi_prepared.csv",index=False)
tr,te=d[d.Year<=2018],d[d.Year>=2019]
y,yt=tr.Tomorrow_Unhealthy=="Yes",te.Tomorrow_Unhealthy=="Yes"
M={"Logistic Regression":make_pipeline(SimpleImputer(),StandardScaler(),LogisticRegression(max_iter=2000)),
"Decision Tree":make_pipeline(SimpleImputer(),DecisionTreeClassifier(max_depth=6,min_samples_leaf=50,random_state=1)),
"Random Forest":make_pipeline(SimpleImputer(),RandomForestClassifier(200,max_depth=10,min_samples_leaf=10,random_state=1,n_jobs=-1))}
def sc(p): return dict(accuracy=accuracy_score(yt,p),precision=precision_score(yt,p),recall=recall_score(yt,p),f1=f1_score(yt,p))
R={"Baseline: tomorrow = today":sc(te.AQI>200)}
for n,m in M.items():
    m.fit(tr[F],y); R[n]=sc(m.predict(te[F])); R[n]["auc"]=roc_auc_score(yt,m.predict_proba(te[F])[:,1])
    R[n]["cm"]=confusion_matrix(yt,m.predict(te[F])).tolist()
rf=M["Random Forest"]; imp=pd.Series(rf[-1].feature_importances_,F).sort_values()
# onset days: today fine, tomorrow unhealthy
ons=(te.AQI<=200)
extra=dict(n=len(d),train=len(tr),test=len(te),cities=d.City.nunique(),rate_train=y.mean(),rate_test=yt.mean(),
 onset_total=int((ons&yt).sum()),onset_caught=int((rf.predict(te[F])&ons&yt).sum()))
print(pd.DataFrame(R).T.drop(columns="cm")); print(R["Random Forest"]["cm"]); print(imp); print(extra)
json.dump(dict(R=R,extra=extra,imp=imp.to_dict()),open("results.json","w"),indent=1)
def save(n): plt.tight_layout(); plt.savefig(n,dpi=200); plt.close()
plt.rcParams.update({"font.size":12,"axes.spines.top":False,"axes.spines.right":False})
m=d.groupby("Month").AQI.mean(); plt.figure(figsize=(8,4)); plt.bar(m.index,m,color="#2f6f8f"); plt.xticks(range(1,13),"JFMAMJJASOND"); plt.ylabel("Average AQI"); save("month.png")
c=d.groupby("City").Tomorrow_AQI.agg(["mean","count"]).query("count>=300")["mean"].sort_values()
plt.figure(figsize=(8,4.5)); s=pd.concat([c.head(5),c.tail(5)]); plt.barh(s.index,s,color=["#3a8f5c"]*5+["#b5452f"]*5); plt.xlabel("Average AQI"); save("city.png")
plt.figure(figsize=(8,4.2)); plt.barh(imp.index,imp,color="#2f6f8f"); plt.xlabel("Importance"); save("imp.png")
print(m.round(), s.round(), d.groupby("City").AQI.mean().get("Bengaluru"))
