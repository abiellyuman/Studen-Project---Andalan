"""Run from aviation/. All times are minutes relative to schedule unless specified."""
import hashlib
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import roc_auc_score
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import confusion_matrix, average_precision_score
from threadpoolctl import threadpool_limits

source = Path('flights.csv.gz')
assert hashlib.sha256(source.read_bytes()).hexdigest() == 'd88ff2060364df77d6b356be67b76f9137d3cab043cb80aadfa7074c423e057c'
raw = pd.read_csv(source)
assert len(raw)==336776 and not raw.duplicated().any()
dates = pd.to_datetime(raw[['year','month','day']])
assert dates.dt.year.eq(2013).all()
d = raw.dropna(subset=['dep_delay','arr_delay']).copy()
assert len(d)==327346 and d.distance.gt(0).all()
assert d.hour.between(0,23).all() and d.minute.between(0,59).all()
assert (d.hour*100+d.minute==d.sched_dep_time).all()
assert set(d.origin)=={'JFK','EWR','LGA'}
d['late'] = (d.arr_delay>=15).astype(int)
d['weekday'] = dates.dt.dayofweek
features = ['dep_delay','distance','hour','weekday','origin']
assert not d[features].isna().any().any()
X = pd.get_dummies(d[features],columns=['origin'],dtype=int)
train = d.month<=7
valid = d.month.between(8,9)
test = d.month>=10
model = HistGradientBoostingClassifier(max_leaf_nodes=15,max_iter=100,min_samples_leaf=100,
                                       early_stopping=False,random_state=42)
with threadpool_limits(limits=2):
    model.fit(X[train],d.late[train])
    d['risk'] = model.predict_proba(X)[:,1]

# Identical predictors and split. Fit scaling only on the training period.
logit = make_pipeline(StandardScaler(), LogisticRegression(C=1, max_iter=1000, tol=1e-8))
with threadpool_limits(limits=2):
    logit.fit(X[train], d.late[train])
    d['logit'] = logit.predict_proba(X)[:, 1]
assert logit[-1].n_iter_[0] < 1000
pd.DataFrame(dict(mean=logit[0].mean_, scale=logit[0].scale_,
                  coefficient=logit[-1].coef_[0]), index=X.columns).to_csv('coefficients.csv')
print('Intercept', logit[-1].intercept_)

# Select highest recall within a planning budget of 20 reviews per 100 flights.
def evaluate(frame,pred):
    tn,fp,fn,tp = confusion_matrix(frame.late,pred,labels=[0,1]).ravel()
    return dict(n=len(frame),tn=tn,fp=fp,fn=fn,tp=tp,load=(tp+fp)/len(frame),
                precision=tp/max(1,tp+fp),recall=tp/(tp+fn),f1=2*tp/(2*tp+fp+fn))

v = d[valid]
rows=[]
for col,grid in [('logit',np.arange(1,101)/100),('risk',np.arange(1,101)/100),('dep_delay',range(-10,61))]:
    for t in grid:
        rows.append(dict(score=col,threshold=t,**evaluate(v,v[col]>=t)))
grid=pd.DataFrame(rows)
grid.to_csv('validation.csv',index=False)
def select(col):
    return grid[(grid.score==col)&(grid.load<=.20)].sort_values(['recall','precision'],ascending=False).iloc[0].threshold
rules={'Standard':('dep_delay',15),'Tuned':('dep_delay',select('dep_delay')),'Model':('risk',select('risk')),'Logistic':('logit',select('logit'))}
print(rules)
results=[]
for period,mask in [('Train',train),('Validation',valid),('Test',test),('Oct',d.month==10),('Nov',d.month==11),('Dec',d.month==12)]:
    a=d[mask]
    for name,(col,t) in rules.items():
        results.append(dict(period=period,rule=name,threshold=t,auc=roc_auc_score(a.late,a[col]),ap=average_precision_score(a.late,a[col]),**evaluate(a,a[col]>=t)))
scores=pd.DataFrame(results)
scores.to_csv('scores.csv',index=False)
print(scores.round(4).to_string(index=False))
a=d[test].copy()
a['date']=dates.loc[a.index]
for name,(col,t) in rules.items():
    a[name]=(a[col]>=t).astype(int)
    a[name+'Hits']=a[name]*a.late
a[['date','carrier','flight','origin','dest',*features[:-1],'arr_delay','late','risk','logit',*rules]].to_csv('predictions.csv.gz',index=False,compression={'method':'gzip','mtime':0})
daily=a.groupby('date')[['late','Model','ModelHits','Tuned','TunedHits','Logistic','LogisticHits']].sum()
daily['n']=a.groupby('date').size()
daily.to_csv('daily.csv')
rng=np.random.default_rng(42)
b=daily.values[rng.integers(len(daily),size=(3000,len(daily)))].sum(axis=1)
print('recall difference CI',np.quantile((b[:,2]-b[:,4])/b[:,0],[.025,.975]))
print('days over', (daily.Model>.2*daily.n).sum(),daily.Model.max())
s=d[train].copy()
s['band']=pd.cut(s.dep_delay,[-np.inf,0,15,30,60,np.inf],right=False,labels=['Early','0–14','15–29','30–59','60+'])
s['period']=np.where(s.hour<12,'AM','PM')
print(s.groupby(['band','period'],observed=True).late.agg(['size','mean']))
print(s.groupby('origin').late.mean(),s.arr_delay.describe(),s.late.mean(),s.arr_delay.quantile(.95))
print('standard days above budget', (a.groupby('date').Standard.mean()>.2).sum())
print(s.groupby('band',observed=True).late.agg(['size','mean']))
print('outliers', (s.arr_delay.abs()>180).sum())
print('ranges',d[['distance','dep_delay','arr_delay']].agg(['min','max']))

print('Boosting minus logistic recall CI',np.quantile((b[:,2]-b[:,6])/b[:,0],[.025,.975]))
# Spearman associations on training data and grouped permutation on validation.
# Shuffle all airport indicators together to preserve valid airport assignments.
diagnostics = []
rng = np.random.default_rng(42)
with threadpool_limits(limits=2):
    for name in features:
        cols = [k for k in X if k.startswith(name)]
        losses = []
        for _ in range(5):
            shuffled = X.loc[valid].copy()
            shuffled[cols] = rng.permutation(shuffled[cols].to_numpy())
            score = model.predict_proba(shuffled)[:,1]
            losses.append(average_precision_score(v.late,v.risk) - average_precision_score(v.late,score))
        rho = np.nan if name == 'origin' else s[name].corr(s.late,method='spearman')
        diagnostics.append(dict(feature=name,rho=rho,mean_ap_drop=np.mean(losses),sd=np.std(losses,ddof=1)))
pd.DataFrame(diagnostics).to_csv('diagnostics.csv',index=False)
