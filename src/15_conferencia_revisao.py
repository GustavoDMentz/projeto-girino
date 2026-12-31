"""Confere, com codigo proprio, as criticas da revisao independente (results/revisao_independente/parecer.md)."""
import importlib,zipfile,sys,numpy as np,pandas as pd,duckdb; from scipy import stats; from lib import *
M=importlib.import_module('08_modelos'); o=[]
# 1 antecipacao com tendencia por cidade (FWL: residualiza y e x em cidade+tendencia+trimestre iterando) e EP por cidade
d=pd.read_parquet(P/'painel_cidades.parquet'); d['k']=pd.PeriodIndex(d.tt,freq='Q').map(lambda q:q.ordinal).astype(float)
def trend(z,cols,w):
    A=z[cols].values.astype(float); W=z[w].values.astype(float); g=pd.factorize(z.mun)[0]; t=pd.factorize(z.tt)[0]; k=z.k.values-z.k.mean()
    for _ in range(3000):
        A0=A.copy()
        for c in range(g.max()+1): m=g==c; Z=np.c_[np.ones(m.sum()),k[m]]; sw=np.sqrt(W[m])[:,None]; A[m]-=Z@np.linalg.lstsq(Z*sw,A[m]*sw,rcond=None)[0]
        s=np.bincount(t,W)
        for j in range(A.shape[1]): A[:,j]-=(np.bincount(t,W*A[:,j])/s)[t]
        if abs(A-A0).max()<1e-8: break
    X=A[:,1:]; iv=np.linalg.inv((X*W[:,None]).T@X); b=iv@((X*W[:,None]).T@A[:,0]); u=A[:,0]-X@b; G=np.zeros((g.max()+1,X.shape[1])); np.add.at(G,g,X*(W*u)[:,None]); n=g.max()+1; V=iv@(G.T@G)@iv*n/(n-1); se=np.sqrt(np.diag(V)); return b,2*stats.t.sf(abs(b/se),n-1),n
for v in('lp','la','esf','esf_aluguel'):
    z=d.dropna(subset=['y',v+'_l',v+'_f']); b,p,n=trend(z,['y',v+'_l',v+'_f'],'e'); print(v,'passado %.3f (p %.3f) futuro %.3f (p %.3f) cidades %d'%(b[0],p[0],b[1],p[1],n)); o.append(dict(item='antecip_tend_cidade_'+v,passado=b[0],p_passado=p[0],futuro=b[1],p_futuro=p[1]))
pd.DataFrame(o).to_csv(T/'antecipacao_tendencia_cidade.csv',index=False)
z=d.dropna(subset=['lp_l','lp_f']); print('entrada das cidades',z.groupby('mun').tt.min().value_counts().sort_index().to_dict())
# 2 Selic e concepcoes de 2025
c=pd.read_csv(P/'copom_choques.csv',parse_dates=['data']); print(c[c.data.between('2023-07-01','2025-07-01')&(c.delta!=0)][['data','delta','MetaSelic']].to_string(index=False))
q=duckdb.connect().execute(f"select date_trunc('month',make_date(ano_nasc::int,mes_nasc::int,15)-((case when sem between 19 and 45 then sem::int else 39 end)*7-14)::int)::date m,count(*) n from read_parquet('{P}/sinasc_micro/ano=2025/*.parquet') where ano_nasc=2025 group by 1 order by 1").df(); q['a']=q.n.cumsum()/q.n.sum(); print(q[q.n>5000].round(3).to_string(index=False))
# 3,5,6,7 MCMV
br=lambda s:pd.to_numeric(s.astype(str).str.replace('.','',regex=False).str.replace(',','.',regex=False),errors='coerce'); zf=zipfile.ZipFile(R/'data/raw/mcmv/ogu.zip'); g=pd.read_csv(zf.open(zf.namelist()[0]),sep=';',encoding='latin1',dtype=str); g['mun']=br(g.cod_ibge); g['mun']=np.where(g.mun>999999,g.mun//10,g.mun); g['ent']=br(g.qtd_uh_entregues).fillna(0); g['ano']=pd.to_datetime(g.dt_termino_obra,format='%d/%m/%Y',errors='coerce').dt.year; g['mod']=np.where(g.txt_modalidade.str.startswith('FAR'),'FAR','outras')
s=g.assign(semdt=g.ano.isna()).groupby(g.txt_modalidade).apply(lambda x:pd.Series(dict(entregues=x.ent.sum(),sem_data=x.ent[x.semdt].sum())),include_groups=False); s.loc['TOTAL']=s.sum(); s['pct']=s.sem_data/s.entregues*100; print(s.round(1).to_string())
E3=importlib.import_module('13_reestimacao'); cv=E3.c
y=duckdb.sql(f"select mun,year(mes)::int ano,sum(n)/sum(e) y from '{P}/painel_n.parquet' where e>0 group by 1,2").df(); y=y[y.mun.isin(cv.index)&y.ano.between(2009,2022)].merge(cv[['uf','w','dom2010']].reset_index(),on='mun'); y=y[y.w>0]; y['ua']=y.uf+y.ano.astype(str); lag=lambda T_:T_.stack().reindex(pd.MultiIndex.from_arrays([y.mun,y.ano-1])).values; y['bf1']=lag(E3.BF); y['cr1']=lag(E3.CR)
def ac(m): Q=m.groupby(['mun','ano']).ent.sum().unstack().reindex(index=cv.index,columns=range(1999,2030)).fillna(0).div(cv.dom2010,axis=0)*100; Q=Q.clip(upper=np.quantile(Q.values[Q.values>0],.995)); Q.columns.name='ano'; return lag(Q.cumsum(axis=1))
gg=g.dropna(subset=['ano']); y['tot']=ac(gg); y['far']=ac(gg[gg['mod']=='FAR']); y['out']=ac(gg[gg['mod']!='FAR']); y=y.dropna(subset=['bf1','cr1'])
def run(z,xs,w,cl='mun'): r=twfe(z,'y',xs+['bf1','cr1'],'mun','ua',w,cl=cl); return [(x,round(r.coef[i]*100,3),round(r.p[i],4),int(r.grupos[0])) for i,x in enumerate(xs)]
print('ponderado',run(y,['tot'],'w')); print('EP por UF',run(y,['tot'],'w','uf')); print('nao pond >=2500',run(y[y.w>=2500],['tot'],None)); print('nao pond todos',run(y,['tot'],None)); print('por modalidade',run(y,['far','out'],'w')); print('por modalidade EP UF',run(y,['far','out'],'w','uf'))
# 12 idade 15-19 sem 10-14
r=pd.read_csv(T/'taxas_idade_simples.csv'); r=r[r.idade.between(15,19)].groupby('ano')[['n','w']].sum(); print('15-19 estrito por mil',(r.n/r.w*1000).loc[[2000,2025]].round(1).to_dict())
k=pd.read_csv(T/'conversao_escala.csv'); print(k[['janela','nasc_ano','n_inf','n_sup','e_inf','e_sup','s_inf','s_sup']].round(2).to_string())
# extra: avancos por modalidade (diferencas, UF x ano, controles) e efeito so com EF de ano
y2=duckdb.sql(f"select mun,year(mes)::int ano,sum(n)/sum(e) y from '{P}/painel_n.parquet' where e>0 group by 1,2").df().sort_values(['mun','ano']); y2['dy']=y2.groupby('mun').y.diff(); y2=y2[y2.mun.isin(cv.index)&y2.ano.between(2009,2021)].merge(cv[['uf','w','dom2010']].reset_index(),on='mun'); y2=y2[y2.w>0]; y2['ua']=y2.uf+y2.ano.astype(str)
def fl(m): Q=m.groupby(['mun','ano']).ent.sum().unstack().reindex(index=cv.index,columns=range(1999,2030)).fillna(0).div(cv.dom2010,axis=0)*100; Q=Q.clip(upper=np.quantile(Q.values[Q.values>0],.995)); Q.columns.name='ano'; return Q.stack()
for nm,mm in(('FAR',gg[gg['mod']=='FAR']),('outras',gg[gg['mod']!='FAR'])):
    S_=fl(mm); xs=[]
    for k_ in range(-3,5): y2[f'f{k_}']=S_.reindex(pd.MultiIndex.from_arrays([y2.mun,y2.ano-k_])).values; xs.append(f'f{k_}')
    r_,pj,so,ep=E3.fe(y2,'dy',xs,'ua','w',ent=None,n_leads=3); print(nm,'avancos p=%.4f'%pj,'soma 0-4 = %.3f%% (ep %.3f)'%(so*100,ep*100),(r_.coef[:3]*100).round(3).tolist())
y['tt_']=y.ano.astype(str); r_=twfe(y,'y',['far','out','bf1','cr1'],'mun','tt_','w'); print('so EF de ano',(r_.coef[:2]*100).round(3).tolist(),r_.p[:2].round(3).tolist())
