"""Refresh the two plots in the editable report and export it with LibreOffice."""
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
assert len(d.inline_shapes) == 2, 'Expected two inline figures'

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
names=['15 min','13 min','Classifier']
f,ax=plt.subplots(figsize=(6.6,2.6))
for i,(rule,color) in enumerate(zip(['Standard','Tuned','Model'],[blue,'#6994ac','#a8c7d4'])):
    a=scores.query("period in ['Oct','Nov','Dec'] and rule==@rule")
    ax.bar(np.arange(3)+(i-1)*.23,a.load*100,.22,color=color,label=names[i])
ax.axhline(20,color='black',ls='--',label='Assumed capacity')
ax.set_xticks(range(3),['October','November','December'])
ax.set(ylabel='Flights checked (%)',ylim=(0,39))
ax.legend(ncol=4,fontsize=9,frameon=False,loc='upper center')
ax.spines[['right','top']].set_visible(False)
fig(2)
with TemporaryDirectory() as tmp:
    folder = Path(tmp)
    d.save(folder / source.name)
    run(['soffice', '-env:UserInstallation=' + (folder / 'profile').as_uri(),
         '--headless', '--convert-to', 'pdf', '--outdir', tmp, str(folder / source.name)], check=True)
    source.with_suffix('.pdf').write_bytes((folder / source.with_suffix('.pdf').name).read_bytes())
