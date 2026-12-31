import numpy as np,pandas as pd,json,sys,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from lib import *
C=['#257de0','#f47230','#00b894','#f2a600','#ee7fac','#008a17','#6a4ce2','#ec4647']; I2='#666666'; G='#e7e7e7'
plt.rcParams.update({'font.size':9.5,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#c2c2c2','axes.grid':True,'grid.color':G,'grid.linewidth':.7,'axes.axisbelow':True,'xtick.color':I2,'ytick.color':I2,'axes.labelcolor':I2,'text.color':'#191919','axes.titlesize':10.5,'axes.titleweight':'bold','axes.titlelocation':'left','figure.dpi':140,'legend.frameon':False,'lines.linewidth':1.8})
ma=pd.read_parquet(P/'macro_mensal.parquet').set_index('mes'); ma.index=pd.to_datetime(ma.index)
def sv(f,n,fonte): f.text(.01,.004,'Fonte: '+fonte,fontsize=7.5,color=I2); f.tight_layout(rect=(0,.025,1,1)); f.savefig(F/n); plt.close(f)
t=pd.read_parquet(P/'tx_nac_n.parquet'); t['mes']=pd.to_datetime(t.mes); tft=t.groupby('mes').t.sum()*60; tm=tft.rolling(12).mean()
# 1 series
f,a=plt.subplots(3,1,figsize=(8.6,7.6),sharex=True); a[0].plot(tm,color=C[0]); a[0].set_title('Taxa de fecundidade total (média móvel de 12 meses, filhos por mulher)')
a[1].plot(ma.selic['2000':],color=C[0],label='Selic'); a[1].plot(ma.tx_imob['2000':],color=C[1],label='Juros do crédito imobiliário PF (desde 2011)'); a[1].set_title('Juros nominais (% ao ano)'); a[1].legend(loc='upper right')
a[2].plot(ma.ivgr_real/ma.ivgr_real['2010-01-01']*100,color=C[0]); a[2].set_title('Preço real de imóveis financiados (IVG-R deflacionado pelo IPCA, jan/2010 = 100)')
for x in a:
    for i,z in(('2008-09','2009-09'),('2014-04','2016-12'),('2020-03','2021-12')): x.axvspan(pd.Timestamp(i),pd.Timestamp(z),color='#efefef',lw=0,zorder=0)
sv(f,'01_series_nacionais.png','SINASC, SVS/DATASUS, BCB. Faixas cinza: crise de 2008–09, recessão de 2014–16 (Zika em 2015–16) e pandemia.')
# 2 ASFR
k=t.assign(ano=t.mes.dt.year).groupby(['ano','fx']).t.mean().unstack()*12000; f,a=plt.subplots(figsize=(8.6,4.3))
for i,x in enumerate(k): a.plot(k.index,k[x],color=C[i]); 
ys=k.iloc[-1].sort_values(); pos=[]; 
for x,v in ys.items(): v2=max(v,(pos[-1]+4.5) if pos else v); pos.append(v2); a.text(k.index[-1]+.3,v2,f'{x}–{x+4}',va='center',color='#191919',fontsize=9)
a.set_xlim(2000,k.index[-1]+2.5); a.set_title('Fecundidade caiu entre jovens e subiu após os 30: nascimentos por mil mulheres, por idade'); sv(f,'02_fecundidade_idade.png','SINASC e SVS/DATASUS. 45–49 inclui 50–54; 15–19 inclui 10–14 no numerador.')
# 3 capitais TFT relativa
import duckdb; q=duckdb.sql(f"select mun,year(mes)::int ano,sum(n)/sum(e) r from '{P}/painel_n.parquet' where mun in (431490,410690,420540,355030,330455,530010,310620) group by 1,2 order by 2").df().pivot(index='ano',columns='mun',values='r'); an=tft.groupby(tft.index.year).mean(); N7={431490:'Porto Alegre',410690:'Curitiba',420540:'Florianópolis',355030:'São Paulo',330455:'Rio de Janeiro',530010:'Brasília',310620:'Belo Horizonte'}
f,a=plt.subplots(2,4,figsize=(9.6,4.7),sharex=True,sharey=True); a=a.ravel()
for i,(m,n) in enumerate(N7.items()): a[i].plot(an,color='#c2c2c2'); a[i].plot(q[m]*an,color=C[0]); a[i].set_title(n)
a[7].axis('off'); a[7].text(.08,.3,transform=a[7].transAxes,s='Azul: capital\nCinza: Brasil\n\nTFT padronizada\n(filhos por mulher)',color=I2); sv(f,'03_capitais_tft.png','SINASC e SVS/DATASUS. TFT padronizada = razão indireta × TFT nacional.')
# 4 esforco
ac=pd.read_parquet(P/'acessibilidade.parquet'); ac['d']=pd.PeriodIndex(ac.tri,freq='Q').to_timestamp(); f,a=plt.subplots(2,4,figsize=(9.6,4.7),sharex=True,sharey=True); a=a.ravel()
for i,(m,n) in enumerate(N7.items()): g=ac[ac.mun==m].set_index('d'); a[i].plot(g.esf*100,color=C[0]); a[i].plot(g.esf_aluguel*100,color=C[1]); a[i].axhline(30,color=I2,lw=.8,ls=':'); a[i].set_title(n); a[i].set_xticks([pd.Timestamp(f'{q}-01-01') for q in(2014,2020,2026)],['2014','2020','2026'])
a[7].axis('off'); a[7].text(.08,.05,transform=a[7].transAxes,s='Azul: 1ª prestação SAC\nLaranja: aluguel\n(% da renda familiar)\n\nPontilhado: 30%,\nlimite usual de crédito\n65 m², 20% de entrada,\n360 meses, 1,5 renda',color=I2); sv(f,'04_acessibilidade.png','FipeZap, BCB, PNADC/IBGE; premissas em docs/03_dicionario.md. Cenário padronizado. Lacuna de 2020–21: SIDRA sem renda das capitais.')
# 5 choques
c=pd.read_csv(P/'copom_choques.csv',parse_dates=['data']); f,a=plt.subplots(figsize=(8.6,3)); z=c.dropna(subset=['s_focus']); a.vlines(z.data,0,z.s_focus,color=C[0],lw=1.6); a.axhline(0,color='#c2c2c2'); a.set_title(f"Só {int((z.s_focus.abs()>.001).sum())} de {len(z)} reuniões do Copom surpreenderam a mediana do Focus (p.p.)"); sv(f,'05_surpresas_copom.png','BCB (Copom e Expectativas de Mercado).')
# 6 resultado principal + robustez
r=pd.read_csv(T/'exposicao_choque.csv'); J=list(JAN); f,a=plt.subplots(1,3,figsize=(9.8,3.9),sharey=True)
for ax,(e,n) in zip(a,(('principal','Surpresa Focus (principal)'),('choque_swap','Surpresa no swap DI 360'),('primeiro_filho','Primeiro filho (2012+)'))):
    g=r[r.espec==e].set_index('janela').reindex(J); ax.errorbar(range(5),g.coef*100,yerr=1.96*g.ep_ri*100,fmt='o',color=C[0],ms=6,lw=1.8); ax.axhline(0,color=I2,lw=.9); ax.set_xticks(range(5),J); ax.set_title(n); ax.set_xlabel('meses após o choque')
a[0].set_ylabel('% dos nascimentos, por 1 DP de exposição\ne 1 p.p. de surpresa'); sv(f,'06_resposta_principal.png','elaboração própria. Barras: ±1,96 × desvio-padrão da distribuição de aleatorização.')
g=r[(r.janela=='13-24')&r.p_ri.notna()].copy().iloc[::-1]; f,a=plt.subplots(figsize=(8.2,.27*len(g)+1)); a.errorbar(g.coef*100,range(len(g)),xerr=1.96*g.ep_ri*100,fmt='o',color=C[0],ms=4.5,lw=1.3); a.axvline(0,color=I2,lw=.9); a.set_yticks(range(len(g)),g.espec.str.replace('_',' ')); a.set_title('Janela de 13–24 meses em todas as especificações'); a.set_xlabel('% dos nascimentos por 1 DP de exposição e 1 p.p. de surpresa'); sv(f,'07_robustez_13_24.png','elaboração própria. Barras de 95% por aleatorização.')
# 8 mapa
import geopandas as gpd; m=json.load(open(R/'data/raw/macro/malha_mun.json')); g=gpd.GeoDataFrame.from_features(m['features']); g['mun']=g.codarea.astype(int)//10; ce=pd.read_parquet(P/'censo_mun.parquet').set_index('mun'); y=duckdb.sql(f"select mun,(sum(n) filter(year(mes)>=2023)/sum(e) filter(year(mes)>=2023)) r,(sum(n) filter(year(mes) between 2003 and 2005)/sum(e) filter(year(mes) between 2003 and 2005)) r0 from '{P}/painel_n.parquet' group by 1").df().set_index('mun'); g=g.join(ce[['pagando2000']],on='mun').join(y,on='mun')
from matplotlib.colors import LinearSegmentedColormap as LC; sq=LC.from_list('s',['#cce3fd','#84b9f3','#257de0','#0e3d7e']); dv=LC.from_list('d',['#257de0','#efefef','#ec4647']); f,a=plt.subplots(1,2,figsize=(9.8,5)); 
for ax,cv,cm,lo,hi,ti in((a[0],g.pagando2000*100,sq,0,15,'Exposição: % de domicílios próprios\nainda sendo pagos (Censo 2000)'),(a[1],g.r,dv,.6,1.4,'Fecundidade relativa 2023–25\n(1 = média nacional, ajustada por idade)')):
    g.assign(v=cv).plot('v',cmap=cm,vmin=lo,vmax=hi,ax=ax,lw=0,legend=True,legend_kwds=dict(shrink=.55),missing_kwds=dict(color='#f9f9f9')); ax.axis('off'); ax.set_title(ti)
sv(f,'08_mapas.png','IBGE, SINASC, SVS/DATASUS. Escalas truncadas nos extremos indicados.')
# 9 coortes
k=pd.read_csv(T/'fecundidade_coorte.csv').set_index('coorte'); f,a=plt.subplots(figsize=(8.2,3.8)); 
for i,(v,n) in enumerate((('acum_15_24','15–24 anos'),('acum_25_34','25–34 anos'),('acum_30_39','30–39 anos'))): s=k[v].dropna(); a.plot(s,color=C[i]); a.text(s.index[-1]+.3,s.iloc[-1],n,va='center')
a.set_xlim(right=k.index[-1]+5); a.set_title('Filhos por mulher acumulados em cada fase da vida, por ano de nascimento da mãe'); sv(f,'09_coortes.png','SINASC e SVS/DATASUS.')
# 10 correlacoes
D=pd.DataFrame({'TFT':np.log(tm),'Selic':ma.selic,'Selic real':ma.real_post,'Juros imob.':ma.tx_imob,'Preço imóveis':np.log(ma.ivgr_real),'IBC-Br':np.log(ma.ibcbr.rolling(12).mean()),'Endividamento':ma.endiv}); f,a=plt.subplots(1,2,figsize=(9.8,4.4))
for ax,X,ti in((a[0],D.corr(),'Em níveis (tendências comuns)'),(a[1],D.diff(12).corr(),'Em variações de 12 meses')):
    ax.imshow(X,cmap=dv,vmin=-1,vmax=1); ax.set_xticks(range(7),X.columns,rotation=40,ha='right'); ax.set_yticks(range(7),X.columns); ax.grid(False); ax.set_title(ti)
    for i in range(7):
        for j in range(7): ax.text(j,i,f'{X.iloc[i,j]:.2f}'.replace('.',','),ha='center',va='center',fontsize=8,color='#191919')
D.diff(12).corr().to_csv(T/'correlacoes_dif12.csv'); D.corr().to_csv(T/'correlacoes_niveis.csv'); sv(f,'10_correlacoes.png','SINASC, BCB. Correlação não é efeito.')
print('ok')
