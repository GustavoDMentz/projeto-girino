"""Nucleo econometrico (numpy): FWL transversal, projecoes locais com HAC, inferencia por aleatorizacao."""
import numpy as np, pandas as pd, duckdb
from pathlib import Path
R=Path(__file__).resolve().parents[1]; P=R/'data/processed'; T=R/'results/tables'; F=R/'results/figures'
JAN={'0-8':(0,8),'9-12':(9,12),'13-24':(13,24),'25-36':(25,36),'37-60':(37,60)}
def matriz(base='n',num='n',den='e'):
    d=duckdb.connect().execute(f"select mun,mes,{num}::double n,{den}::double e from '{P}/painel_{base}.parquet' order by mun,mes").df(); d['mes']=pd.to_datetime(d.mes)
    N=d.pivot(index='mun',columns='mes',values='n'); E=d.pivot(index='mun',columns='mes',values='e'); return N,E
def resid(e,X,w):
    """residuo WLS de e em X (com constante/dummies ja em X)"""
    s=np.sqrt(w)[:,None]; b,*_=np.linalg.lstsq(X*s,e*s[:,0],rcond=None); return e-X@b
def inclinacoes(Y,e,X,w):
    """b_t = coef. transversal de y_t em e, controlando X, pesos fixos w. Equivale a efeitos de tempo x X no painel."""
    r=resid(e,X,w); d=(w*r*r).sum(); return pd.Series((w*r)@np.nan_to_num(Y.values,nan=1.0)/d,index=Y.columns)
def hac(X,u,L):
    Z=X*u[:,None]; S=Z.T@Z
    for l in range(1,L+1): G=Z[l:].T@Z[:-l]; S+=(1-l/(L+1))*(G+G.T)
    A=np.linalg.pinv(X.T@X); return A@S@A*len(u)/(len(u)-X.shape[1])
def lp(b,s,jan,extra=None,ini='2006-01',fim=None,nlag=3,excl=None,trend=True):
    """media de b em t+h1..t+h2 menos media em t-12..t-1, no choque s_t. retorna (coef,ep,n,X,y)"""
    h1,h2=jan; b=b.astype(float); ma=sum(b.shift(-h) for h in range(h1,h2+1))/(h2-h1+1); y=ma-b.rolling(12).mean().shift(1)
    D=pd.DataFrame({'y':y,'s':s.reindex(b.index)})
    for k in range(1,nlag+1): D[f's{k}']=D.s.shift(k)
    m12=b.rolling(12).mean(); D['d1']=m12.shift(1)-m12.shift(13); D['c']=1.
    if trend: D['t']=np.arange(len(D))/120.
    for k in range(1,12): D[f'm{k}']=(D.index.month==k)*1.
    if extra is not None: D=D.join(extra)
    D=D.loc[ini:fim]
    if excl is not None: # descarta origens cuja janela (ou base) toca o periodo excluido
        a,z=map(pd.Timestamp,excl); i=D.index; D=D[(i+pd.DateOffset(months=h2)<a)|(i-pd.DateOffset(months=12)>z)]
    D=D.dropna(); y=D.pop('y').values; X=D.values; bt,*_=np.linalg.lstsq(X,y,rcond=None); V=hac(X,y-X@bt,h2+3)
    return bt[0],np.sqrt(max(V[0,0],0)),len(y),X,y
def ri(X,y,B=1999,seed=1):
    """p-valor por aleatorizacao: permuta os choques nao nulos entre os meses (preserva a distribuicao), reestima t-nao-studentizado."""
    g=np.random.default_rng(seed); s=X[:,0]; Q,_=np.linalg.qr(X[:,1:]); My=y-Q@(Q.T@y)
    S=np.column_stack([s]+[g.permutation(s) for _ in range(B)]); M=S-Q@(Q.T@S); c=(M.T@My)/(M**2).sum(0); d=c[1:]
    return (1+(abs(d)>=abs(c[0])-1e-15).sum())/(B+1),d.std()
def bh(p):
    p=np.asarray(p,float); n=len(p); o=np.argsort(p); q=np.empty(n); q[o]=np.minimum.accumulate((p[o]*n/np.arange(1,n+1))[::-1])[::-1]; return np.minimum(q,1)
def twfe(df,y,x,ent,tempo,w=None,cl=None):
    """FE duplos por projecao alternada; EP agrupado em cl. x: lista. retorna DataFrame"""
    d=df[[y]+x+list({ent,tempo,cl or ent})+([w] if w else [])].dropna(); W=d[w].values.astype(float) if w else np.ones(len(d)); A=d[[y]+x].values.astype(float)
    ids=[pd.factorize(d[k])[0] for k in(ent,tempo)]; sw=[np.bincount(i,W) for i in ids]
    for it in range(500):
        A0=A.copy()
        for i,s in zip(ids,sw):
            for j in range(A.shape[1]): A[:,j]-=(np.bincount(i,W*A[:,j])/s)[i]
        if np.abs(A-A0).max()<1e-9: break
    Y,X=A[:,0],A[:,1:]; XtX=np.linalg.inv((X*W[:,None]).T@X); b=XtX@((X*W[:,None]).T@Y); u=Y-X@b; g=pd.factorize(d[cl or ent])[0]; G=g.max()+1
    S=np.zeros((G,X.shape[1])); np.add.at(S,g,X*(W*u)[:,None]); V=XtX@(S.T@S)@XtX*G/(G-1); se=np.sqrt(np.diag(V))
    from scipy.stats import t as td
    return pd.DataFrame(dict(var=x,coef=b,ep=se,p=2*td.sf(abs(b/se),G-1),n=len(d),grupos=G,ic_inf=b-td.ppf(.975,G-1)*se,ic_sup=b+td.ppf(.975,G-1)*se))
