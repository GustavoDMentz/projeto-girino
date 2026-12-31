"""Reestima MCMV e robustez da exposicao com Bolsa Familia e creches. Ver docs/plano_adendo_transferencias.md. Uso: mcmv | exposicao"""
import sys,importlib,numpy as np,pandas as pd,duckdb; from scipy import stats; from lib import *
M=importlib.import_module('08_modelos'); ma=M.ma; c=M.covar(); c=c[c.dom2010>0]
bf=pd.read_parquet(P/'bolsa_familia.parquet'); cr=pd.read_parquet(P/'creche.parquet')
def largura(d,v): w=d.pivot(index='mun',columns='ano',values=v).reindex(c.index); return w.div(c.dom2010,axis=0)
BF=largura(bf,'fam')*100; BFV=largura(bf,'val'); CR=(largura(cr,'creche')*100).fillna(0)
def fe(d,y,xs,tempo,w,ent='mun',n_leads=0):
    """EF (projecao alternada), EP por municipio; devolve tabela, p conjunto dos avancos e soma dos demais"""
    d=d.dropna(subset=[y]+xs); W=d[w].values.astype(float) if w else np.ones(len(d)); A=d[[y]+xs].values.astype(float); ids=[pd.factorize(d[k])[0] for k in([ent,tempo] if ent else [tempo])]
    for _ in range(400):
        A0=A.copy()
        for i in ids:
            s=np.bincount(i,W)
            for j in range(A.shape[1]): A[:,j]-=(np.bincount(i,W*A[:,j])/s)[i]
        if abs(A-A0).max()<1e-9: break
    X=A[:,1:]; iv=np.linalg.inv((X*W[:,None]).T@X); b=iv@((X*W[:,None]).T@A[:,0]); u=A[:,0]-X@b; g=pd.factorize(d.mun)[0]; G=np.zeros((g.max()+1,X.shape[1])); np.add.at(G,g,X*(W*u)[:,None]); V=iv@(G.T@G)@iv; se=np.sqrt(np.diag(V)); pj=np.nan
    if n_leads: L=b[:n_leads]; pj=stats.chi2.sf(L@np.linalg.solve(V[:n_leads,:n_leads],L),n_leads)
    return pd.DataFrame(dict(var=xs,coef=b,ep=se,p=2*stats.norm.sf(abs(b/se)),n=len(d),mun=g.max()+1)),pj,b[n_leads:n_leads+5].sum(),np.sqrt(V[n_leads:n_leads+5,n_leads:n_leads+5].sum())
def mcmv():
    y=duckdb.sql(f"select mun,year(mes)::int ano,sum(n) n,sum(e) e,sum(n_j) nj,sum(e_j) ej,sum(n1) n1,sum(e1) e1 from '{P}/painel_n.parquet' group by 1,2").df(); m=pd.read_parquet(P/'mcmv.parquet'); d=y[y.mun.isin(c.index)].merge(c[['uf','w','dom2010']].reset_index(),on='mun'); d=d[d.w>0]; d['y']=d.n/d.e; d['yj']=d.nj/d.ej
    lag=lambda T,k:T.stack().reindex(pd.MultiIndex.from_arrays([d.mun,d.ano-k])).values
    for k in(1,2): d[f'bf{k}']=lag(BF,k); d[f'bfv{k}']=lag(BFV,k); d[f'cr{k}']=lag(CR,k)
    fx={}
    for v in('uh_ogu_entregue','uh_fgts'):
        T=m.pivot(index='mun',columns='ano',values=v).reindex(index=c.index,columns=range(1999,2030)).fillna(0).div(c.dom2010,axis=0)*100; q=np.quantile(T.values[T.values>0],.995); T=T.clip(upper=q); T.columns.name='ano'; d['ac_'+v]=lag(T.cumsum(axis=1),1)
        for k in range(-3,5): d[f'{v}_{k}']=lag(T,k)
    d['ua']=d.uf+d.ano.astype(str); d=d.sort_values(['mun','ano']); d['dy']=d.groupby('mun').y.diff()
    for x in('bf1','bf2','bfv1','cr1','cr2'): d['d'+x]=d.groupby('mun')[x].diff()
    o=[]; J=[]
    for v,mx in(('uh_ogu_entregue',2022),('uh_fgts',2025)):
        full=d[d.ano.between(2005,mx)]; com=full[full.ano>=2009].dropna(subset=['bf2','cr2','bfv1'])
        for rot,z,xs,t,w in[('original_2005+',full,[],'ua','w'),('+BF_2005+',full,['bf1'],'ua','w'),('amostra_comum_sem_ctrl',com,[],'ua','w'),('+BF',com,['bf1'],'ua','w'),('+creche',com,['cr1'],'ua','w'),('+BF+creche',com,['bf1','cr1'],'ua','w'),('+BF+creche_def2',com,['bf2','cr2'],'ua','w'),('+BFvalor+creche_sem2020_21',com[~com.ano.isin([2021,2022])],['bfv1','cr1'],'ua','w'),('+BF+creche_nao_pond',com[com.w>=2500],['bf1','cr1'],'ua',None),('+BF+creche_fe_ano',com,['bf1','cr1'],'ano','w'),('sem_ctrl_fe_ano',com,[],'ano','w')]:
            r,*_=fe(z,'y',['ac_'+v]+xs,t,w); r['espec']=rot; r['trat']=v; o.append(r)
        r,*_=fe(com,'yj',['ac_'+v,'bf1','cr1'],'ua','w'); r['espec']='15_24_+BF+creche'; r['trat']=v; o.append(r)
        fl=[f'{v}_{k}' for k in range(-3,5)]; z0=d[d.ano.between(2005,mx-1 if 'ogu' in v else 2023)].dropna(subset=['dbf1'])
        for rot,z,xs in(('sem_ctrl_2006+',z0,[]),('+BF_2006+',z0,['dbf1']),('sem_ctrl_comum',z0[z0.ano>=2009].dropna(subset=['dcr1']),[]),('+BF+creche',z0[z0.ano>=2009].dropna(subset=['dcr1']),['dbf1','dcr1'])):
            r,pj,so,ep=fe(z,'dy',fl+xs,'ua','w',ent=None,n_leads=3); J.append(dict(trat=v,espec=rot,p_avancos=pj,soma_0a4=so,ep=ep,p_soma=2*stats.norm.sf(abs(so/ep)),n=len(z)))
    o=pd.concat(o); o.to_csv(T_/'mcmv_transferencias.csv',index=False); J=pd.DataFrame(J); J.to_csv(T_/'mcmv_transferencias_avancos.csv',index=False)
    print(o[['trat','espec','var','coef','ep','p','n','mun']].round(5).to_string(index=False)); print(J.round(5).to_string(index=False))
    # quanto MCMV anda junto com BF/creche
    z=d[d.ano.between(2009,2022)]; print(fe(z,'ac_uh_ogu_entregue',['bf1','cr1'],'ua','w')[0].round(4).to_string())
T_=T
def exposicao():
    N,E=matriz('n'); k=c.loc[c.index.intersection(N.index)].copy(); k['bf0']=BF[[2004,2005]].mean(axis=1); k['cr0']=CR[2007]; k=k.dropna(subset=['bf0']); S=ma.s_focus.fillna(0); S[S.index<'2006-01-01']=np.nan; sw=ma.s_swap.fillna(0); sw[(sw.index<'2001-06-01')|(sw.index>'2019-09-01')]=np.nan
    i,e,X,w,sd=M.desenho(k); print('municipios',len(i),'corr parcial expo~bf0,cr0',[round(float((w*resid(e,X,w)*resid(k[v].values.astype(float),X,w)).sum()/np.sqrt((w*resid(e,X,w)**2).sum()*(w*resid(k[v].values.astype(float),X,w)**2).sum())),3) for v in('bf0','cr0')])
    pz=lambda v:(v-np.average(v,weights=w))/np.sqrt(np.average((v-np.average(v,weights=w))**2,weights=w))
    def serie(q,N,E,extra=('bf0','cr0'),**kw): ii,ee,XX,ww,_=M.desenho(q,**kw); XX=np.column_stack([XX]+[q.loc[ii,v].values.astype(float) for v in extra]); Y=N.loc[ii]/E.loc[ii].where(E.loc[ii]>0); return inclinacoes(Y,ee,XX,ww)
    def variavel(N,E,usa): # controles do ano anterior, regressao separada por mes
        r={}; Y=N.loc[i]/E.loc[i].where(E.loc[i]>0)
        for t in Y.columns:
            a=t.year-1; Z=[BF.loc[i,a].values] if a in BF else None
            if Z is None or ('cr' in usa and a not in CR): continue
            if 'cr' in usa: Z.append(CR.loc[i,a].values)
            Z=np.column_stack(Z); Z=np.where(np.isnan(Z),np.nanmean(Z,axis=0),Z); r[t]=inclinacoes(Y[[t]],e,np.column_stack([X,Z]),w).iloc[0]
        return pd.Series(r)
    out=[]; b0=serie(k,N,E,()); b1=serie(k,N,E); go=lambda b,s,n,**kw: out.extend(M.estima(b,s,n,**kw))
    go(b0,S,'sem_ctrl_mesma_amostra'); go(serie(k,N,E,('bf0',)),S,'+BF_pre'); go(b1,S,'+BF+creche_pre'); go(variavel(N,E,'bf'),S,'+BF_defasado',ini='2007-01'); go(b0,S,'sem_ctrl_desde_2007',ini='2007-01'); go(variavel(N,E,'bf,cr'),S,'+BF+creche_defasados',ini='2010-01'); go(b0,S,'sem_ctrl_desde_2010',ini='2010-01')
    go(b1,sw,'swap_+BF+creche_pre',ini='2002-01'); go(b1,S,'sem_pandemia_+pre',excl=('2020-03-01','2022-06-01')); go(b1,S,'ate_2019_+pre',fim='2019-12')
    for n,q in(('sem_capitais',k[~k.index.isin(M.CAP)]),('sem_mun_200mil',k[k.pop2000<200000]),('sul_sudeste_co',k[k.regiao.isin(['S','SE','CO'])]),('sem_SP',k[k.uf!='SP'])): go(serie(q,N,E),S,n+'_+pre')
    go(serie(k[k.w>=2500],N,E,peso=False),S,'nao_ponderado_+pre'); go(serie(k,N,E,exp='pagando2010'),S,'censo2010_+pre'); go(serie(k,N,E,exp='aluguel2000',ctrl=('lpop','urb2000','lrenda','pagando2000')),S,'placebo_aluguel_+pre')
    N1,E1=matriz('n','n1','e1'); go(serie(k,N1,E1),S,'primeiro_filho_+pre',ini='2012-01'); Nc,Ec=matriz('c'); go(serie(k,Nc.loc[:,:'2025-01-01'],Ec.loc[:,:'2025-01-01']),S,'concepcao_+pre',fim='2024-12')
    # a cobertura de BF como 'exposicao': o choque atua por esse canal?
    ii=i; Xb=np.column_stack([X,k.pagando2000.values,k.cr0.values]); go(inclinacoes(N.loc[ii]/E.loc[ii],pz(k.bf0.values),Xb,w),S,'expo_BF_pre')
    for h in((-12,-7),(-6,-1)):
        D=pd.DataFrame({'y':b1.rolling(6).mean().shift(-h[1])-b1.rolling(12).mean().shift(13),'s':S.reindex(b1.index),'c':1.,'t':np.arange(len(b1))/120.}).join(pd.DataFrame({f'm{q}':(b1.index.month==q)*1. for q in range(1,12)},index=b1.index)).loc['2006':].dropna(); yy=D.pop('y').values; p,s_=ri(D.values,yy); out.append(dict(espec='pre_tendencia_+pre',janela=f'{h[0]}..{h[1]}',coef=np.linalg.lstsq(D.values,yy,rcond=None)[0][0],ep_ri=s_,p_ri=p,n_meses=len(yy)))
    o=pd.DataFrame(out); q=o.p_ri.notna(); o.loc[q,'q_bh']=bh(o.loc[q,'p_ri']); o.to_csv(T/'exposicao_transferencias.csv',index=False)
    a=o[~o.espec.str.startswith('pre_')]; print((a.pivot(index='espec',columns='janela',values='coef')*100).round(3).loc[a.espec.unique(),list(JAN)].to_string()); print(a.pivot(index='espec',columns='janela',values='p_ri').round(3).loc[a.espec.unique(),list(JAN)].to_string()); print(o[o.espec.str.startswith('pre_')][['janela','coef','p_ri']].to_string()); print('min q',o.q_bh.min(),'p<.05',(o.p_ri<.05).sum(),'de',q.sum()); print('ep_ri 13-24',o[o.janela=='13-24'].set_index('espec').ep_ri.mul(100).round(3).to_dict())
if __name__=='__main__': {'mcmv':mcmv,'exposicao':exposicao}[sys.argv[1]]()
