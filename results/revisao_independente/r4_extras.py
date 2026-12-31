"""Revisor: checagens adicionais. (1) tendencia por cidade exata; (2) MCMV filtro; (3) janela conjunta e MDE; (4) escalas."""
import io,contextlib,re
from pathlib import Path
A=Path(__file__).resolve().parent
src=(A/'r3_mcmv_precos.py').read_text(); b=io.StringIO(); ns={'__file__':str(A/'r3_mcmv_precos.py')}
with contextlib.redirect_stdout(b): exec(src,ns)
globals().update({k:ns[k] for k in('np','pd','reg','lin','monta','k','base','stats','q')})
def tend(d,y,xs,cl='mun',w='e',ef=('tt',)):
    """EF cidade + tendencia linear por cidade + trimestre: dummies explicitas"""
    d=d.dropna(subset=[y]+xs).copy(); C=pd.get_dummies(d.mun).values*1.; o=d.t.apply(lambda t:t.ordinal).values.astype(float); o=(o-o.mean())/10; T=pd.get_dummies(d.tt,drop_first=True).values*1.
    Z=np.column_stack([d[xs].values,C,C*o[:,None],T]); s=np.sqrt(d[w].values); Q,_=np.linalg.qr((Z[:,len(xs):]*s[:,None])); 
    U,S,_=np.linalg.svd(Z[:,len(xs):]*s[:,None],full_matrices=False); U=U[:,S>1e-8*S[0]]; r=lambda v:v-U@(U.T@v); X=r(d[xs].values*s[:,None]); Y=r(d[y].values*s); V=np.linalg.inv(X.T@X); b=V@X.T@Y; u=Y-X@b; g=pd.factorize(d[cl])[0]; M=np.column_stack([np.bincount(g,X[:,j]*u) for j in range(len(xs))]); G=len(M); return b,V@(M.T@M)@V*G/(G-1),len(d),G
for v in('venda_m2','aluguel_m2'):
    d=monta(v); s=d.dropna(subset=['pas','fut'])
    for nm,z in(('todas',s),('sem 2020-21',s[~s.t.astype(str).str[:4].isin(['2020','2021'])]),('entrada ate 2014',s[s.mun.isin(s.groupby('mun').t.min().loc[lambda x:x<=pd.Period('2015Q1')].index)]),('entrada 2016+',s[s.mun.isin(s.groupby('mun').t.min().loc[lambda x:x>pd.Period('2015Q1')].index)])):
        r=tend(z,'y',['pas','fut']); lin(f'{v} tend cidade [{nm}] passado|futuro',r,0); lin(f'{v} tend cidade [{nm}] futuro|passado',r,1)
        r=reg(z,'y',['pas','fut'],['mun','tt'],'e','mun'); lin(f'{v} SEM tend    [{nm}] passado|futuro',r,0); lin(f'{v} SEM tend    [{nm}] futuro|passado',r,1)
print('--- MCMV'); K=k; lin('ponderado, w>=2500',reg(K[K.w>=2500],'y',['x','bf','cr'],['mun','ua'],'w','mun')); lin('nao pond, w<2500',reg(K[K.w<2500],'y',['x','bf','cr'],['mun','ua'],None,'mun'))
for nm,g in(('w>=2500',K[K.w>=2500]),('todos',K)): lin('nao pond so FE ano '+nm,reg(g,'y',['x','bf','cr'],['mun','ano'],None,'mun'))
r=reg(K[K.w>=2500],'y',['xfar','xnf','bf','cr'],['mun','ua'],'w','mun'); lin('FAR w>=2500',r,0); lin('demais OGU w>=2500',r,1)
r=reg(K,'y',['xfar','xnf','bf','cr'],['mun','ano'],'w','mun'); lin('FAR, so FE ano',r,0); lin('demais OGU, so FE ano',r,1)
e=q.ent.sum(); print('unidades entregues sem data',q.ent.where(q.ter.isna()).sum()/e)
