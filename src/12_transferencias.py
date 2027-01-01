"""Bolsa Familia/Auxilio Brasil (MDS/SAGI) e matriculas em creche (INEP) por municipio-ano."""
import sys,json,time,subprocess,zipfile,hashlib,datetime as dt,numpy as np,pandas as pd,requests
from pathlib import Path; from concurrent.futures import ThreadPoolExecutor
R=Path(__file__).resolve().parents[1]; P=R/'data/processed'; B=R/'data/raw/mds'; I=R/'data/raw/inep'; B.mkdir(parents=True,exist_ok=True); I.mkdir(parents=True,exist_ok=True)
S=requests.Session(); FL='codigo_ibge,anomes_s,qtd_familias_beneficiarias_bolsa_familia_i,valor_repassado_bolsa_familia_f,pab_qtd_fam_benef_i,pab_valor_pago_d,pab_extraordinario_valor_pago_d'
def mds(am):
    f=B/f'{am}.json'
    if f.exists(): return am,'cache'
    for k in range(4):
        try:
            r=S.get('https://aplicacoes.mds.gov.br/sagi/servicos/misocial',params=dict(q='*:*',wt='json',rows=6000,fq=f'anomes_s:{am} AND tipo_s:mes_mu',fl=FL),timeout=90); d=r.json()['response']
            if d['numFound']==len(d['docs']): f.write_text(json.dumps(d['docs'])); return am,len(d['docs'])
        except Exception as e: x=repr(e)[:90]
        time.sleep(2)
    return am,'ERRO'
def inep(y):
    f=I/f'censo_escolar_{y}.zip'
    if f.exists(): return y,'cache'
    # O servidor do INEP corta conexoes: retoma de onde parou e so aceita o zip inteiro.
    t=f.with_suffix('.part'); u=f'https://download.inep.gov.br/dados_abertos/microdados_censo_escolar_{y}.zip'
    for k in range(10):
        c=subprocess.run(['curl','-fsSL','-C','-','--connect-timeout','30','--speed-time','60','--speed-limit','1000','-o',str(t),u],capture_output=True).returncode
        if t.exists() and zipfile.is_zipfile(t):
            with zipfile.ZipFile(t) as z: ok=z.testzip() is None
            if ok: t.rename(f); return y,f.stat().st_size
        if c in(0,22,33): t.unlink(missing_ok=True)  # resposta invalida ou servidor sem retomada: recomeca
        time.sleep(3*(k+1))
    return y,'ERRO'
def baixar():
    with ThreadPoolExecutor(5) as ex: a=list(ex.map(mds,[f'{y}{m:02d}' for y in range(2004,2026) for m in(2,5,8,11)])); 
    with ThreadPoolExecutor(4) as ex: b=list(ex.map(inep,range(2007,2025)))
    print('erros',[x for x in a+b if x[1]=='ERRO'],'| municipios por mes: min',min([x[1] for x in a if isinstance(x[1],int)] or [0]))
    (R/'data/raw/manifesto_transferencias.json').write_text(json.dumps(dict(coleta=dt.datetime.now().isoformat(),sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for d in(B,I) for p in sorted(d.iterdir()) if p.is_file() and p.suffix!='.part'}),indent=1))
    if any(x[1]=='ERRO' for x in a+b): sys.exit('Download incompleto: rode de novo; o que ja baixou e reaproveitado.')
def processar():
    d=pd.concat([pd.DataFrame(json.loads(f.read_text())) for f in sorted(B.glob('*.json'))]).fillna(0); am=d.anomes_s.astype(int); ab=(am>=202111)&(am<=202302)
    d['fam']=np.where(ab,d.pab_qtd_fam_benef_i,d.qtd_familias_beneficiarias_bolsa_familia_i); d['val']=np.where(ab,d.pab_valor_pago_d+d.pab_extraordinario_valor_pago_d,d.valor_repassado_bolsa_familia_f)
    ip=pd.read_parquet(P/'macro_mensal.parquet').set_index('mes').ip; d['val']*=(ip.dropna().iloc[-1]/pd.to_datetime(d.anomes_s,format='%Y%m').map(ip)).values; d['mun']=d.codigo_ibge.astype(int); d['mun']=np.where(d.mun>999999,d.mun//10,d.mun); d['ano']=am//100
    print((d.groupby('anomes_s').fam.sum()/1e6).round(2).iloc[1::4].to_dict()); print('nov21-fev23',(d[ab].groupby('anomes_s').fam.sum()/1e6).round(2).to_dict())
    z=d[d.fam==0].groupby('anomes_s').size(); print('meses com muitos zeros',z[z>100].to_dict()); d.loc[d.fam==0,['fam','val']]=np.nan
    d.groupby(['mun','ano'],as_index=False)[['fam','val']].mean().to_parquet(P/'bolsa_familia.parquet'); o=[]
    for y in range(2007,2025):
        z=zipfile.ZipFile(I/f'censo_escolar_{y}.zip'); n=[k for k in z.namelist() if k.lower().endswith('.csv') and 'ed_basica' in k.lower()]; n=n or [k for k in z.namelist() if k.lower().endswith('.csv')]
        h=pd.read_csv(z.open(n[0]),sep=';',encoding='latin1',nrows=0).columns; c=[k for k in('CO_MUNICIPIO','QT_MAT_INF_CRE','TP_DEPENDENCIA') if k in h]
        if len(c)<3: print(y,n[:3],'colunas ausentes',c); continue
        a=pd.concat(q.assign(pub=q.QT_MAT_INF_CRE.where(q.TP_DEPENDENCIA<4,0)).groupby('CO_MUNICIPIO')[['QT_MAT_INF_CRE','pub']].sum() for q in pd.read_csv(z.open(n[0]),sep=';',encoding='latin1',usecols=c,chunksize=60000)).groupby(level=0).sum().reset_index(); a.columns=['mun','creche','creche_pub']; a['mun']//=10; a['ano']=y; o.append(a)
    o=pd.concat(o); o.to_parquet(P/'creche.parquet'); print((o.groupby('ano').creche.sum()/1e6).round(3).to_dict())
if __name__=='__main__': {'baixar':baixar,'processar':processar}[sys.argv[1]]()
