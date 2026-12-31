"""Aquisicao e processamento incremental do SINASC (DATASUS, arquivos por UF de residencia).
Cada DBC: baixa -> descomprime em tmp -> le DBF por memmap em blocos -> grava Parquet enxuto -> apaga DBF.
Uso: 01_sinasc.py ANO_INI ANO_FIM [N_PROC]. Reexecutavel: pula o que ja existe."""
import os, sys, re, json, hashlib, subprocess, tempfile, struct, datetime as dt
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pyarrow as pa, pyarrow.parquet as pq, datasus_dbc
R = Path(__file__).resolve().parents[1]
RAW, OUT = R/'data/raw/sinasc', R/'data/processed/sinasc_micro'
TMP = Path(os.environ.get('GIRINO_TMP') or tempfile.gettempdir())  # descompactar o SINASC pede ate 2 GB livres
BASE = 'ftp://ftp.datasus.gov.br/dissemin/publicos/SINASC/'
COLS = ['CODMUNRES','DTNASC','IDADEMAE','ESCMAE','ESTCIVMAE','GESTACAO','SEMAGESTAC','GRAVIDEZ','QTDFILVIVO','QTDFILMORT','PARIDADE','RACACOR','RACACORMAE','CODMUNNATU']

def lista(ano):
    d = 'PRELIM/DNRES/' if ano >= 2026 else '1996_/Dados/DNRES/'
    txt = subprocess.run(['curl','-sS','--retry','4','-m','90',BASE+d],capture_output=True,text=True,check=True).stdout
    r = {}
    for l in txt.splitlines():
        n = l.split()[-1]
        m = re.fullmatch(r'DN([A-Z]{2})(\d{4})\.dbc', n, re.I)
        if m and int(m[2])==ano and m[1].upper() not in ('BR','EX'): r[m[1].upper()] = (BASE+d+n, int(l.split()[2]))
    return r

def ler_dbf(p):
    with open(p,'rb') as f:
        h = f.read(32); n, hl, rl = struct.unpack('<IHH', h[4:12]); flds=[]; off=1
        while True:
            b = f.read(32)
            if b[:1]==b'\r' or len(b)<32: break
            nm = b[:11].split(b'\0')[0].decode('latin1').upper(); flds.append((nm,off,b[16])); off += b[16]
    n = min(n, (Path(p).stat().st_size-hl)//rl)
    return n, np.memmap(p, dtype=np.uint8, mode='r', offset=hl, shape=(n,rl)), {a:(o,l) for a,o,l in flds}

def num(mm, f, col, a, b):
    """campo texto -> inteiro; vazio ou nao numerico -> -1"""
    n = b-a
    if col not in f: return np.full(n,-1,np.int32)
    o,l = f[col]; x = np.asarray(mm[a:b,o:o+l]); v = np.zeros(n,np.int64); any_=np.zeros(n,bool); bad=np.zeros(n,bool)
    for j in range(l):
        c = x[:,j]; dg = (c>=48)&(c<=57)
        v = np.where(dg, v*10+(c.astype(np.int64)-48), v); any_|=dg; bad |= ~dg & (c!=32) & (c!=0)
    return np.where(any_&~bad, v, -1)

def proc(a):
    uf, ano, url, tam = a
    out = OUT/f'ano={ano}'/f'{uf}.parquet'
    raw = RAW/str(ano)/url.split('/')[-1]
    try:
        raw.parent.mkdir(parents=True,exist_ok=True)
        if not raw.exists() or raw.stat().st_size!=tam:
            subprocess.run(['curl','-sS','--retry','5','--retry-delay','3','-m','900','-o',str(raw),url],check=True)
        if raw.stat().st_size!=tam: raise IOError(f'tamanho {raw.stat().st_size}!={tam}')
        sha = hashlib.sha256(raw.read_bytes()).hexdigest()
        if out.exists(): return dict(uf=uf,ano=ano,url=url,bytes=tam,sha256=sha,n=pq.read_metadata(out).num_rows,cols=None)
        out.parent.mkdir(parents=True,exist_ok=True)
        with tempfile.TemporaryDirectory(dir=TMP) as td:
            dbf=f'{td}/x.dbf'; datasus_dbc.decompress(str(raw),dbf)
            n,mm,f = ler_dbf(dbf); w=None; tp=out.with_suffix('.tmp')
            for i in range(0,n,200_000):
                j=min(n,i+200_000); d={c:num(mm,f,c,i,j) for c in COLS}
                dn=d.pop('DTNASC')  # ddmmaaaa
                t={'mun':np.where(d['CODMUNRES']>999999,d['CODMUNRES']//10,d['CODMUNRES']).astype(np.int32),
                   'ano_nasc':(dn%10000).astype(np.int16),'mes_nasc':(dn//10000%100).astype(np.int8),'dia':(dn//1000000).astype(np.int8)}
                for c,k in [('IDADEMAE','idade'),('ESCMAE','esc'),('ESTCIVMAE','estciv'),('GESTACAO','gest'),('SEMAGESTAC','sem'),('GRAVIDEZ','gravidez'),('QTDFILVIVO','fvivo'),('QTDFILMORT','fmort'),('PARIDADE','paridade'),('RACACOR','raca'),('RACACORMAE','racamae')]:
                    t[k]=np.clip(d[c],-1,99).astype(np.int8)
                tb=pa.table(t); w=w or pq.ParquetWriter(tp,tb.schema,compression='zstd'); w.write_table(tb)
            w.close(); tp.rename(out)
        return dict(uf=uf,ano=ano,url=url,bytes=tam,sha256=sha,n=n,cols=sorted(set(COLS)&set(f)))
    except Exception as e: return dict(uf=uf,ano=ano,url=url,erro=repr(e))

if __name__=='__main__':
    a0,a1=int(sys.argv[1]),int(sys.argv[2]); np_=int(sys.argv[3]) if len(sys.argv)>3 else 2
    M=R/'data/raw/sinasc/manifesto'; M.mkdir(parents=True,exist_ok=True)
    with ProcessPoolExecutor(np_) as ex:
        for ano in range(a0,a1+1):
            l=lista(ano); r=list(ex.map(proc,[(u,ano,*v) for u,v in sorted(l.items())]))
            (M/f'{ano}.json').write_text(json.dumps(dict(coleta=dt.datetime.now().isoformat(),arquivos=r)))
            er=[x for x in r if 'erro' in x]; print(ano,len(r),'UF',sum(x.get('n',0) for x in r),'nasc; erros',er,flush=True)
