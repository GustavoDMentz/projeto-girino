"""Modelos. Etapas: exposicao | cidades | mcmv | nacional (podem rodar em paralelo)."""
import sys,numpy as np,pandas as pd,json,duckdb
from lib import *
ma=pd.read_parquet(P/'macro_mensal.parquet').set_index('mes'); mun=pd.read_parquet(P/'municipios.parquet').set_index('mun')
CAP=[110020,120040,130260,140010,150140,160030,172100,211130,221100,230440,240810,250750,261160,270430,280030,292740,310620,320530,330455,355030,410690,420540,431490,500270,510340,520870,530010]
def covar():
    c=pd.read_parquet(P/'censo_mun.parquet').set_index('mun'); c=c.join(mun[['uf','regiao','rgi']],how='inner')
    e=pd.read_parquet(P/'estban.parquet'); e=e[e.ano.between(2004,2005)].groupby('mun').imob.mean(); po=pd.read_parquet(P/'pop_total.parquet').pivot(index='mun',columns='ano',values='pop_total')
    c['pop2000']=po[2000]; c['estban_pc']=np.log1p(e.reindex(c.index).fillna(0)/po[2005].reindex(c.index)); f=pd.read_parquet(P/'pop_fem.parquet'); c['w']=f[(f.ano==2010)&f.idade.between(15,49)].groupby('mun').mulheres.sum()
    p=pd.read_parquet(P/'pib_mun.parquet'); c['pibpc']=np.log(p[p.ano==2002].set_index('mun').pib/po[2002]); return c.dropna(subset=['pagando2000','renda2000','urb2000','pop2000','w'])
def desenho(c,exp='pagando2000',uf=True,peso=True,ctrl=('lpop','urb2000','lrenda','aluguel2000')):
    c=c.dropna(subset=[exp]).copy(); c['lpop']=np.log(c.pop2000); c['lrenda']=np.log(c.renda2000); w=c.w.values.astype(float) if peso else np.ones(len(c)); X=np.column_stack([np.ones(len(c))]+[c[k] for k in ctrl if k!=exp])
    if uf: X=np.c_[X,pd.get_dummies(c.uf).values[:,1:].astype(float)]
    e=c[exp].values.astype(float); m=np.average(e,weights=w); sd=np.sqrt(np.average((e-m)**2,weights=w)); return c.index,(e-m)/sd,X,w,sd
def estima(b,choque,rot,B=1999,**k):
    o=[]
    for j,h in JAN.items():
        try: co,se,n,X,y=lp(b,choque,h,**k)
        except Exception as x: print(rot,j,x); continue
        p,sdri=ri(X,y,B); nz=int((abs(X[:,0])>1e-9).sum()); o.append(dict(espec=rot,janela=j,coef=co,ep_hac=se,ep_ri=sdri,p_ri=p,p_hac=2*(1-__import__('scipy.stats').stats.norm.cdf(abs(co/se))),n_meses=n,choques_nao_nulos=nz,mde80=2.8*sdri))
    return o
def exposicao():
    c=covar(); N,E=matriz('n'); c=c.loc[c.index.intersection(N.index)]; S=ma.s_focus.fillna(0); S[S.index<'2006-01-01']=np.nan; out=[]; ser={}
    def b_de(c2,N,E,**k):
        i,e,X,w,sd=desenho(c2,**k); Y=N.loc[i]/E.loc[i].where(E.loc[i]>0); return inclinacoes(Y,e,X,w),sd
    b,sd=b_de(c,N,E); ser['principal']=b; print('sd exposicao',sd,'municipios',len(c)); out+=estima(b,S,'principal')
    # 1o estagio na mesma amostra: variacao acumulada da Selic e juros imobiliario ate 12m por 1pp de surpresa
    for v in('selic','tx_imob'):
        r=lp(ma[v].ffill(limit=1),S,(9,12),fim='2025-01'); out.append(dict(espec=f'1o_estagio_{v}',janela='9-12',coef=r[0],ep_hac=r[1],n_meses=r[2]))
    # heterogeneidade
    for nm,nu,de in(('idade_15_24','n_j','e_j'),('idade_25_34','n_m','e_m'),('idade_35_49','n_v','e_v'),('primeiro_filho','n1','e1')):
        Nh,Eh=matriz('n',nu,de); b,_=b_de(c,Nh,Eh); ser[nm]=b; out+=estima(b,S,nm,ini='2012-01' if nm=='primeiro_filho' else '2006-01')
    for rg in('N','NE','SE','S','CO'): b,_=b_de(c[c.regiao==rg],N,E); out+=estima(b,S,'regiao_'+rg)
    q=c.renda2000.rank(pct=True)
    for nm,m in(('renda_baixa',q<=1/3),('renda_media',(q>1/3)&(q<=2/3)),('renda_alta',q>2/3)): b,_=b_de(c[m],N,E); out+=estima(b,S,nm)
    # robustez
    R_=dict(nao_ponderado=dict(peso=False),sem_controles=dict(ctrl=(),uf=False),sem_uf=dict(uf=False),expo_estban=dict(exp='estban_pc'),expo_censo2010=dict(exp='pagando2010'),placebo_expo_aluguel=dict(exp='aluguel2000',ctrl=('lpop','urb2000','lrenda','pagando2000')))
    for nm,k in R_.items(): cc=c[c.w>=2500] if nm=='nao_ponderado' else c; b,_=b_de(cc,N,E,**k); ser[nm]=b; out+=estima(b,S,nm)
    b=ser['principal']
    sw=ma.s_swap.copy(); sw=sw.fillna(0); sw[(sw.index<'2001-06-01')|(sw.index>'2019-09-01')]=np.nan; out+=estima(b,sw,'choque_swap',ini='2002-01')
    mdm=pd.read_csv(P/'copom_choques.csv',parse_dates=['data']); mm=mdm.groupby(mdm.data.dt.to_period('M').dt.to_timestamp()).s_focus_media.sum(min_count=1).reindex(ma.index).fillna(0); mm[mm.index<'2006-01-01']=np.nan; out+=estima(b,mm,'choque_focus_media')
    s0=S.copy(); s0[abs(s0)>.3]=0; out+=estima(b,s0,'sem_tres_maiores_choques')
    out+=estima(b,S,'sem_pandemia',excl=('2020-03-01','2022-06-01')); out+=estima(b,S,'sem_tendencia',trend=False); out+=estima(b,S,'pre2016_sem_zika',fim='2012-12')
    b2,_=b_de(c[~c.index.isin(CAP)],N,E); out+=estima(b2,S,'sem_capitais'); b2,_=b_de(c[c.pop2000<200000],N,E); out+=estima(b2,S,'sem_mun_200mil'); b2,_=b_de(c[c.regiao.isin(['S','SE','CO'])],N,E); out+=estima(b2,S,'sul_sudeste_co')
    Ef=E.copy(); Ef[:]=E.values/ duckdb.sql(f"select mun,mes,w from '{P}/painel_n.parquet'").df().assign(mes=lambda q:pd.to_datetime(q.mes)).pivot(index='mun',columns='mes',values='w').loc[E.index].values
    w10=c.w.reindex(E.index); b2,_=b_de(c,N,Ef.mul(w10,axis=0)); out+=estima(b2,S,'denominador_fixo_2010')
    Nc,Ec=matriz('c'); b2,_=b_de(c,Nc.loc[:,:'2025-01-01'],Ec.loc[:,:'2025-01-01']); ser['concepcao']=b2; out+=estima(b2,S,'data_concepcao',fim='2024-12')
    # antecipacao/pre-tendencia: janela ANTERIOR ao choque
    for h in((-12,-7),(-6,-1)):
        sl=S.shift(-0); y=b.rolling(6).mean().shift(-h[1]); D=pd.DataFrame({'y':y-b.rolling(12).mean().shift(13),'s':S.reindex(b.index),'c':1.,'t':np.arange(len(b))/120.}).join(pd.DataFrame({f'm{k}':(b.index.month==k)*1. for k in range(1,12)},index=b.index)).loc['2006':].dropna()
        yy=D.pop('y').values; X=D.values; bt,*_=np.linalg.lstsq(X,yy,rcond=None); p,sr=ri(X,yy); out.append(dict(espec='pre_tendencia',janela=f'{h[0]}..{h[1]}',coef=bt[0],ep_ri=sr,p_ri=p,n_meses=len(yy)))
    o=pd.DataFrame(out); m=o.p_ri.notna()&~o.espec.isin(['pre_tendencia']); o.loc[m,'q_bh_todas']=bh(o.loc[m,'p_ri']); k=o.espec=='principal'; o.loc[k,'q_bh_principal']=bh(o.loc[k,'p_ri']); o['sd_expo']=sd; o.to_csv(T/'exposicao_choque.csv',index=False)
    pd.DataFrame(ser).to_csv(T/'inclinacoes_mensais.csv')
    # placebo geografico: exposicao embaralhada dentro da UF; e retirar uma UF por vez
    g=np.random.default_rng(3); i,e,X,w,_=desenho(c); Y=(N.loc[i]/E.loc[i]).fillna(1); uf=c.loc[i].uf.values; pl=[]
    for _ in range(300):
        ep=e.copy()
        for u in np.unique(uf): j=np.where(uf==u)[0]; ep[j]=ep[g.permutation(j)]
        bb=inclinacoes(Y,ep,X,w); pl.append([lp(bb,S,h)[0] for h in JAN.values()])
    pl=np.array(pl); ob=np.array([lp(ser['principal'],S,h)[0] for h in JAN.values()]); pd.DataFrame(dict(janela=list(JAN),coef=ob,p_placebo_geo=(1+(abs(pl)>=abs(ob)).sum(0))/301,sd_placebo=pl.std(0))).to_csv(T/'placebo_geografico.csv',index=False)
    lo=[]
    for u in np.unique(uf): m=c.uf!=u; bb,_=b_de(c[m],N,E); lo.append(dict(uf=u,**{j:lp(bb,S,h)[0] for j,h in JAN.items()}))
    pd.DataFrame(lo).to_csv(T/'jackknife_uf.csv',index=False)
    print(o[['espec','janela','coef','ep_hac','ep_ri','p_ri','q_bh_todas','n_meses','choques_nao_nulos']].round(4).to_string())
def cidades():
    a=pd.read_parquet(P/'acessibilidade.parquet'); a['t']=pd.PeriodIndex(a.tri,freq='Q')
    p=duckdb.sql(f"select mun,date_trunc('quarter',mes)::date q,sum(n) n,sum(e) e,sum(n1) n1,sum(e1) e1,sum(n_j) nj,sum(e_j) ej,sum(n_m) nm,sum(e_m) em,sum(n_v) nv,sum(e_v) ev from '{P}/painel_c.parquet' where mes<date '2025-01-01' group by 1,2").df(); p['t']=pd.PeriodIndex(p.q,freq='Q')
    c=covar(); a['lp']=np.log(a.venda_m2/a.ip); a['la']=np.log(a.aluguel_m2/a.ip); a['lr']=np.log(a.renda_real); a=a.sort_values(['mun','t']); full=[]
    for m,g in a.groupby('mun'):
        g=g.set_index('t').reindex(pd.period_range('2008Q1','2026Q4',freq='Q')); g['mun']=m
        for v in('lp','la','esf','esf_aluguel','lr','desemp'): r=g[v].rolling(4,min_periods=4).mean(); g[v+'_l']=r.shift(1); g[v+'_l2']=r.shift(5); g[v+'_f']=r.shift(-5)
        full.append(g.reset_index(names='t'))
    d=pd.concat(full)[['mun','t']+[v+s for v in('lp','la','esf','esf_aluguel','lr','desemp') for s in('_l','_l2','_f')]+['selic','tx_imob']].merge(p,on=['mun','t']).merge(c[['prop2010','aluguel2010','regiao','uf']].reset_index(),on='mun')
    for y,(n,e) in dict(y=('n','e'),y1=('n1','e1'),yj=('nj','ej'),ym=('nm','em'),yv=('nv','ev')).items(): d[y]=np.log(d[n]/d[e])
    d['own']=(d.prop2010-d.prop2010.mean())*10; d['lp_own']=d.lp_l*d.own; d['tt']=d.t.astype(str); d['rt']=d.regiao+d.tt; d['lin']=0.; o=[]
    def go(rot,y,x,tempo='tt',w='e',dd=d):
        r=twfe(dd,y,x,'mun',tempo,w); r['espec']=rot; r['y']=y; o.append(r)
    go('preco','y',['lp_l']); go('preco_reg_x_tempo','y',['lp_l'],'rt'); go('preco_nao_pond','y',['lp_l'],w=None); go('preco_defasagem_longa','y',['lp_l','lp_l2']); go('preco_antecipacao','y',['lp_l','lp_f'])
    go('preco_x_proprietarios','y',['lp_l','lp_own']); go('preco_x_propriet_reg_tempo','y',['lp_l','lp_own'],'rt')
    for y in('yj','ym','yv'): go('preco_'+y,y,['lp_l'])
    go('preco_1o_filho','y1',['lp_l'],dd=d[d.t>='2012Q1']); go('aluguel','y',['la_l']); go('aluguel_reg_x_tempo','y',['la_l'],'rt'); go('preco_sem_pandemia','y',['lp_l'],dd=d[~d.t.between(pd.Period('2020Q1'),pd.Period('2021Q4'))])
    k=d[d.mun.isin(CAP)]; go('cap_preco','y',['lp_l'],dd=k); go('cap_esforco','y',['esf_l'],dd=k); go('cap_esforco_ctrl','y',['esf_l','lr_l','desemp_l'],dd=k); go('cap_aluguel_renda','y',['esf_aluguel_l'],dd=k); go('cap_renda_desemp','y',['lr_l','desemp_l'],dd=k)
    # tendencia linear por cidade
    z=d.dropna(subset=['lp_l']).copy(); z['k']=z.t.apply(lambda q:q.ordinal).astype(float)
    for v in('y','lp_l'): z[v]=z.groupby('mun',group_keys=False).apply(lambda g:g[v]-np.polyval(np.polyfit(g.k,g[v],1),g.k),include_groups=False)
    go('preco_tendencia_cidade','y',['lp_l'],dd=z)
    # diferencas de 4 trimestres
    z=d.sort_values(['mun','t']).copy()
    for v in('y','lp_l','la_l'): z[v]=z.groupby('mun')[v].diff(4)
    go('preco_dif_anual','y',['lp_l'],dd=z); go('aluguel_dif_anual','y',['la_l'],dd=z)
    # horse race esforco x selic (sem FE de tempo: apenas associacao; EP agrupado no tempo)
    z=k.dropna(subset=['esf_l']).copy(); z['selic_l']=z.t.map(ma.selic.groupby(ma.index.to_period('Q')).mean().rolling(4).mean().shift(1)); z['um']=1; z['ano']=z.t.dt.year; z['k']=(z.t.apply(lambda q:q.ordinal)-200)/40.
    tn=pd.read_parquet(P/'tx_nac_c.parquet'); tn['mes']=pd.to_datetime(tn.mes); tn=np.log(tn.groupby(['mes','fx']).t.sum().groupby('mes').sum()*60).pipe(lambda s:s.groupby(s.index.to_period('Q')).mean()); z['yabs']=z.y+z.t.map(tn)
    for q in range(1,4): z[f'q{q}']=(z.t.dt.quarter==q)*1.
    B=['k','q1','q2','q3']; res=[]
    for nm,x in(('so_selic',['selic_l']),('so_esforco',['esf_l']),('ambos',['selic_l','esf_l'])):
        r=twfe(z,'yabs',x+B,'mun','um','e',cl='ano'); zz=z.dropna(subset=['esf_l','selic_l','yabs']); W=zz.e.values; dm=lambda v:v-np.bincount(pd.factorize(zz.mun)[0],W*v)[pd.factorize(zz.mun)[0]]/np.bincount(pd.factorize(zz.mun)[0],W)[pd.factorize(zz.mun)[0]]
        yd=dm(zz.yabs.values); Xd=np.column_stack([dm(zz[v].values.astype(float)) for v in x+B]); bt=np.linalg.lstsq(Xd*np.sqrt(W)[:,None],yd*np.sqrt(W),rcond=None)[0]; r['r2_within']=1-(W*(yd-Xd@bt)**2).sum()/(W*yd**2).sum(); r['espec']='corrida_'+nm; r['y']='log TFT-equivalente'; res.append(r)
    o+=res; o=pd.concat(o); o.to_csv(T/'cidades_precos.csv',index=False); print(o[['espec','y','var','coef','ep','p','ic_inf','ic_sup','n','grupos','r2_within']].round(4).to_string()); d.drop(columns=['t','q']).to_parquet(P/'painel_cidades.parquet')
def mcmv():
    c=covar(); y=duckdb.sql(f"select mun,year(mes)::int ano,sum(n) n,sum(e) e,sum(n1) n1,sum(e1) e1,sum(n_j) nj,sum(e_j) ej from '{P}/painel_n.parquet' group by 1,2").df(); m=pd.read_parquet(P/'mcmv.parquet')
    g=pd.MultiIndex.from_product([c.index,range(2000,2029)],names=['mun','ano']); m=m.set_index(['mun','ano']).reindex(g).fillna(0).reset_index().merge(c[['dom2010','uf','regiao','w']].reset_index(),on='mun'); m=m[m.dom2010>0]
    for v in('uh_fgts','uh_far','uh_ogu_entregue'): m[v]=(m[v]/m.dom2010*100).clip(upper=m.loc[m[v]>0,v].div(m.dom2010).mul(100).quantile(.995)); m['ac_'+v]=m.groupby('mun')[v].cumsum()
    for v in('ac_uh_fgts','ac_uh_ogu_entregue'):
        for k in(-3,-2,-1,1,2,3,4,5): m[f'{v}_L{k}']=m.groupby('mun')[v].shift(k)
    d=y.merge(m,on=['mun','ano']); d['y']=d.n/d.e; d['y1']=d.n1/d.e1; d['yj']=d.nj/d.ej; d=d[d.ano.between(2004,2025)]; d['ua']=d.uf+d.ano.astype(str); d=d[d.w>0]; o=[]
    def go(rot,y,x,dd=d,w='w',t='ua'): r=twfe(dd,y,x,'mun',t,w); r['espec']=rot; r['y']=y; o.append(r)
    for v,n in(('ac_uh_ogu_entregue','faixa1_entregue'),('ac_uh_fgts','fgts_contratado')):
        dd=d[d.ano<=2022] if 'ogu' in v else d
        go(n,'y',[v+'_L1'],dd); go(n+'_nao_pond','y',[v+'_L1'],dd[dd.w>=2500],None); go(n+'_1o_filho','y1',[v+'_L1'],dd[dd.ano>=2012]); go(n+'_15_24','yj',[v+'_L1'],dd); go(n+'_fe_ano_apenas','y',[v+'_L1'],dd,t='ano')
        # diferencas: fluxo de unidades com avancos e defasagens
        f=v.replace('ac_',''); z=d.sort_values(['mun','ano']).copy(); z['dy']=z.groupby('mun').y.diff(); fl=m.set_index(['mun','ano'])[f]; xs=[]
        for k in(-3,-2,-1,0,1,2,3,4): z[f'f{k}']=fl.reindex(pd.MultiIndex.from_arrays([z.mun,z.ano-k])).values; xs.append(f'f{k}')
        z=z[z.ano<=(2021 if 'ogu' in v else 2023)]; r=twfe(z,'dy',xs,'uf','ua','w',cl='mun'); r['espec']=n+'_dif_leads_lags'; r['y']='dy'; o.append(r)
        # tendencia municipal linear pre-programa como controle (extrapolada)
        pre=y[y.ano.between(2000,2008)].assign(v=lambda q:q.n/q.e).pivot(index='mun',columns='ano',values='v'); sl=((pre.sub(pre.mean(axis=1),axis=0))*(np.arange(2000,2009)-2004)).sum(axis=1)/60; z=dd.copy(); z['y']=z.y-z.mun.map(sl)*(z.ano-2008); go(n+'_tend_pre_extrap','y',[v+'_L1'],z)
    r=pd.concat(o); r.to_csv(T/'mcmv.csv',index=False); print(r[['espec','var','coef','ep','p','n','grupos']].round(5).to_string())
    # descontinuidade em 50 mil hab. (pop. TCU 2009)
    import zipfile; q=pd.read_csv(zipfile.ZipFile(R/'data/raw/pop/POPTBR09.zip').open('POPTBR09.csv')); q.columns=['mun','ano','pop'][:len(q.columns)]; q['mun']=q.mun.astype(str).str[:6].astype(int); q=q.set_index('mun')['pop']
    a=m[m.ano.between(2009,2014)].groupby('mun')[['uh_far','uh_fgts']].sum(); Yp=y.assign(v=lambda s:s.n/s.e).pivot(index='mun',columns='ano',values='v'); a['dy']=Yp[range(2013,2020)].mean(axis=1)-Yp[range(2005,2009)].mean(axis=1); a['pre']=Yp[range(2005,2009)].mean(axis=1)-Yp[range(2001,2005)].mean(axis=1); a['x']=(q.reindex(a.index)-50000)/1000; a=a.join(c[['w','lr' if 'lr' in c else 'renda2000']]); rd=[]
    for bw in(10,15,20):
        for v in('uh_far','uh_fgts','dy','pre'):
            z=a[a.x.abs()<bw].dropna(); k=1-z.x.abs()/bw; X=np.column_stack([np.ones(len(z)),z.x>=0,z.x,z.x*(z.x>=0)]).astype(float); A=np.linalg.inv((X*k.values[:,None]).T@X); bt=A@(X*k.values[:,None]).T@z[v].values; u=z[v].values-X@bt; V=A@((X*(k.values*u)[:,None]).T@(X*(k.values*u)[:,None]))@A; rd.append(dict(banda_mil=bw,var=v,salto=bt[1],ep=V[1,1]**.5,t=bt[1]/V[1,1]**.5,n=len(z),n_dir=int((z.x>=0).sum())))
    rd=pd.DataFrame(rd); h=np.histogram(a.x.dropna(),bins=np.arange(-10,11,2))[0]; rd.to_csv(T/'rd_50mil.csv',index=False); print(rd.round(4).to_string()); print('densidade 40-60 mil por 2 mil hab',h)
def nacional():
    import statsmodels.api as sm; from statsmodels.tsa.stattools import adfuller
    t=pd.read_parquet(P/'tx_nac_n.parquet'); t['mes']=pd.to_datetime(t.mes); tft=(t.groupby('mes').t.sum()*60); a=tft.groupby(tft.index.year).mean(); M=ma.copy(); o=[]
    y=np.log(tft); s=M.selic.reindex(y.index)
    for nm,Y,X in(('niveis: log TFT ~ Selic t-12',y,s.shift(12)),('niveis + tendencia + mes',y,s.shift(12)),('dif. 12m: dlogTFT ~ dSelic t-12',y.diff(12),s.diff(12).shift(12)),('dif. 12m, sem pandemia/Zika',y.diff(12),s.diff(12).shift(12)),('dif. 12m: ~ dSelic real t-12',y.diff(12),M.real_post.reindex(y.index).diff(12).shift(12)),('dif. 12m: ~ d juros imob. t-12',y.diff(12),M.tx_imob.reindex(y.index).diff(12).shift(12)),('dif. 12m: ~ dSelic t-12 + dlog IBC-Br t-12',y.diff(12),s.diff(12).shift(12))):
        D=pd.DataFrame({'y':Y,'x':X,'c':1.})
        if '+ mes' in nm: D['t']=np.arange(len(D)); D=D.join(pd.DataFrame({f'm{k}':(D.index.month==k)*1. for k in range(1,12)},index=D.index))
        if 'IBC' in nm: D['ibc']=np.log(M.ibcbr.reindex(y.index)).diff(12).shift(12)
        if 'sem' in nm: D=D[~((D.index>='2016-03')&(D.index<'2018-01')|(D.index>='2020-10')&(D.index<'2023-04'))]
        D=D.dropna(); r=sm.OLS(D.y,D.drop(columns='y')).fit(cov_type='HAC',cov_kwds={'maxlags':18}); o.append(dict(modelo=nm,coef_por_pp=r.params.x,ep=r.bse.x,p=r.pvalues.x,r2=r.rsquared,dw=sm.stats.durbin_watson(r.resid),n=len(D)))
    o=pd.DataFrame(o); o.to_csv(T/'nacional_associacoes.csv',index=False); print(o.round(4).to_string()); print('ADF logTFT dessaz.',adfuller(y.rolling(12).mean().dropna(),maxlag=12)[1],'ADF Selic',adfuller(s.dropna(),maxlag=12)[1])
    # quebra estrutural (sup-F, tendencia linear em TFT anual)
    x=np.arange(len(a)); f=lambda v:np.column_stack(v); ssr=lambda X:((a.values-X@np.linalg.lstsq(X,a.values,rcond=None)[0])**2).sum(); s0=ssr(f([np.ones(len(a)),x])); q={a.index[k]:((s0-ssr(f([np.ones(len(a)),x,x>=k,(x>=k)*(x-k)])))/2)/(ssr(f([np.ones(len(a)),x,x>=k,(x>=k)*(x-k)]))/(len(a)-4)) for k in range(4,len(a)-4)}; print('supF',max(q,key=q.get),max(q.values()))
    a.rename('tft').to_csv(T/'tft_anual.csv'); print(a.round(3).to_dict())
    # coortes: taxas por idade simples
    c=duckdb.connect(); c.execute("set memory_limit='900MB';set threads=2")
    r=c.sql(f"with b as (select ano_nasc::int ano,idade::int idade,count(*) n,count_if(fvivo=0) n1 from read_parquet('{P}/sinasc_micro/*/*.parquet',hive_partitioning=true) where ano_nasc between 2000 and 2025 and ano::int<=2025 and idade between 15 and 49 group by 1,2), w as (select ano::int ano,idade::int idade,sum(mulheres) w from '{P}/pop_fem.parquet' group by 1,2) select ano,idade,n,n1,w,n/w t from b join w using(ano,idade)").df(); r.to_csv(T/'taxas_idade_simples.csv',index=False)
    r['coorte']=r.ano-r.idade; k=[]
    for co,g in r.groupby('coorte'):
        g=g.set_index('idade').t
        k.append(dict(coorte=co,**{f'acum_{i0}_{i1}':(g.loc[i0:i1].sum() if g.reindex(range(i0,i1+1)).notna().all() else np.nan) for i0,i1 in((15,24),(15,29),(15,34),(25,34),(30,39),(35,44))}))
    k=pd.DataFrame(k).dropna(how='all',subset=['acum_15_24','acum_25_34','acum_30_39','acum_35_44']); k.to_csv(T/'fecundidade_coorte.csv',index=False); print(k.iloc[::3].round(3).to_string())
if __name__=='__main__': {'exposicao':exposicao,'cidades':cidades,'mcmv':mcmv,'nacional':nacional}[sys.argv[1]]()
