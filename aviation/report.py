"""Refresh the four plots in the editable report and export it with LibreOffice."""
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from subprocess import run
from docx import Document
from io import BytesIO
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

source = Path('Arrival-review.docx')
d = Document(source)
assert len(d.inline_shapes) == 4, 'Expected four inline figures'

def fig(n):
    stream = BytesIO()
    plt.tight_layout()
    plt.savefig(stream, format='png', dpi=220)
    plt.close()
    image_id = d.inline_shapes[n-1]._inline.graphic.graphicData.pic.blipFill.blip.embed
    d.part.related_parts[image_id]._blob = stream.getvalue()

plt.rcParams.update({'font.family':'Liberation Serif','font.size':11})
blue='#143c59'
s=pd.read_csv('flights.csv.gz').dropna(subset=['dep_delay','arr_delay']).query('month<=7')
f,ax=plt.subplots(figsize=(6.6,2.2))
vals=pd.cut(s.arr_delay,[-np.inf,-16,-1,14,29,59,119,np.inf]).value_counts(sort=False,normalize=True)*100
ax.bar_label(ax.bar(['≤ −16','−15 to −1','0–14','15–29','30–59','60–119','≥ 120'],vals,color=['#779bb4']*3+[blue]*4),fmt='%.1f')
ax.set(ylim=(0,34),ylabel='Flights (%)',xlabel='Arrival delay (min)')
ax.spines[['right','top']].set_visible(False)
fig(1)
scores=pd.read_csv('scores.csv')
from sklearn.metrics import roc_curve
pred = pd.read_csv('predictions.csv.gz')
test = scores.query("period=='Test'").set_index('rule')
f, axes = plt.subplots(1, 2, figsize=(7, 2.55))
for ax, rule, title in zip(axes, ['Logistic','Model'], ['Logistic regression','Gradient boosting']):
    row = test.loc[rule]
    counts = np.array([[row.tp,row.fn],[row.fp,row.tn]], dtype=int)
    ax.imshow(counts / counts.sum(axis=1,keepdims=True), cmap='Blues', vmin=0,vmax=1)
    for (i,j), value in np.ndenumerate(counts):
        ax.text(j,i,f'{value:,}',ha='center',va='center',color='white' if i==j else blue)
    ax.set(xticks=[0,1],xticklabels=['Alert','No alert'],yticks=[0,1],
           yticklabels=['Late','On time'],title=title)
fig(2)
f, axes = plt.subplots(1,2,figsize=(7,2.85))
for rule,col,title,color,style in [('Model','risk','Boosting',blue,'-'),
                                   ('Logistic','logit','Logistic','#b04d25','--'),
                                   ('Standard','dep_delay','Delay','#478876',':')]:
    x,y,_ = roc_curve(pred.late,pred[col])
    for ax in axes:
        ax.plot(x,y,style,color=color,label=f'{title}  {test.loc[rule,"auc"]:.4f}')
axes[0].plot([0,1],[0,1],color='gray',lw=.7)
axes[0].legend(fontsize=9,loc='lower right')
axes[0].set(ylabel='True positive rate',title='Full ROC and AUC')
axes[1].set(xlim=(.03,.10),ylim=(.60,.75),title='Detail near the alert limits')
for ax in axes:
    ax.set_xlabel('False positive rate')
    ax.grid(alpha=.2)
fig(3)
names=['15 min','13 min','Boosting','Logistic']
f,ax=plt.subplots(figsize=(6.6,2.6))
for i,(rule,color) in enumerate(zip(['Standard','Tuned','Model','Logistic'],[blue,'#6994ac','#a8c7d4','#bb794b'])):
    a=scores.query("period in ['Oct','Nov','Dec'] and rule==@rule")
    ax.bar(np.arange(3)+(i-1.5)*.19,a.load*100,.18,color=color,label=names[i])
ax.axhline(20,color='black',ls='--',label='Assumed capacity')
ax.set_xticks(range(3),['October','November','December'])
ax.set(ylabel='Flights checked (%)',ylim=(0,39))
ax.legend(ncol=5,fontsize=8,frameon=False,loc='upper center')
ax.spines[['right','top']].set_visible(False)
fig(4)
if '--update-word' in sys.argv:
    d.save(source)
with TemporaryDirectory() as tmp:
    folder = Path(tmp)
    d.save(folder / source.name)
    run(['soffice', '-env:UserInstallation=' + (folder / 'profile').as_uri(),
         '--headless', '--convert-to', 'pdf', '--outdir', tmp, str(folder / source.name)], check=True)
    source.with_suffix('.pdf').write_bytes((folder / source.with_suffix('.pdf').name).read_bytes())
