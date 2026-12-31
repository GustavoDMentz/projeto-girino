"""Choques monetarios: (a) surpresa Focus = decisao - mediana do ultimo dia util ANTES da reuniao; (b) variacao do swap DI 360d em torno do Copom (1999-2019).
Tambem monta a base macro mensal."""
import json,numpy as np,pandas as pd
from pathlib import Path
R=Path(__file__).resolve().parents[1]; D=R/'data/raw/macro'; P=R/'data/processed'
def sgs(c):
    d=pd.DataFrame(json.load(open(D/f'sgs_{c}.json'))); d['data']=pd.to_datetime(d.data,format='%d/%m/%Y'); return pd.to_numeric(d.valor,errors='coerce').groupby(d.data).last()
c=pd.DataFrame(json.load(open(D/'copom.json'))['conteudo']); c['data']=pd.to_datetime(c.DataReuniaoCopom.str[:10]); c=c.sort_values('data')
c=c[(c.data>='1999-03-01')][['data','NumeroReuniaoCopom','ReuniaoExtraordinaria','MetaSelic']].reset_index(drop=True); c['delta']=c.MetaSelic.diff()
reg=c[c.ReuniaoExtraordinaria!=True].copy(); reg['r']=reg.groupby(reg.data.dt.year).cumcount()+1; reg['Reuniao']='R'+reg.r.astype(str)+'/'+reg.data.dt.year.astype(str)
f=pd.read_csv(D/'focus_selic.csv',decimal=',',thousands=None); f['Data']=pd.to_datetime(f.Data); f=f[f.baseCalculo==0]
def esp(r):
    x=f[(f.Reuniao==r.Reuniao)&(f.Data<r.data)&(f.Data>=r.data-pd.Timedelta(days=12))].sort_values('Data')
    return pd.Series(dict(esp_mediana=x.Mediana.iloc[-1] if len(x) else np.nan,esp_media=x.Media.iloc[-1] if len(x) else np.nan,data_focus=x.Data.iloc[-1] if len(x) else pd.NaT))
reg=pd.concat([reg,reg.apply(esp,axis=1)],axis=1); c=c.merge(reg[['NumeroReuniaoCopom','esp_mediana','esp_media','data_focus']],on='NumeroReuniaoCopom',how='left')
for k in('esp_mediana','esp_media','MetaSelic'): c[k]=pd.to_numeric(c[k],errors='coerce')
c['s_focus']=c.MetaSelic-c.esp_mediana; c['s_focus_media']=c.MetaSelic-c.esp_media
sw=sgs(7806)
def dsw(d):
    a=sw[sw.index<=d]; b=sw[sw.index>d]
    return b.iloc[0]-a.iloc[-1] if len(a) and len(b) and (b.index[0]-a.index[-1]).days<=6 else np.nan
c['s_swap']=c.data.map(dsw); c.to_csv(P/'copom_choques.csv',index=False)
print(c.s_focus.describe(),c.s_swap.describe(),'primeira Focus',c.dropna(subset=['s_focus']).data.min()); print(c.loc[c.s_focus.abs().nlargest(12).index,['data','delta','MetaSelic','esp_mediana','s_focus','s_swap']]); print('corr',c[['s_focus','s_swap','s_focus_media']].corr())
m=pd.DataFrame(index=pd.date_range('1999-01-01','2026-12-01',freq='MS'))
for k,v in {4189:'selic',13522:'ipca12',433:'ipca',20774:'tx_imob',20772:'tx_imob_merc',20773:'tx_imob_reg',20704:'conc_imob',20612:'saldo_imob',20740:'tx_livre_pf',29034:'comprom',29037:'endiv',21340:'ivgr',24363:'ibcbr',24364:'ibcbr_sa',24369:'desemp',11753:'cambio_real',4380:'pib',189:'igpm',28763:'emprego_formal',1619:'sm'}.items(): m[v]=sgs(k).reindex(m.index)
m['tr_aa']=sgs(226).resample('MS').mean(); m['meta']=sgs(432).resample('MS').mean()
e=pd.read_csv(D/'focus_ipca12.csv',decimal=','); e['Data']=pd.to_datetime(e.Data); e=e[(e.Suavizada=='S')&(e.baseCalculo==0)]; m['eipca12']=e.groupby(e.Data.dt.to_period('M').dt.to_timestamp()).Mediana.mean()
m['real_ante']=((1+m.selic/100)/(1+m.eipca12/100)-1)*100; m['real_post']=((1+m.selic/100)/(1+m.ipca12/100)-1)*100
for s_ in('s_focus','s_swap','delta'): m[s_]=c.groupby(c.data.dt.to_period('M').dt.to_timestamp())[s_].sum(min_count=1).reindex(m.index)
m['ip']=(1+m.ipca.fillna(0)/100).cumprod(); m['ivgr_real']=m.ivgr/m.ip
m.index.name='mes'; m.reset_index().to_parquet(P/'macro_mensal.parquet'); print(m.iloc[[24,72,120,192,264,330]].T.to_string())
# validade: surpresa -> juros imobiliario (LP mensal descritiva)
import statsmodels.api as sm
z=m.copy(); z['s']=z.s_focus.fillna(0)
for y in('selic','tx_imob','tx_imob_merc','tx_imob_reg'):
    r=[]
    for h in(3,6,12,24):
        d=pd.DataFrame({'y':z[y].shift(-h)-z[y].shift(1),'s':z.s,**{f'l{k}':z.s.shift(k) for k in(1,2,3)},**{f'd{k}':z[y].diff().shift(k) for k in(1,2,3)}}).loc['2006-01':].dropna(); q=sm.OLS(d.y,sm.add_constant(d.drop(columns='y'))).fit(cov_type='HAC',cov_kwds={'maxlags':h+3}); r.append(f'h{h}: {q.params.s:.2f} ({q.bse.s:.2f}) n={len(d)}')
    print(y,r)
