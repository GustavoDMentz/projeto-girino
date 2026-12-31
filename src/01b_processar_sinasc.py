"""Converte os DBC ja baixados (nao faz rede). Reexecutavel. Uso: 01b_processar_sinasc.py [N_PROC]"""
import sys,importlib,json,datetime as dt,re
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0,str(Path(__file__).parent)); m=importlib.import_module('01_sinasc')
def tarefas():
    L={}
    for l in (m.RAW/'manifesto/lista.txt').read_text().splitlines():
        p=l.split(); n=p[0].split('/')[-1]; q=re.fullmatch(r'DN([A-Z]{2})(20\d{2})\.dbc',n,re.I)
        if q and q[1].upper() not in('BR','EX'): L[(q[1].upper(),int(q[2]))]=(p[0],int(p[1]))
    return [(u,a,x,t) for (u,a),(x,t) in sorted(L.items())]
if __name__=='__main__':
    T=tarefas(); pend=[t for t in T if (m.RAW/str(t[1])/t[2].split('/')[-1]).exists()]
    novos=[t for t in pend if '--manifesto' in sys.argv or not (m.OUT/f'ano={t[1]}'/f'{t[0]}.parquet').exists()]
    with ProcessPoolExecutor(2) as ex: r=list(ex.map(m.proc,novos))
    er=[x for x in r if 'erro' in x]; print(dt.datetime.now().time(),'esperados',len(T),'baixados',len(pend),'convertidos agora',len(r)-len(er),'erros',er,flush=True)
    if '--manifesto' in sys.argv: (m.RAW/'manifesto/manifesto.json').write_text(json.dumps(dict(coleta=dt.datetime.now().isoformat(),arquivos=r)))
