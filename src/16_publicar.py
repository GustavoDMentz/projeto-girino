"""Gera o que vai a publico: tabela municipal aberta, figuras do README (claro/escuro) e painel. Uso: 16_publicar.py [tabela|figuras|painel]"""
import sys,json,unicodedata,numpy as np,pandas as pd,duckdb,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from lib import *
PER=[(2000,2002),(2005,2007),(2010,2012),(2015,2017),(2020,2022),(2023,2025)]
TE=dict(claro=dict(bg='#ffffff',ink='#191919',mut='#666666',gr='#e7e7e7',ax='#c2c2c2',s=['#257de0','#f47230'],lt='#9cc3f2',map=['#dce9fa','#b0d0f6','#7fb0ee','#4990e2','#1f66c0','#0e3d7e']),
        escuro=dict(bg='#0d1117',ink='#efefef',mut='#9c9c9c',gr='#23282f',ax='#474747',s=['#338ced','#e76624'],lt='#1d4f8c',map=['#d9e8fb','#a5caf5','#6fa9ec','#3f83d6','#2360a8','#1b4272']))
nb=lambda v,d=2:f'{v:.{d}f}'.replace('.',',')
def tabela():
    d=duckdb.sql(f"select mun::int mun,year(mes)::int ano,sum(n)::int nascimentos,round(sum(e),2)::double esperados,round(avg(w),0)::int mulheres_15_49 from '{P}/painel_n.parquet' group by 1,2 order by 1,2").df()
    t=pd.read_parquet(P/'tx_nac_n.parquet'); t['ano']=pd.to_datetime(t.mes).dt.year; tf=t.groupby(['ano','mes']).t.sum().groupby('ano').mean()*60; m=pd.read_parquet(P/'municipios.parquet').set_index('mun')
    d['razao']=(d.nascimentos/d.esperados).round(4); d['tft_padronizada']=(d.nascimentos/d.esperados*d.ano.map(tf)).round(3); d=d.join(m[['nome','uf']],on='mun'); d=d[d.nome.notna()][['mun','nome','uf','ano','nascimentos','esperados','mulheres_15_49','razao','tft_padronizada']]
    D=R/'dados'; d.to_parquet(D/'fecundidade_municipal.parquet',compression='zstd',index=False); d.to_csv(D/'fecundidade_municipal.csv.gz',index=False); tf.rename('tft_sinasc').round(4).to_csv(D/'fecundidade_brasil.csv'); pd.read_csv(P/'copom_choques.csv').drop(columns=['ReuniaoExtraordinaria'],errors='ignore').to_csv(D/'surpresas_copom.csv',index=False); print(len(d),d.mun.nunique(),tf.round(2).to_dict()); return d,tf
def per(d,tf):
    o={}
    for a,b in PER: g=d[d.ano.between(a,b)].groupby('mun')[['nascimentos','esperados']].sum(); o[(a,b)]=pd.DataFrame(dict(n=g.nascimentos,t=g.nascimentos/g.esperados*tf.loc[a:b].mean()))
    return o
def figuras():
    d=pd.read_parquet(R/'dados/fecundidade_municipal.parquet'); tf=pd.read_csv(R/'dados/fecundidade_brasil.csv',index_col=0).tft_sinasc; X=per(d,tf); import geopandas as gpd
    for modo,c in TE.items():
        out=R/'leiame'/('escuro' if modo=='escuro' else ''); plt.rcParams.update({'font.family':['Inter','Lato','DejaVu Sans'],'font.size':10,'figure.facecolor':c['bg'],'axes.facecolor':c['bg'],'savefig.facecolor':c['bg'],'text.color':c['ink'],'axes.labelcolor':c['mut'],'xtick.color':c['mut'],'ytick.color':c['mut'],'axes.edgecolor':c['ax'],'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.color':c['gr'],'grid.linewidth':.8,'axes.axisbelow':True,'xtick.major.size':0,'ytick.major.size':0})
        def fim(f,n,tit,sub,fon,topo):
            h=f.get_figheight(); f.text(.012,1-.12/h,tit,fontsize=13.5,weight='bold',va='top'); f.text(.012,1-.42/h,sub,fontsize=9.5,color=c['mut'],va='top'); f.text(.012,.08/h,'Fontes: '+fon+'. Elaboração: Projeto Girino.',fontsize=7.8,color=c['mut']); f.subplots_adjust(top=1-topo/h,bottom=.72/h); f.savefig(out/n,dpi=160); plt.close(f)
        # g1 mapa
        m=json.load(open(R/'data/raw/macro/malha_mun.json')); g=gpd.GeoDataFrame.from_features(m['features']); g['mun']=g.codarea.astype(int)//10; v=X[(2023,2025)].t; g['v']=g.mun.map(v); B=[1.2,1.4,1.6,1.8,2.1]; g['b']=np.digitize(g.v,B); nm=['até 1,2','1,2 a 1,4','1,4 a 1,6','1,6 a 1,8','1,8 a 2,1','mais de 2,1']
        f,a=plt.subplots(figsize=(9,8.4)); g[g.v.notna()].plot(color=[c['map'][i] for i in g[g.v.notna()].b],ax=a,lw=.12,edgecolor=c['bg']); a.axis('off'); k=np.bincount(np.digitize(v.dropna(),B),minlength=6)
        a.text(-74,-19.6,'Filhos por mulher, 2023 a 2025',fontsize=10.5)
        for i in range(6): a.add_patch(plt.Rectangle((-74,-21.3-i*1.45),1.7,.85,color=c['map'][i])); a.text(-71.8,-20.88-i*1.45,nm[i]+f"  ({k[i]:,}".replace(',','.')+' cidades)',va='center',fontsize=9.8)
        a.set_xlim(-75,-33.5); a.set_ylim(-34.5,5.8); fim(f,'g1_mapa_fecundidade.png','O Norte tem mais filhos por mulher; o Sudeste, menos','Quanto mais escuro, mais filhos por mulher.','SINASC, DATASUS e IBGE',.75); print('mapa',k.tolist())
        # g2 linha do tempo: IBGE ate 2013 e SINASC desde 2014 (antes disso o SINASC e incompleto)
        ma=pd.read_parquet(P/'macro_mensal.parquet').set_index('mes'); ma.index=pd.to_datetime(ma.index); s=ma.selic.groupby(ma.index.year).mean().loc[2000:2025]; ib=pd.Series([2.39,2.32,2.26,2.20,2.14,2.09,2.04,1.99,1.95,1.91,1.87,1.83,1.80,1.77],range(2000,2014)); td=tf.loc[2014:]
        f,a=plt.subplots(2,1,figsize=(8,6.6),sharex=True,gridspec_kw=dict(height_ratios=[1.15,1],hspace=.42)); f.subplots_adjust(left=.02,right=.98)
        for x in a:
            x.grid(False); x.spines['left'].set_visible(False); x.set_yticks([]); x.set_xlim(1998.9,2026.6)
            for i,j in((2014.3,2016.9),(2020.1,2021.9)): x.axvspan(i,j,color=c['gr'],lw=0,zorder=0)
        a[0].plot(ib,color=c['s'][0],lw=2.6,ls=(0,(2.2,1.3))); a[0].plot(td,color=c['s'][0],lw=2.6); a[0].set_ylim(1.28,2.62)
        def pt(x,k,v,t,dy,ha='center'): x.plot(k,v,'o',ms=7,color=c['s'][0],mec=c['bg'],mew=1.5,zorder=5); x.annotate(t,(k,v),xytext=(0,dy),textcoords='offset points',ha=ha,va='center',fontsize=11.5,weight='bold')
        pt(a[0],2000,2.39,'2,39',14); pt(a[0],2013,1.77,'1,77',-15); pt(a[0],2018,td[2018],nb(td[2018]),15); pt(a[0],2024,td[2024],nb(td[2024]),-15); pt(a[0],2025,td[2025],nb(td[2025]),14)
        a[0].text(2006.2,2.17,'Estimativa do IBGE',fontsize=10,color=c['mut']); a[0].text(2018.5,1.53,'Registro de\nnascimentos',fontsize=10,color=c['mut'],ha='center',va='top'); a[0].text(2015.6,2.56,'Recessão\ne Zika',ha='center',va='top',fontsize=9.5,color=c['mut']); a[0].text(2021,2.56,'Pandemia',ha='center',va='top',fontsize=9.5,color=c['mut'])
        a[0].set_title('Filhos por mulher',loc='left',fontsize=12,weight='bold'); a[1].set_title('Taxa Selic, média do ano',loc='left',fontsize=12,weight='bold')
        a[1].fill_between(s.index,0,s,color=c['s'][1],alpha=.18,lw=0); a[1].plot(s,color=c['s'][1],lw=2.6); a[1].set_ylim(0,29)
        for k,dy in((2000,14),(2003,14),(2013,-15),(2016,14),(2020,14),(2025,14)): a[1].plot(k,s[k],'o',ms=7,color=c['s'][1],mec=c['bg'],mew=1.5,zorder=5); a[1].annotate(f'{s[k]:.0f}%',(k,s[k]),xytext=(0,dy),textcoords='offset points',ha='center',va='center',fontsize=11.5,weight='bold')
        a[1].set_xticks(range(2000,2026,5)); a[1].tick_params(labelsize=10.5); fim(f,'g2_fecundidade_e_selic.png','A fecundidade caiu; os juros subiram e desceram','Se o juro mandasse sozinho, a linha de cima acompanharia as voltas da linha de baixo.','IBGE (SIDRA 3727) até 2013, SINASC desde 2014 e Banco Central',1.05)
        # g7 a relacao some
        tt=pd.read_parquet(P/'tx_nac_n.parquet'); tt['mes']=pd.to_datetime(tt.mes); m12=(tt.groupby('mes').t.sum()*60).rolling(12).mean(); Z=pd.DataFrame(dict(t=m12,s=ma.selic)).dropna(); L=np.log(Z.t); V=pd.DataFrame(dict(s=Z.s.diff(12),t=L.diff(12)*100)).dropna(); r1,r2=np.corrcoef(Z.s,L)[0,1],np.corrcoef(V.s,V.t)[0,1]
        f,a=plt.subplots(1,2,figsize=(8,4.5)); f.subplots_adjust(left=.085,right=.98,wspace=.27)
        for x,X_,Y_,co,tit,xl,yl,rr in((a[0],Z.s,Z.t,c['s'][1],'Olhando o nível','Selic (%)','filhos por mulher',r1),(a[1],V.s,V.t,c['s'][0],'Olhando o que mudou em 12 meses','mudança da Selic (pontos)','mudança dos filhos por mulher (%)',r2)):
            x.plot(X_,Y_,'o',ms=4.5,color=co,alpha=.5,mew=0); q=np.polyfit(X_,Y_,1); xx=np.array([X_.min(),X_.max()]); x.plot(xx,np.polyval(q,xx),color=c['ink'],lw=2); x.set_title(tit,loc='left',fontsize=11.5,weight='bold',pad=24); x.text(0,1.025,('Parece haver relação' if rr>.3 else 'A relação some')+f' (correlação de {nb(rr)})',transform=x.transAxes,fontsize=9.8,color=c['mut']); x.set_xlabel(xl); x.set_ylabel(yl)
        a[0].yaxis.set_major_formatter(lambda v,_:nb(v,1)); a[1].xaxis.set_major_formatter(lambda v,_:f'{v:.0f}'.replace('-','−')); a[1].yaxis.set_major_formatter(lambda v,_:f'{v:.0f}'.replace('-','−')); print('corr',r1,r2)
        fim(f,'g7_relacao_some.png','Juro e fecundidade parecem andar juntos, até olhar de perto','Cada ponto é um mês, de 2000 a 2025.','SINASC e Banco Central',1.28)
        # g3 idades
        r=pd.read_csv(T/'taxas_idade_simples.csv'); r['f']=r.idade//5*5; z=r[r.ano.isin([2000,2025])&r.idade.between(15,44)].groupby(['ano','f'])[['n','w']].sum(); z=(z.n/z.w*1000).unstack(0); f,a=plt.subplots(figsize=(8,4.1)); f.subplots_adjust(left=.15,right=.98); y=np.arange(len(z))[::-1]; a.hlines(y,z[2000],z[2025],color=c['ax'],lw=2); a.plot(z[2000],y,'o',ms=9,color=c['s'][1],label='2000'); a.plot(z[2025],y,'o',ms=9,color=c['s'][0],label='2025')
        for yy,(p,q) in zip(y,z.values): lo,hi=(p,q) if p<q else (q,p); a.text(lo-2.2,yy,f'{lo:.0f}',ha='right',va='center',fontsize=9.5); a.text(hi+2.2,yy,f'{hi:.0f}',va='center',fontsize=9.5)
        a.set_yticks(y,[f'{i} a {i+4} anos' for i in z.index]); a.set_xlim(0,132); a.set_ylim(-.6,5.6); a.grid(axis='y',visible=False); a.legend(frameon=False,loc='lower right',labelcolor=c['ink']); a.set_xlabel('nascimentos por mil mulheres')
        f.subplots_adjust(left=.165,right=.98); fim(f,'g3_idades.png','Menos filhos na juventude, um pouco mais depois dos 35','A taxa de 2000 está um pouco baixa, porque o registro ainda era incompleto.','SINASC e DATASUS',.85); print(z.round(1).to_dict())
        # g4 surpresas
        q=pd.read_csv(P/'copom_choques.csv',parse_dates=['data']).dropna(subset=['s_focus']); f,a=plt.subplots(figsize=(8,3.6)); f.subplots_adjust(left=.085,right=.98); a.axhline(0,color=c['ax'],lw=1); a.vlines(q.data,0,q.s_focus,color=[c['s'][1] if v>0 else c['s'][0] for v in q.s_focus],lw=2.2); a.set_ylabel('pontos percentuais'); a.text(pd.Timestamp('2005-08-01'),.31,'Laranja: juro acima do esperado',fontsize=9.3); a.text(pd.Timestamp('2017-06-01'),-.44,'Azul: juro abaixo do esperado',fontsize=9.3); a.set_ylim(-.56,.4); a.yaxis.set_major_formatter(lambda v,_:nb(v,1).replace('-','−')); fim(f,'g4_surpresas.png',f'Só {int((q.s_focus.abs()>.001).sum())} das {len(q)} decisões do Copom surpreenderam o mercado','Diferença entre a Selic decidida e a esperada na véspera. Sem surpresa, não há o que comparar.','Banco Central (Copom e Focus)',.85)
        # g5 efeito
        e=pd.read_csv(T/'exposicao_choque.csv').query("espec=='principal'"); f,a=plt.subplots(figsize=(8,3.9)); y=np.arange(5)[::-1]; a.axvline(0,color=c['ink'],lw=1); a.hlines(y,(e.coef-1.96*e.ep_ri)*100,(e.coef+1.96*e.ep_ri)*100,color=c['lt'],lw=5); a.plot(e.coef*100,y,'o',ms=9,color=c['s'][0],mec=c['bg'],mew=1.2)
        for yy,v,h in zip(y,e.coef*100,(e.coef+1.96*e.ep_ri)*100): a.text(h+.02,yy,nb(v).replace('-','−')+'%',va='center',fontsize=9.5)
        a.set_yticks(y,[j.replace('-',' a ')+' meses' for j in e.janela]); a.set_ylim(-.6,4.6); a.set_xlim(-.62,.45); a.set_xlabel('% dos nascimentos'); a.grid(axis='y',visible=False); a.xaxis.set_major_formatter(lambda v,_:nb(v,1).replace('-','−')); f.subplots_adjust(left=.165,right=.98); fim(f,'g5_efeito.png','O efeito estimado é negativo, pequeno e não se distingue de zero','Nascimentos em cidades mais expostas ao crédito, após surpresa de 1 ponto. Barras: intervalo de 95%.','SINASC, IBGE e Banco Central',.85)
        # g6 esforco
        ac=pd.read_parquet(P/'acessibilidade.parquet'); n7=['Rio de Janeiro','São Paulo','Curitiba','Florianópolis','Belo Horizonte','Brasília','Porto Alegre']; z=ac[ac.cidade.isin(n7)&ac.tri.isin(['2019Q4','2026Q3'])].pivot(index='cidade',columns='tri',values='esf').loc[n7]*100; f,a=plt.subplots(figsize=(8,4.3)); y=np.arange(7)[::-1]
        for j,(k_,co,lb) in enumerate((('2019Q4',c['lt'],'fim de 2019'),('2026Q3',c['s'][0],'meados de 2026'))): a.barh(y+.19-.38*j,z[k_],.35,color=co,label=lb); [a.text(v+1,yy+.19-.38*j,f'{v:.0f}%',va='center',fontsize=9) for v,yy in zip(z[k_],y)]
        a.axvline(30,color=c['s'][1],lw=1.4,ls='--'); a.text(30.8,6.62,'30%: limite usual dos bancos',fontsize=8.8,color=c['mut']); a.set_yticks(y,n7); a.set_ylim(-.6,6.95); a.set_xlim(0,112); a.xaxis.set_visible(False); a.grid(False); a.legend(frameon=False,loc='lower right',labelcolor=c['ink'],bbox_to_anchor=(1,.0)); f.subplots_adjust(left=.165,right=.98); fim(f,'g6_esforco.png','Comprar um apartamento de 65 m² não cabe na renda típica','Primeira prestação como parte da renda da família. Cenário padrão: 20% de entrada, 30 anos, 1,5 salário médio.','FipeZap, Banco Central e IBGE',.85)
def painel():
    d=pd.read_parquet(R/'dados/fecundidade_municipal.parquet'); tf=pd.read_csv(R/'dados/fecundidade_brasil.csv',index_col=0).tft_sinasc; X=per(d,tf); m=d.drop_duplicates('mun').set_index('mun')[['nome','uf']]; J=[]
    for k,r in m.iterrows(): J.append([r.nome,r.uf]+[[None if k not in x.index or not np.isfinite(x.t[k]) else round(float(x.t[k]),2) for x in X.values()],[0 if k not in x.index else int(x.n[k]) for x in X.values()]])
    b=[round(float(tf.loc[a:z].mean()),2) for a,z in PER]; h=(R/'src/painel_modelo.html').read_text().replace('/*DADOS*/',f'const P={json.dumps([f"{a}–{str(z)[2:]}" for a,z in PER],ensure_ascii=False)},BR={json.dumps(b)},M={json.dumps(J,ensure_ascii=False,separators=(",",":"))};'); (R/'painel/painel_girino.html').write_text(h); print(len(h)/1e3,'KB',b)
if __name__=='__main__':
    for s in(sys.argv[1:] or ['tabela','figuras','painel']): {'tabela':tabela,'figuras':figuras,'painel':painel}[s]()
