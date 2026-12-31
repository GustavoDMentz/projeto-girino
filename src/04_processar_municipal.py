"""Populacao feminina por idade, ESTBAN, Censos, PIB -> Parquet."""
import importlib,sys,json,zipfile,tempfile,re
from pathlib import Path
import numpy as np, pandas as pd
R=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(R/'src')); s=importlib.import_module('01_sinasc'); P=R/'data/processed'
def pop():
    out=[]
    for y in range(2000,2027):
        z=zipfile.ZipFile(R/f'data/raw/pop/POPSBR{y%100:02d}.zip'); nm=sorted(z.namelist(),key=len)[0] if y!=2025 else 'POP25.dbf'
        with tempfile.TemporaryDirectory(dir=s.TMP) as td:
            z.extract(nm,td); n,mm,f=s.ler_dbf(f'{td}/{nm}')
            if y==2000: print(f)
            for i in range(0,n,400_000):
                j=min(n,i+400_000); g=lambda c:s.num(mm,f,c,i,j)
                d=pd.DataFrame(dict(mun=g('COD_MUN') if 'COD_MUN' in f else g('MUNIC_RES'),sexo=g('SEXO'),idade=g('IDADE'),pop=g('POP')))
                d['mun']=np.where(d.mun>999999,d.mun//10,d.mun); d['tot']=1
                d['g']=np.where((d.sexo==2)&d.idade.between(10,54),d.idade,-1)
                a=d.groupby(['mun','g'],as_index=False)['pop'].sum(); a['ano']=y; out.append(a)
    d=pd.concat(out).groupby(['ano','mun','g'],as_index=False)['pop'].sum()
    t=d.groupby(['ano','mun'],as_index=False)['pop'].sum().rename(columns={'pop':'pop_total'}); t.to_parquet(P/'pop_total.parquet')
    d[d.g>0].rename(columns={'g':'idade','pop':'mulheres'}).astype({'mun':'int32','ano':'int16','idade':'int8'}).to_parquet(P/'pop_fem.parquet')
    print(t.groupby('ano').pop_total.sum().loc[[2000,2010,2022,2025,2026]], t.groupby('ano').mun.nunique().iloc[[0,-1]], d[d.g.between(15,49)].groupby('ano')['pop'].sum().iloc[::5])
def estban():
    o=[]
    for y in range(2000,2026):
        z=zipfile.ZipFile(R/f'data/raw/estban/{y}12.zip')
        with z.open(z.namelist()[0]) as fh: h=[fh.readline().decode('latin1') for _ in range(3)][2].strip().split(';')
        c=[k for k in h if k.startswith(('VERBETE_160','VERBETE_169'))]+['CODMUN_IBGE']
        with z.open(z.namelist()[0]) as fh: d=pd.read_csv(fh,sep=';',skiprows=2,encoding='latin1',usecols=lambda k:k in c,dtype=str)
        d=d.apply(pd.to_numeric,errors='coerce').rename(columns=lambda k:{'160':'cred','169':'imob'}.get(k[8:11],'mun') if k.startswith('VERB') else 'mun')
        d=d.dropna(subset=['mun']); d['mun']=(d.mun//10).astype(int); a=d.groupby('mun',as_index=False)[['cred','imob']].sum(); a['ano']=y; o.append(a)
    d=pd.concat(o); d.to_parquet(P/'estban.parquet'); print(d.groupby('ano')[['cred','imob']].sum()/1e9)
def sid(n): 
    j=json.load(open(R/f'data/raw/sidra/{n}.json')); d=pd.DataFrame(j[1:]); d['v']=pd.to_numeric(d.V,errors='coerce'); d['mun']=d.D1C.astype(int)//10; return d
def censo():
    a=None
    for y,n,col in((2000,'ocup2000','D5C'),(2010,'ocup2010','D4C'),(2022,'ocup2022','D4C')):
        d=sid(n)
        if col not in d or not d[col].isin(['1055']).any(): col=[c for c in d if c.endswith('C') and d[c].isin(['1055']).any()][0]
        # SIDRA usa '-' para zero absoluto
        d.loc[d.V=='-','v']=0
        p=d.pivot_table(index='mun',columns=col,values='v',aggfunc='first'); tot=p[[c for c in p if c in('0','95826')][0]]
        q=pd.DataFrame({f'prop{y}':p[[c for c in p if c in('2518','73554')][0]]/tot,f'pagando{y}':p[[c for c in p if c in('3468','9893','4343')][0]]/tot,f'aluguel{y}':p['1055']/tot,f'dom{y}':tot})
        a=q if a is None else a.join(q,how='outer')
    u=sid('urb2000'); u=u.pivot_table(index='mun',columns='D4C',values='v'); a['urb2000']=u['1'].fillna(0)/u['0']
    a['renda2000']=sid('renda2000').set_index('mun').v
    r=sid('renda2010'); vs=r[['D2C','D2N']].drop_duplicates().values.tolist(); print(vs)
    v=[c for c,nm in vs if 'médio' in nm][0]; r=r[r.D2C==v]; a['rendapc2010']=r.groupby('mun').v.first()
    a.reset_index().to_parquet(P/'censo_mun.parquet'); print(a.describe().T.to_string())
def pib():
    d=pd.concat([sid('pib_mun_a'),sid('pib_mun_b')]); d['ano']=d.D3C.astype(int); d=d[['mun','ano','v']].rename(columns={'v':'pib'}); d.to_parquet(P/'pib_mun.parquet'); print(d.groupby('ano').pib.sum().iloc[[0,-1]]/1e9)
{'pop':pop,'estban':estban,'censo':censo,'pib':pib}[sys.argv[1]]()
