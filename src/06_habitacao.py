"""FipeZap -> painel; MCMV -> municipio x ano; indicador de acessibilidade (premissas em PREM)."""
import json,unicodedata,zipfile,numpy as np,pandas as pd,openpyxl
from pathlib import Path
R=Path(__file__).resolve().parents[1]; P=R/'data/processed'
nz=lambda s:''.join(c for c in unicodedata.normalize('NFD',s) if unicodedata.category(c)!='Mn').lower().strip()
ib=json.load(open(R/'data/raw/macro/ibge_municipios.json')); mun=pd.DataFrame([dict(mun=m['municipio-id']//10,nome=m['municipio-nome'],uf=m['UF-sigla'],regiao=m['regiao-sigla'],rgi=m['regiao-imediata-id']) for m in ib]); mun.to_parquet(P/'municipios.parquet')
UFC={'Santa Maria':'RS','São José':'SC','São Vicente':'SP','Vitória':'ES','Belém':'PA','Campo Grande':'MS','Natal':'RN','Osasco':'SP','Barueri':'SP','Itajaí':'SC','Praia Grande':'SP','Rio de Janeiro':'RJ','Santo André':'SP','Teresina':'PI','Aracaju':'SE','Contagem':'MG','Canoas':'RS','Pelotas':'RS'}
w=openpyxl.load_workbook(R/'data/raw/macro/fipezap.xlsx',read_only=True,data_only=True); o=[]
for sh in w.sheetnames:
    if sh in('Resumo','Aux'): continue
    rows=w[sh].iter_rows(values_only=True,max_col=60); H=[list(next(rows)) for _ in range(4)]
    def ff(r):
        l=None; out=[]
        for v in r: l=v if v not in(None,'') else l; out.append(l)
        return out
    a,b,c=ff(H[0]),ff(H[1]),ff(H[2]); T=H[3]
    # localizar colunas: residencial, venda/locacao, numero-indice/preco medio, Total
    def col(seg,op,med):
        for i in range(2,60):
            if a[i] and seg in str(a[i]) and b[i] and str(b[i]).startswith(op) and c[i] and med in str(c[i]) and T[i]=='Total': return i
    ix={'venda_idx':col('residenciais','Venda','Número'),'venda_m2':col('residenciais','Venda','Preço'),'aluguel_idx':col('residenciais','Loca','Número'),'aluguel_m2':col('residenciais','Loca','Preço')}
    for r in rows:
        if hasattr(r[1],'year'): o.append(dict(cidade=sh,mes=pd.Timestamp(r[1]).replace(day=1),**{k:(r[i] if i is not None and isinstance(r[i],(int,float)) else np.nan) for k,i in ix.items()}))
f=pd.DataFrame(o); 
def cod(n):
    q=mun[mun.nome.map(nz)==nz(n)]; q=q[q.uf==UFC[n]] if n in UFC else q
    return int(q.mun.iloc[0]) if len(q)==1 else (-1 if n=='Índice FipeZAP' else None)
f['mun']=f.cidade.map({n:cod(n) for n in f.cidade.unique()}); print('sem codigo',f[f.mun.isna()].cidade.unique()); f=f.dropna(subset=['mun']); f['mun']=f.mun.astype(int)
f.to_parquet(P/'fipezap.parquet'); print(f.groupby('cidade').agg(ini=('mes',lambda x:x[f.loc[x.index,'venda_m2'].notna()|f.loc[x.index,'venda_idx'].notna()].min()),alug=('aluguel_m2','count'),fim=('mes','max'),p=('venda_m2','last')).sort_values('ini').head(30).to_string())
# MCMV
br=lambda s:pd.to_numeric(s.astype(str).str.replace('.','',regex=False).str.replace(',','.',regex=False),errors='coerce')
z=zipfile.ZipFile(R/'data/raw/mcmv/fgts_sint.zip'); g=pd.read_csv(z.open(z.namelist()[0]),sep=';',encoding='latin1',dtype=str); g['mun']=br(g.cod_ibge); g['ano']=br(g.num_ano_financiamento); g['uh_fgts']=br(g.qtd_uh_financiadas)
z=zipfile.ZipFile(R/'data/raw/mcmv/ogu.zip'); q=pd.read_csv(z.open(z.namelist()[0]),sep=';',encoding='latin1',dtype=str); q['mun']=br(q.cod_ibge); q['ano']=pd.to_datetime(q.dt_assinatura,format='%d/%m/%Y',errors='coerce').dt.year; q['uh']=br(q.qtd_uh); q['term']=pd.to_datetime(q.dt_termino_obra,format='%d/%m/%Y',errors='coerce').dt.year; q['ent']=br(q.qtd_uh_entregues)
print(q.groupby('txt_modalidade').uh.sum()); q['far']=q.uh.where(q.txt_modalidade.str.contains('FAR'),0)
m=g.groupby(['mun','ano'],as_index=False).uh_fgts.sum().merge(q.groupby(['mun','ano'],as_index=False).agg(uh_ogu=('uh','sum'),uh_far=('far','sum')),how='outer').merge(q[q.ent>0].groupby(['mun','term'],as_index=False).ent.sum().rename(columns={'term':'ano','ent':'uh_ogu_entregue'}),how='outer').fillna(0)
m['mun']=np.where(m.mun>999999,m.mun//10,m.mun).astype(int); m['ano']=m.ano.astype(int); m.to_parquet(P/'mcmv.parquet'); print(m.groupby('ano')[['uh_fgts','uh_ogu','uh_far','uh_ogu_entregue']].sum().astype(int).to_string())
# Acessibilidade
PREM=dict(area_m2=65,entrada=.20,prazo_meses=360,mip_mes=.0002,dfi_mes_valor=.000066,tarifa=25.,rendas=1.5)
def prest(valor,taxa_aa,p=PREM,sist='SAC'):
    """1a prestacao com encargos (R$)."""
    s=valor*(1-p['entrada']); i=(1+taxa_aa/100)**(1/12)-1; n=p['prazo_meses']
    base=s/n+s*i if sist=='SAC' else s*i/(1-(1+i)**-n)
    return base+s*p['mip_mes']+valor*p['dfi_mes_valor']+p['tarifa']
def sidt(n):
    d=pd.DataFrame(json.load(open(R/f'data/raw/sidra/{n}.json'))[1:]); d['v']=pd.to_numeric(d.V,errors='coerce'); d['tri']=pd.PeriodIndex(d.D3C.str[:4]+'Q'+d.D3C.str[5],freq='Q'); d['loc']=d.D1C.astype(int); return d
if __name__=='__main__':
    ma=pd.read_parquet(P/'macro_mensal.parquet').set_index('mes'); c=sidt('rend_cap'); print(c[['D2N']].drop_duplicates().values); c=c.assign(mun=c['loc']//10)[['mun','tri','v']].rename(columns={'v':'renda'})
    d=sidt('desemp_cap'); d=d.assign(mun=d['loc']//10)[['mun','tri','v']].rename(columns={'v':'desemp'})
    x=f[f.mun>0].assign(tri=lambda k:k.mes.dt.to_period('Q')).groupby(['mun','cidade','tri'],as_index=False)[['venda_m2','aluguel_m2','venda_idx','aluguel_idx']].mean()
    t=ma.assign(tri=ma.index.to_period('Q')).groupby('tri')[['tx_imob','tx_imob_merc','tx_imob_reg','selic','real_ante','ip']].mean().reset_index()
    x=x.merge(t,on='tri').merge(c,on=['mun','tri'],how='left').merge(d,on=['mun','tri'],how='left'); x['renda_real']=x.renda; ref=t.loc[t.tri==c.dropna().tri.max(),'ip'].iloc[0]  # IBGE divulga renda REAL a precos do ultimo trimestre; reconverte p/ nominal com IPCA
    x['renda']=x.renda*x.ip/ref; x['renda_fam']=x.renda*PREM['rendas']; x['valor']=x.venda_m2*PREM['area_m2']
    for tx,s in(('tx_imob',''),('tx_imob_merc','_merc'),('tx_imob_reg','_reg')):
        x['prest_sac'+s]=prest(x.valor,x[tx]); x['prest_price'+s]=prest(x.valor,x[tx],sist='PRICE'); x['esf'+s]=x['prest_sac'+s]/x.renda_fam
    x['esf_price']=x.prest_price/x.renda_fam; x['esf_aluguel']=x.aluguel_m2*PREM['area_m2']/x.renda_fam; x['anos_entrada']=x.valor*PREM['entrada']/(x.renda_fam*12); x['preco_renda']=x.valor/(x.renda_fam*12)
    x['tri']=x.tri.astype(str); x.to_parquet(P/'acessibilidade.parquet')
    k=x[x.cidade.isin(['Porto Alegre','Curitiba','Florianópolis','São Paulo','Rio de Janeiro','Brasília','Belo Horizonte'])]; print(k[k.tri.isin(['2012Q4','2016Q1','2020Q4','2026Q2'])].pivot_table(index='cidade',columns='tri',values=['esf','esf_aluguel','preco_renda']).round(2).to_string())
