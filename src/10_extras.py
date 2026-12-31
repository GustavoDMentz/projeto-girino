"""Verificacoes: replicacao por outra rota, relevancia da exposicao, pre-tendencia conjunta MCMV, conversao de escala, ciclos."""
import importlib,numpy as np,pandas as pd,duckdb,statsmodels.api as sm; from scipy import stats; from lib import *
M=importlib.import_module('08_modelos'); ma=M.ma; c=M.covar(); N,E=matriz('n'); c=c.loc[c.index.intersection(N.index)]; S=ma.s_focus.fillna(0); S[S.index<'2006-01-01']=np.nan
sr=pd.read_csv(T/'inclinacoes_mensais.csv',index_col=0,parse_dates=True); b=sr.principal
# 1 replicacao: WLS completo por statsmodels em 4 meses + LP por statsmodels
i,e,X,w,sd=M.desenho(c); Y=N.loc[i]/E.loc[i]
for m in('2004-03-01','2012-07-01','2020-11-01','2025-05-01'): print('b_t',m,round(b[m],6),round(sm.WLS(Y[pd.Timestamp(m)].fillna(1).values,np.c_[e,X],weights=w).fit().params[0],6))
h=(13,24); y=pd.Series([b[t+pd.DateOffset(months=13):t+pd.DateOffset(months=24)].mean()-b[t-pd.DateOffset(months=12):t-pd.DateOffset(months=1)].mean() if t+pd.DateOffset(months=24)<=b.index[-1] and t>=b.index[24] else np.nan for t in b.index],b.index)
D=pd.DataFrame(dict(y=y,s=S.reindex(b.index),t=np.arange(len(b)))); 
for k in(1,2,3): D[f's{k}']=D.s.shift(k)
r12=b.rolling(12).mean(); D['d']=r12.shift(1)-r12.shift(13); D=D.join(pd.get_dummies(pd.Series(b.index.month,b.index),prefix='m',drop_first=True).astype(float)).loc['2006':].dropna(); print('LP 13-24 replicada',sm.OLS(D.y,sm.add_constant(D.drop(columns='y'))).fit().params['s'])
# 2 relevancia da exposicao
es=pd.read_parquet(P/'estban.parquet').pivot(index='mun',columns='ano',values='imob'); mc=pd.read_parquet(P/'mcmv.parquet'); z=c.copy(); po=z.w; z['estban2015']=np.log1p(es[2015].reindex(z.index).fillna(0)/z.pop2000); z['fgts0922']=mc[mc.ano.between(2009,2022)].groupby('mun').uh_fgts.sum().reindex(z.index).fillna(0)/z.dom2010
for v in('pagando2010','pagando2022','estban_pc','estban2015','fgts0922'):
    ii,ee,XX,ww,_=M.desenho(z.dropna(subset=[v])); vv=z.loc[ii,v].values; print('relevancia',v,'corr pond. bruta',round(np.cov(ee,vv,aweights=ww)[0,1]/np.sqrt(np.cov(ee,vv,aweights=ww)[0,0]*np.cov(ee,vv,aweights=ww)[1,1]),3),'parcial',round((lambda a,q:(ww*a*q).sum()/np.sqrt((ww*a*a).sum()*(ww*q*q).sum()))(resid(ee,XX,ww),resid(vv,XX,ww)),3))
med=np.average(c.loc[i].pagando2000,weights=w); print('media ponderada exposicao',med,'dp',sd)
# 3 conversao: por 100% de exposicao e por +1pp de Selic acumulada (Wald; delta)
R0=pd.read_csv(T/'exposicao_choque.csv'); f1=R0[R0.espec=='1o_estagio_selic'].iloc[0]; o=[]
for _,r in R0[R0.espec=='principal'].iterrows():
    a,s=r.coef,r.ep_ri; wv=a/f1.coef; sw=np.sqrt((s/f1.coef)**2+(a*f1.ep_hac/f1.coef**2)**2)
    o.append(dict(janela=r.janela,por_dp_1pp_surpresa=a*100,ic_inf=(a-1.96*s)*100,ic_sup=(a+1.96*s)*100,mde80=r.mde80*100,exp100_1pp_selic=wv/sd*100,e_inf=(wv-1.96*sw)/sd*100,e_sup=(wv+1.96*sw)/sd*100,exp100_1pp_surpresa=a/sd*100,s_inf=(a-1.96*s)/sd*100,s_sup=(a+1.96*s)/sd*100,media_1pp_selic=wv/sd*med*100,m_inf=(wv-1.96*sw)/sd*med*100,m_sup=(wv+1.96*sw)/sd*med*100))
o=pd.DataFrame(o); nb=2458390; o['nasc_ano']=o.media_1pp_selic/100*nb; o['n_inf']=o.m_inf/100*nb; o['n_sup']=o.m_sup/100*nb; o.to_csv(T/'conversao_escala.csv',index=False); print(o.round(3).T.to_string())
g=R0[R0.p_ri.notna()&~R0.espec.isin(['pre_tendencia','placebo_expo_aluguel','principal','primeiro_filho'])&~R0.espec.str.startswith(('regiao','renda','idade'))]; print('variacoes de robustez',g.espec.nunique()); print(g.groupby('janela').agg(neg=('coef',lambda x:(x<0).mean()),p10=('p_ri',lambda x:(x<.1).mean())))
print('total testes',R0.p_ri.notna().sum(),'p<0,05:',(R0.p_ri<.05).sum())
# 4 MCMV: pre-tendencia conjunta e soma dos efeitos
y=duckdb.sql(f"select mun,year(mes)::int ano,sum(n)/sum(e) y from '{P}/painel_n.parquet' where e>0 group by 1,2").df().sort_values(['mun','ano']); y['dy']=y.groupby('mun').y.diff()
q=mc.merge(c[['dom2010']].reset_index(),on='mun'); 
for v,mx in(('uh_ogu_entregue',2021),('uh_fgts',2023)):
    q['f']=q[v]/q.dom2010*100; q['f']=q.f.clip(upper=q.f[q.f>0].quantile(.995)); fl=q.set_index(['mun','ano']).f; d=y.merge(c[['uf','w']].reset_index(),on='mun'); d=d[d.ano.between(2004,mx)]; xs=[]
    for k in range(-3,5): d[f'f{k}']=fl.reindex(pd.MultiIndex.from_arrays([d.mun,d.ano-k])).fillna(0).values; xs.append(f'f{k}')
    d=d.dropna(); d['ua']=d.uf+d.ano.astype(str); A=d[['dy']+xs].values; W=d.w.values; ix=pd.factorize(d.ua)[0]
    for j in range(A.shape[1]): A[:,j]=A[:,j]-(np.bincount(ix,W*A[:,j])/np.bincount(ix,W))[ix]
    Xx,yy=A[:,1:],A[:,0]; iv=np.linalg.inv((Xx*W[:,None]).T@Xx); bt=iv@((Xx*W[:,None]).T@yy); u=yy-Xx@bt; gi=pd.factorize(d.mun)[0]; G=np.zeros((gi.max()+1,8)); np.add.at(G,gi,Xx*(W*u)[:,None]); V=iv@(G.T@G)@iv
    L=bt[:3]; print(v,'leads conjuntos: qui2 p=',round(stats.chi2.sf(L@np.linalg.solve(V[:3,:3],L),3),5),'soma leads',round(L.sum(),5),'soma efeitos 0..4',round(bt[3:].sum(),5),'ep',round(np.sqrt(V[3:,3:].sum()),5))
# 5 ciclos
t=pd.read_parquet(P/'tx_nac_n.parquet'); t['mes']=pd.to_datetime(t.mes); tf=(t.groupby('mes').t.sum()*60).rolling(12).mean(); cy=[]
for n,a,z in(('Corte 2009','2008-12','2009-08'),('Alta 2010-11','2010-04','2011-08'),('Corte 2011-12','2011-08','2012-10'),('Alta 2013-15','2013-04','2015-07'),('Corte 2016-20','2016-10','2020-08'),('Alta 2021-22','2021-03','2022-08'),('Corte 2023-24','2023-08','2024-05'),('Alta 2024-25','2024-09','2025-06')):
    a,z=map(pd.Timestamp,(a,z)); f=lambda q:tf.get(q,np.nan); cy.append(dict(ciclo=n,selic_ini=ma.meta[a],selic_fim=ma.meta[z],tft_12m_antes=f(a),tft_24m_depois_do_fim=f(z+pd.DateOffset(months=24)),var_pct=(f(z+pd.DateOffset(months=24))/f(a)-1)*100))
cy=pd.DataFrame(cy); cy.to_csv(T/'ciclos.csv',index=False); print(cy.round(3).to_string())
q=duckdb.sql(f"select mun,year(mes)::int ano,sum(n)::int n,sum(n)/sum(e) r from '{P}/painel_n.parquet' where mun in ({','.join(map(str,M.CAP))}) and year(mes) in (2005,2015,2025) group by 1,2").df(); an=t.groupby('mes').t.sum()*60; an=an.groupby(an.index.year).mean(); q['tft']=q.r*q.ano.map(an); q=q.pivot(index='mun',columns='ano',values='tft').join(M.mun.nome).set_index('nome'); q['var_05_25_%']=(q[2025]/q[2005]-1)*100; q.round(3).to_csv(T/'capitais_tft.csv'); print(q.round(2).to_string())
