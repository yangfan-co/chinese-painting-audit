"""Exhaustive margin selection for the fixed score gap family."""
from pathlib import Path
import itertools as it
import numpy as np,pandas as pd
from scipy.optimize import linprog
from scipy import sparse
import matplotlib as mpl
mpl.use("Agg")
from matplotlib import pyplot as plt
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'derived'
OUT.mkdir(parents=True, exist_ok=True)
df=pd.read_csv(OUT/'weights.csv')
df=df[df.order==1]
F=['genre','subject','whitespace','relation']
P=df.drop_duplicates('prompt_id').set_index('prompt_id')[F].sort_index()
X=[pd.get_dummies(P[f],drop_first=True,dtype=float).to_numpy().T for f in F]
A=np.vstack([np.ones(len(P))]+X)
terms={a[0].upper()+b[0].upper():np.array([x*y for x in X[i] for y in X[j]]) for (i,a),(j,b) in it.combinations(enumerate(F),2)}
D={k:v.set_index('prompt_id').loc[P.index,'gap'].values for k,v in df.groupby(['metric','leader','other'])}
assert len(D)==18
records=[]
for num in range(7):
 for chosen in it.combinations(terms,num):
  mat=np.vstack([A]+[terms[k] for k in chosen])
  Aeq=sparse.csr_matrix(mat)
  for (m,h,o),d in D.items():
   fit=linprog(d,A_eq=Aeq,b_eq=np.zeros(len(mat)),bounds=(-1,1),method='highs')
   assert fit.success
   b=d.mean();R=-fit.fun/len(P)
   records.append(('-'.join(chosen) or 'none',num,len(mat)-len(A),m,h,o,b,R,b/R,b-.5*R))
r=pd.DataFrame(records,columns='protected n extra_df metric leader other gap radius threshold min50'.split())
r.to_csv(OUT/'selection.csv',index=False)
count=[]
for label,metrics in [('original',['musiq','liqe','clipscore','laion_aes']),('english',['musiq','liqe','en','laion_aes']),('linear',['musiq','liqe','clipscore','linear_head']),('both',['musiq','liqe','en','linear_head'])]:
 t=r[r.metric.isin(metrics)].copy()
 t['flip']=t.min50<-1e-9
 v=t.groupby(['protected','n','extra_df']).flip.sum().reset_index()
 v['version']=label;count.append(v)
 print(label,v.sort_values(['flip','extra_df']).head(8).to_string(index=False))
 print(v.groupby('n').flip.agg(['min','max']))
 print(v[v.n==1])
pd.concat(count).to_csv(OUT/'selection_count.csv',index=False)
f,axs=plt.subplots(1,2,figsize=(7.4,3.45),layout='constrained')
plt.rcParams['pdf.fonttype']=42
c=['#175488','#b8480b','#008065','#734598']
ax=axs[0];g=pd.read_csv(OUT/'balance.csv')
e=np.linspace(0,1,101)
for k,w in g.query('metric=="laion_aes" and leader=="pixart" and other=="qwen"').set_index('order').iterrows():
 ax.plot(e,1000*(w.gap-e*w.radius),color=c[k],label='Order '+str(k),lw=1.9)
ax.axhline(0,c='#6b7785',lw=.8);ax.axvline(.5,ls=':',c='#6b7785',lw=1)
ax.set(xlim=(0,1),ylabel='Worst gap × 1,000',xlabel='Relative cell budget')
ax.legend(frameon=False,fontsize=8,loc='lower left')
ax.set_title('(a) PixArt minus Qwen, AES',loc='left',fontsize=10,weight='bold')
ax=axs[1]
for j,v in enumerate([count[0],count[-1]]):
 for x,b in v.groupby('n'):
  xx=x+(.09 if j else -.09)
  ax.plot([xx,xx],[b.flip.min(),b.flip.max()],color=c[j],lw=2)
  ax.scatter(np.full(b.flip.nunique(),xx),b.flip.unique(),color=c[j],s=20,label=['Archived','Both controls'][j] if x==0 else None)
ax.set(xlabel='Two-way tables fixed',ylabel='Reversible at 50%',xticks=list(range(7)),yticks=list(range(2,7)),ylim=(1.6,7.45))
ax.legend(frameon=False,fontsize=8,ncol=2,loc='upper center',columnspacing=.5,handletextpad=.1)
ax.set_title('(b) All 64 subsets per protocol',loc='left',fontsize=10,weight='bold')
for ax in axs:
 ax.spines[['right','top']].set_visible(False);ax.tick_params(labelsize=8);ax.grid(axis='y',lw=.45,alpha=.28)
f.savefig(OUT/'selection_summary.pdf')
