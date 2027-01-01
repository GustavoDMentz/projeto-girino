"""Populacao (DATASUS/SVS por idade simples), ESTBAN (dez. de cada ano), SIDRA municipal/UF. Paralelo leve, reexecutavel."""
import json,hashlib,sys,time,subprocess,datetime as dt
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import requests
R=Path(__file__).resolve().parents[1]; S=requests.Session(); S.headers['User-Agent']='pesquisa-academica/1.0'
J=[]
for y in range(2000,2027): J.append((f'pop/POPSBR{y%100:02d}.zip',[f'ftp://ftp.datasus.gov.br/dissemin/publicos/IBGE/POPSVS/POPSBR{y%100:02d}.zip']))
B='https://www.bcb.gov.br/content/estatisticas/estatistica_bancaria_estban/municipio/'
for y in range(2000,2026): J.append((f'estban/{y}12.zip',[B+f'{y}12_ESTBAN.ZIP',B+f'{y}12_ESTBAN.csv.zip',B+f'{y}12_ESTBAN.zip']))
def sid(n,p): J.append((f'sidra/{n}.json',['https://apisidra.ibge.gov.br/values'+p+'?formato=json']))
sid('ocup2000','/t/1435/n6/all/v/96/p/2000/c1/0/c63/0,2518,3468,1055'); sid('ocup2010','/t/3216/n6/all/v/96/p/2010/c63/0,2518,9893,1055')
sid('urb2000','/t/1435/n6/all/v/96/p/2000/c1/0,1/c63/0'); sid('renda2000','/t/2415/n6/all/v/878/p/2000/c63/95826'); sid('renda2010','/t/3563/n6/all/v/all/p/2010')
sid('ocup2022','/t/9930/n6/all/v/381/p/2022/c63/95826,73554,4343,1055')
sid('pib_mun_a','/t/5938/n6/all/v/37/p/2002-2011'); sid('pib_mun_b','/t/5938/n6/all/v/37/p/2012-2024')
sid('desemp_uf','/t/4099/n3/all/v/4099/p/all'); sid('rend_uf','/t/5436/n3/all/v/5932/p/all/c2/6794'); sid('rend_uf_mulher','/t/5436/n3/all/v/5932/p/all/c2/5')
sid('partic_uf_sexo','/t/4093/n3/all/v/4096/p/all/c2/5'); sid('inform_uf','/t/4708/n3/all/v/12466/p/all')
sid('rend_cap','/t/5436/n6/all/v/5932/p/all/c2/6794'); sid('desemp_cap','/t/4099/n6/all/v/4099/p/all')
J.append(('pop/listatcu.txt',['ftp://ftp.datasus.gov.br/dissemin/publicos/IBGE/POPTCU/']))
sid('ipca_aluguel','/t/7060/n1/all/v/63/p/all/c315/7447'); sid('rc_nasc','/t/2612/n1/all/v/all/p/all/c2/0'); sid('casamentos_uf','/t/4412/n3/all/v/all/p/all')
def get(j):
    n,us=j; f=R/'data/raw'/n; f.parent.mkdir(parents=True,exist_ok=True)
    if f.exists() and f.stat().st_size>300: return n,'cache',us[0]
    e=''
    for u in us:
        for k in range(2):
            try:
                if u.startswith('ftp'):
                    t=f.with_name(f.name+'.part'); subprocess.run(['curl','-sS','--retry','3','-m','300','-o',str(t),u],check=True); t.rename(f); return n,f.stat().st_size,u
                r=S.get(u,timeout=150)
                if r.status_code==200 and not r.content[:15].lower().startswith(b'<!doctype'): f.write_bytes(r.content); return n,len(r.content),u
                e=f'{r.status_code} {r.text[:160]}'
                if r.status_code in(400,404): break
            except Exception as x: e=repr(x)[:200]
            time.sleep(1)
    return n,'ERRO',e
if __name__=='__main__':
    with ThreadPoolExecutor(6) as ex: r=list(ex.map(get,J))
    for x in r:
        if x[1]=='ERRO' or 'sidra' in x[0]: print(x)
    print(sum(x[1]!='ERRO' for x in r),'ok de',len(r))
    (R/'data/raw/manifesto_municipal.json').write_text(json.dumps(dict(coleta=dt.datetime.now().isoformat(),itens=[dict(arq=a,url=u,sha256=hashlib.sha256((R/'data/raw'/a).read_bytes()).hexdigest()) for a,s,u in r if s!='ERRO']),indent=1))
    if any(x[1]=='ERRO' for x in r): raise SystemExit('Download incompleto: rode de novo; o que ja baixou e reaproveitado.')
