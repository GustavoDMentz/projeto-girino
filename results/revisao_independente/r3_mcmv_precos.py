"""Revisor: (c) MCMV Faixa 1 e (d) antecipacao de precos, do zero."""
import duckdb,pandas as pd,numpy as np,zipfile
from pathlib import Path; from scipy import stats
R=Path(__file__).resolve().parents[2]; P=R/'data/processed'; pd.set_option('display.width',220)
c=duckdb.connect(); c.execute("set memory_limit='1GB'; set threads=2")
def reg(d,y,xs,fes,w,cl):
    d=d.dropna(subset=[y]+xs); W=d[w].values.astype(float) if w else np.ones(len(d)); M=d[[y]+xs].values.astype(float); I=[pd.factorize(d[f])[0] for f in fes]
    for _ in range(1000):
        old=M.copy()
        for i in I: M-=np.column_stack([np.bincount(i,W*M[:,j])/np.bincount(i,W) for j in range(M.shape[1])])[i]
        if abs(M-old).max()<1e-10: break
    X=M[:,1:]; V=np.linalg.inv(X.T@(X*W[:,None])); b=V@(X.T@(W*M[:,0])); u=M[:,0]-X@b; g=pd.factorize(d[cl])[0]; S=np.column_stack([np.bincount(g,X[:,j]*W*u) for j in range(X.shape[1])]); G=len(S); C=V@(S.T@S)@V*G/(G-1); return b,C,len(d),G
def lin(n,r,k=0): b,C,N,G=r; se=C[k,k]**.5; print(f'{n:52s} {b[k]:+.5f} ep {se:.5f} p {2*stats.t.sf(abs(b[k]/se),G-1):.4f} n {N} g {G}')
# ---- MCMV bruto
z=zipfile.ZipFile(R/'data/raw/mcmv/ogu.zip'); q=pd.read_csv(z.open(z.namelist()[0]),sep=';',encoding='latin1',dtype=str); print(list(q.columns)); nm=lambda s:pd.to_numeric(s.str.replace('.','',regex=False).str.replace(',','.',regex=False),errors='coerce')
q['ent']=nm(q.qtd_uh_entregues); q['uh']=nm(q.qtd_uh); q['ter']=pd.to_datetime(q.dt_termino_obra,format='%d/%m/%Y',errors='coerce'); q['ass']=pd.to_datetime(q.dt_assinatura,format='%d/%m/%Y',errors='coerce')
print(q.assign(sem_data=q.ent.where(q.ter.isna()),antes=q.ent.where(q.ter<q.ass)).groupby('txt_modalidade')[['uh','ent','sem_data','antes']].sum()); print(q.groupby(q.ter.dt.year).ent.sum().to_dict())
q['mun']=nm(q.cod_ibge); q['mun']=np.where(q.mun>999999,q.mun//10,q.mun); q=q.dropna(subset=['mun']); q['mun']=q.mun.astype(int)
ce=pd.read_parquet(P/'censo_mun.parquet').set_index('mun'); D=ce[['dom2010','pagando2000','renda2000','urb2000']].dropna().join(pd.read_parquet(P/'municipios.parquet').set_index('mun').uf,how='inner'); w=c.sql(f"select mun,sum(mulheres)::double w from '{P}/pop_fem.parquet' where ano=2010 and idade between 15 and 49 group by 1").df().set_index('mun').w; D=D.join(w,how='inner'); D=D[D.dom2010>0]
y=c.sql(f"select mun,year(mes)::int ano,sum(n)::double/sum(e) y from '{P}/painel_n.parquet' group by 1,2").df()
anos=range(2000,2029)
def trat(mask):
    f=q[mask&(q.ent>0)&q.ter.notna()].groupby(['mun',q.ter.dt.year]).ent.sum().unstack().reindex(index=D.index,columns=anos).fillna(0).div(D.dom2010,axis=0)*100; return f.clip(upper=np.quantile(f.values[f.values>0],.995))
bf=pd.read_parquet(P/'bolsa_familia.parquet').pivot(index='mun',columns='ano',values='fam').reindex(D.index).div(D.dom2010,axis=0)*100; cr=(pd.read_parquet(P/'creche.parquet').pivot(index='mun',columns='ano',values='creche').reindex(D.index).div(D.dom2010,axis=0)*100).fillna(0)
base=y[y.mun.isin(D.index)].merge(D[['uf','w']].reset_index(),on='mun'); base['ua']=base.uf+base.ano.astype(str)
pega=lambda M,k:M.stack().reindex(pd.MultiIndex.from_arrays([base.mun,base.ano-k])).values
tot=trat(q.uh.notna()|True); far=trat(q.txt_modalidade.str.contains('FAR')); nfar=trat(~q.txt_modalidade.str.contains('FAR'))
base['x']=pega(tot.cumsum(axis=1),1); base['xfar']=pega(far.cumsum(axis=1),1); base['xnf']=pega(nfar.cumsum(axis=1),1); base['bf']=pega(bf,1); base['cr']=pega(cr,1)
a=base[base.ano.between(2004,2022)]; lin('Faixa1 2004-22 UFxano',reg(a,'y',['x'],['mun','ua'],'w','mun')); b5=base[base.ano.between(2005,2022)]; lin('Faixa1 2005-22',reg(b5,'y',['x'],['mun','ua'],'w','mun'))
k=base[base.ano.between(2009,2022)].dropna(subset=['bf','cr']); lin('2009-22 sem controles',reg(k,'y',['x'],['mun','ua'],'w','mun')); lin('2009-22 +BF+creche',reg(k,'y',['x','bf','cr'],['mun','ua'],'w','mun')); lin('  idem so FE ano',reg(k,'y',['x','bf','cr'],['mun','ano'],'w','mun')); lin('  idem nao ponderado (w>=2500)',reg(k[k.w>=2500],'y',['x','bf','cr'],['mun','ua'],None,'mun')); lin('  idem nao ponderado, todos',reg(k,'y',['x','bf','cr'],['mun','ua'],None,'mun'))
r=reg(k,'y',['xfar','xnf','bf','cr'],['mun','ua'],'w','mun'); lin('  so FAR (Faixa 1 urbana)',r,0); lin('  demais OGU (rural/entidades/oferta publica)',r,1)
big=k.groupby('mun').w.first().nlargest(20).index; lin('  sem os 20 maiores municipios',reg(k[~k.mun.isin(big)],'y',['x','bf','cr'],['mun','ua'],'w','mun')); lin('  EP agrupado por UF',reg(k,'y',['x','bf','cr'],['mun','ua'],'w','uf'))
base=base.sort_values(['mun','ano']); base['dy']=base.groupby('mun').y.diff(); base['dbf']=base.groupby('mun').bf.diff(); base['dcr']=base.groupby('mun').cr.diff(); xs=[]
for h in range(-3,5): base[f'f{h}']=pega(tot,h); xs.append(f'f{h}')
for nm_,g,ex in (('sem ctrl 2004-21',base[base.ano.between(2004,2021)],[]),('+BF+creche 2009-21',base[base.ano.between(2009,2021)],['dbf','dcr'])):
    b,C,n,G=reg(g,'dy',xs+ex,['ua'],'w','mun'); print('avancos',nm_,(b[:3]*100).round(3),'p conj',round(stats.chi2.sf(b[:3]@np.linalg.solve(C[:3,:3],b[:3]),3),4),'soma avancos %',round(b[:3].sum()*100,3),'soma 0-4 %',round(b[3:8].sum()*100,3),'ep',round(C[3:8,3:8].sum()**.5*100,3))
# ---- precos
print('\n--- PRECOS'); f=pd.read_parquet(P/'fipezap.parquet').query('mun>0'); ip=pd.read_parquet(P/'macro_mensal.parquet').set_index('mes').ip
f['t']=pd.PeriodIndex(f.mes,freq='Q'); pt=f.groupby(['mun','t'])[['venda_m2','aluguel_m2']].mean(); ipq=ip.groupby(ip.index.to_period('Q')).mean(); L=np.log(pt.div(pt.index.get_level_values('t').map(ipq),axis=0)); C0=c.sql(f"select mun,mes,sum(n)::double n,sum(e)::double e from '{P}/painel_c.parquet' where mes<date '2025-01-01' and mun in ({','.join(map(str,f.mun.unique()))}) group by 1,2").df(); C0['t']=pd.PeriodIndex(C0.mes,freq='Q'); C0=C0.groupby(['mun','t'])[['n','e']].sum()
def monta(v):
    W=L[v].unstack('mun').reindex(pd.period_range('2008Q1','2026Q4',freq='Q')); m=W.rolling(4,min_periods=4).mean(); g=lambda k:m.shift(k).stack().rename_axis(['t','mun']).swaplevel()
    d=C0.join(g(1).rename('pas')).join(g(-5).rename('fut')).join(g(-1).rename('agora')).join(g(5).rename('pas2')).reset_index(); d['y']=np.log(d.n/d.e); d['tt']=d.t.astype(str); return d
for v in ('venda_m2','aluguel_m2'):
    d=monta(v); s=d.dropna(subset=['pas','fut']); lin(v+' so passado',reg(s,'y',['pas'],['mun','tt'],'e','mun')); r=reg(s,'y',['pas','fut'],['mun','tt'],'e','mun'); lin(v+' passado|futuro',r,0); lin(v+' futuro|passado',r,1)
    r=reg(s.dropna(subset=['agora']),'y',['pas','agora','fut'],['mun','tt'],'e','mun'); [lin(v+' 3 termos: '+n,r,i) for i,n in enumerate(('passado','t-2..t+1','futuro'))]
    z=s.groupby('mun').tt.nunique(); ent=s.groupby('mun').t.min(); print('trimestres por cidade min/med/max',z.min(),z.median(),z.max(),'| entrada',ent.astype(str).value_counts().sort_index().to_dict())
    bal=ent[ent<=ent.min()+(6 if v=='aluguel_m2' else 20)].index; ss=s[s.mun.isin(bal)]; ss=ss[ss.t>=ent[bal].max()]; r=reg(ss,'y',['pas','fut'],['mun','tt'],'e','mun'); lin(f'{v} BALANCEADO ({len(bal)} cid.) so passado',reg(ss,'y',['pas'],['mun','tt'],'e','mun')); lin('   passado|futuro',r,0); lin('   futuro|passado',r,1)
    ss=s.copy(); ss['k']=ss.t.apply(lambda x:x.ordinal).astype(float)
    for u in ('y','pas','fut'): ss[u]=ss[u]-ss.groupby('mun',group_keys=False).apply(lambda g:pd.Series(np.polyval(np.polyfit(g.k,g[u],1),g.k),g.index),include_groups=False)
    r=reg(ss,'y',['pas','fut'],['mun','tt'],'e','mun'); lin(v+' tendencia por cidade: passado|futuro',r,0); lin(v+' tendencia por cidade: futuro|passado',r,1)
