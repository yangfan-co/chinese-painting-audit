"""Exact finite-corpus score gaps under bounded reweighting of crossed prompt cells."""
from pathlib import Path
import itertools as it
import numpy as np, pandas as pd
from scipy.optimize import linprog
from scipy import sparse
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data'
OUT=ROOT/'derived'
OUT.mkdir(parents=True, exist_ok=True)
a=pd.read_csv(DATA/'image_features.csv')
F=['genre','subject','whitespace','relation']
G=['qwen','sdxl','pixart']
M=['musiq','liqe','clipscore','laion_aes']
s=pd.read_csv(DATA/'rescored.csv')
a=a.merge(s[['generator','prompt_id','seed','en','linear_head']],on=['generator','prompt_id','seed'],validate='1:1')
M+=['en','linear_head']
p=a.drop_duplicates('prompt_id').set_index('prompt_id').sort_index()[F]
n=len(p)
assert n==300 and not p.duplicated().any() and p.nunique().prod()==n
assert len(a)==2700 and a.groupby('prompt_id')[F].nunique().max().max()==1
def design(k):
 rows=[np.ones(n)]
 for j in range(1,k+1):
  for fs in it.combinations(F,j):
   cols=[pd.get_dummies(p[f],drop_first=True,dtype=float).values.T for f in fs]
   rows.extend(np.prod(group,axis=0) for group in it.product(*cols))
 return sparse.csr_matrix(np.array(rows))
def solution(d,A):
 r=linprog(d,A_eq=A,b_eq=np.zeros(A.shape[0]),bounds=(-1,1),method='highs')
 assert r.success and abs(A@r.x).max()<1e-7 and np.max(abs(r.x))<=1+1e-8
 # Solve the absolute deviation regression independently.
 h=A.shape[0];I=sparse.eye(n)
 dual=linprog(np.r_[np.zeros(h),np.ones(n)],A_ub=sparse.vstack([sparse.hstack([A.T,-I]),sparse.hstack([-A.T,-I])]),b_ub=np.r_[d,-d],bounds=[(None,None)]*h+[(0,None)]*n,method='highs')
 assert dual.success and abs(dual.fun+r.fun)/n<1e-7
 return -r.fun/n,r.x,dual.fun/n
rows=[];folds=[];weights=[]
for k in range(4):
 A=design(k)
 print('order',k,A.shape)
 # synthetic additive gap and a known balanced 2x2 checkerboard contrast
 additive=A.T@np.arange(A.shape[0])/A.shape[0]
 assert abs(solution(additive,A)[0])<1e-7
 if k==1:
  z=np.array([1,-1,0,0,0])[pd.factorize(p.genre)[0]]*np.array([1,-1,0,0,0])[pd.factorize(p.subject)[0]]
  assert abs(solution(z,A)[0]-.16)<1e-7
 for m in M:
  for g,h in it.combinations(G,2):
   def matrix(gen):return a[a.generator.eq(gen)].pivot(index='prompt_id',columns='seed',values=m).loc[p.index,[11,23,37]].values
   D=matrix(g)-matrix(h)
   assert np.isfinite(D).all()
   if D.mean()<0:g,h=h,g;D=-D
   d=D.mean(1);b=d.mean()
   R,x,dual=solution(d,A)
   assert abs((1+x)@d/n-(b-R))<1e-7
   rows.append([m,g,h,k,b,R,dual,b/R if R>1e-10 else np.inf,b-.25*R,b-.5*R,b-R])
   weights.append(p.assign(metric=m,leader=g,other=h,order=k,relative_shift=x,gap=d).reset_index())
   for j,seed in enumerate([11,23,37]):
    train=np.delete(D,j,1).mean(1);test=D[:,j]
    flip=train.mean()<0
    if flip:train=-train;test=-test
    r,u,_=solution(train,A)
    folds.append([m,h if flip else g,g if flip else h,k,seed,train.mean(),test.mean(),r,-u@test/n,(1+.25*u)@test/n,(1+.5*u)@test/n,(1+u)@test/n])
t=pd.DataFrame(rows,columns='metric leader other order gap radius dual tie_budget min25 min50 min100'.split())
assert (t.groupby(['metric','leader','other']).radius.diff().dropna()<1e-7).all()
t.to_csv(OUT/'balance.csv',index=False)
pd.concat(weights).to_csv(OUT/'weights.csv',index=False)
f=pd.DataFrame(folds,columns='metric leader other order held_seed train_gap test_gap train_radius test_reduction min25_on_test min50_on_test min100_on_test'.split())
f.to_csv(OUT/'held_seeds.csv',index=False)
print(t.pivot(index=['metric','leader','other','gap'],columns='order',values='tie_budget').round(4).to_string())
for label,ms in [('original',M[:4]),('english',M[:2]+['en','laion_aes']),('linear',M[:3]+['linear_head']),('both',M[:2]+M[4:])]:
 print(label,t[t.metric.isin(ms)].groupby('order')[['min25','min50','min100']].agg(lambda v:(v<-1e-9).sum()))
 z=f[f.metric.isin(ms)].copy()
 z['aligned']=z.test_gap>1e-9
 for pct in [25,50,100]:
  z['flip'+str(pct)]=z.aligned & (z['min'+str(pct)+'_on_test']<-1e-9)
 print(z.groupby('order')[['aligned','flip25','flip50','flip100']].sum())

# Orthogonal residual energy and simultaneous reversals on the same prompt mix.
extra=[];joint=[];witness=[]
for k in range(4):
 A=design(k)
 Q=np.linalg.qr(A.toarray().T)[0]
 sub=t.loc[t.order==k]
 ds=np.stack([v.gap.values for v in weights if v.order.iloc[0]==k])
 for row,d in zip(sub.itertuples(),ds):
  r=d-Q@(Q.T@d)
  rms=np.sqrt(np.mean(r*r))
  assert row.radius<=rms+1e-8
  extra.append([k,row.metric,row.leader,row.other,rms,np.sum(r*r)/np.sum((d-d.mean())**2),row.gap-.5*rms])
 for label,ms in [('original',M[:4]),('english',M[:2]+['en','laion_aes']),('linear',M[:3]+['linear_head']),('both',M[:2]+M[4:])]:
  ok=np.flatnonzero(sub.metric.isin(ms)&(sub.min50<-1e-9))
  # Maximise the minimum fractional gain past a tie over a proposed subset.
  for size in range(len(ok),0,-1):
   best=-np.inf
   for group in it.combinations(ok,size):
    X=ds[list(group)]
    X=X/X.mean(1)[:,None]
    r=linprog(np.r_[np.zeros(n),-1],A_ub=np.c_[.5*X/n,np.ones(size)],b_ub=-np.ones(size),A_eq=sparse.hstack([A,np.zeros((A.shape[0],1))]),b_eq=np.zeros(A.shape[0]),bounds=[(-1,1)]*n+[(None,None)],method='highs')
    assert r.success
    if -r.fun>best:best=-r.fun;idx=list(group);u=r.x[:-1]
   joint.append([label,k,len(ok),size,best,','.join(str(v) for v in sub.iloc[idx].index)])
   if best>1e-8:
    assert abs(A@u).max()<1e-7 and np.max(ds[idx]@(1+.5*u)/n)<0
    witness.append(p.assign(protocol=label,order=k,weight=(1+.5*u)/n).reset_index())
    break
j=pd.DataFrame(joint,columns='protocol order individual size slack row_ids'.split())
j.to_csv(OUT/'joint.csv',index=False)
print(j.to_string(index=False))
pd.concat(witness).to_csv(OUT/'joint_weights.csv',index=False)
e=pd.DataFrame(extra,columns='order metric leader other rms residual_share rms_lower_bound'.split())
e.to_csv(OUT/'anova.csv',index=False)
print(e[e.metric.isin(M[:4])].groupby('order').rms_lower_bound.agg(lambda x:(x<0).sum()))
