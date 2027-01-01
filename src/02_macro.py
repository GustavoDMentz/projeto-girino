"""Baixa series macro/credito (BCB SGS, Focus, FipeZap) e tabelas IBGE/SIDRA. Paralelo leve; grava bruto + manifesto."""
import json, hashlib, datetime as dt, time, sys, urllib.parse
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import requests
R=Path(__file__).resolve().parents[1]; D=R/'data/raw/macro'; D.mkdir(parents=True,exist_ok=True)
S=requests.Session(); S.headers['User-Agent']='pesquisa-academica/1.0'
SGS={432:'Meta Selic (% a.a., diaria)',4189:'Selic acumulada no mes anualizada (% a.a.)',433:'IPCA (% m/m)',13522:'IPCA 12 meses (%)',189:'IGP-M (% m/m)',
20774:'Taxa juros credito direcionado PF imobiliario total (% a.a.)',20772:'Taxa juros PF imobiliario taxas de mercado (% a.a.)',20773:'Taxa juros PF imobiliario taxas reguladas (% a.a.)',
20704:'Concessoes PF imobiliario total (R$ mi)',20702:'Concessoes PF imobiliario mercado',20703:'Concessoes PF imobiliario reguladas',
20612:'Saldo PF imobiliario total (R$ mi)',20610:'Saldo PF imob mercado',20611:'Saldo PF imob reguladas',
20714:'Taxa media de juros total (% a.a.)',20740:'Taxa juros livres PF (% a.a.)',
29034:'Comprometimento de renda das familias com servico da divida (%)',29037:'Endividamento das familias (%)',29038:'Endividamento exceto habitacional (%)',29035:'Comprometimento exceto habitacional',
21340:'IVG-R (indice)',24363:'IBC-Br (indice)',24369:'Desocupacao PNADC (%)',24364:'IBC-Br dessaz.',7806:'Swap DI x pre 360d (% a.a.)',226:'TR (% )',10777:'Rendimento medio PME',28763:'Emprego formal',11753:'Cambio real efetivo',4380:'PIB mensal (R$ mi)',1619:'Salario minimo'}
def sgs(c):
    f=D/f'sgs_{c}.json'
    if f.exists(): return c,'cache',''
    out=[]
    for a,b in ((1999,2008),(2009,2017),(2018,2026)):
        u=f'https://api.bcb.gov.br/dados/serie/bcdata.sgs.{c}/dados?formato=json&dataInicial=01/01/{a}&dataFinal=31/12/{b}'
        for k in range(4):
            try:
                r=S.get(u,timeout=60)
                if r.status_code==200: out+=r.json(); break
                if r.status_code==404: break
            except Exception: pass
            time.sleep(1.5)
        else: return c,'ERRO',f'{a}-{b}'
    f.write_text(json.dumps(out)); return c,len(out),(out[0]['data'],out[-1]['data'],out[-1]['valor']) if out else ''
def arq(a):
    n,u=a; f=D/n
    if f.exists(): return n,'cache',''
    for k in range(3):
        try:
            r=S.get(u,timeout=200)
            if r.status_code==200: f.write_bytes(r.content); return n,len(r.content),''
            e=f'{r.status_code} {r.text[:150]}'
        except Exception as x: e=repr(x)
        time.sleep(2)
    return n,'ERRO',e
O='https://olinda.bcb.gov.br/olinda/servico/'
F=[('fipezap.xlsx','https://downloads.fipe.org.br/indices/fipezap/fipezap-serieshistoricas.xlsx'),
('focus_selic.csv',O+'Expectativas/versao/v1/odata/ExpectativasMercadoSelic?$format=text/csv&$select=Data,Reuniao,Media,Mediana,DesvioPadrao,baseCalculo'),
('focus_ipca12.csv',O+"Expectativas/versao/v1/odata/ExpectativasMercadoInflacao12Meses?$format=text/csv&$filter=Indicador%20eq%20'IPCA'&$select=Data,Suavizada,Mediana,baseCalculo"),
('copom.json','https://www.bcb.gov.br/api/servico/sitebcb/historicotaxasjuros'),
('mercimob_uf.csv',O+"MercadoImobiliario/versao/v1/odata/mercadoimobiliario?$format=text/csv&$filter=startswith(Info,'credito_estoque_carteira_credito_pf')%20or%20startswith(Info,'credito_contratacao')"),
('mercimob_imoveis.csv',O+"MercadoImobiliario/versao/v1/odata/mercadoimobiliario?$format=text/csv&$filter=startswith(Info,'imoveis_valor')"),
('ibge_municipios.json','https://servicodados.ibge.gov.br/api/v1/localidades/municipios?view=nivelado'),
('meta_1435.json','https://servicodados.ibge.gov.br/api/v3/agregados/1435/metadados'),('meta_2612.json','https://servicodados.ibge.gov.br/api/v3/agregados/2612/metadados'),
('meta_3168.json','https://servicodados.ibge.gov.br/api/v3/agregados/3168/metadados'),('agregados.json','https://servicodados.ibge.gov.br/api/v3/agregados'),
('malha_mun.json','https://servicodados.ibge.gov.br/api/v3/malhas/paises/BR?formato=application/vnd.geo+json&qualidade=minima&intrarregiao=municipio')]
if __name__=='__main__':
    with ThreadPoolExecutor(5) as ex:
        a=ex.map(sgs,SGS); b=ex.map(arq,F)
        a,b=list(a),list(b)
        for x in a: print(x[0],SGS[x[0]],x[1],x[2])
        for x in b: print(x)
    (D/'manifesto.json').write_text(json.dumps(dict(coleta=dt.datetime.now().isoformat(),sgs=SGS,arquivos={n:u for n,u in F},sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in D.iterdir() if p.name!='manifesto.json'}),ensure_ascii=False,indent=1))
    if any(x[1]=='ERRO' for x in a+b): raise SystemExit('Download incompleto: rode de novo; o que ja baixou e reaproveitado.')
