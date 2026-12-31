"""Viabilidade do desenho nos limites de renda do MCMV-FGTS com contratos PUBLICOS.
PRIVACIDADE: so se guarda a IDADE em anos; nenhum cruzamento com outra base individual e feito ou permitido.
Uso: converter | testar"""
import sys,zipfile,io,numpy as np,pandas as pd,pyarrow as pa,pyarrow.parquet as pq
from pathlib import Path
R=Path(__file__).resolve().parents[1]; P=R/'data/processed'; T=R/'results/tables'; OUT=P/'fgts_contratos.parquet'
br=lambda s:pd.to_numeric(s.str.replace('.','',regex=False).str.replace(',','.',regex=False),errors='coerce').astype('float32')
def converter():
    f=next(p for p in(R/'data/raw/mcmv/fgts_analitico_seg.zip',R/'data/raw/mcmv/fgts_analitico.zip') if p.exists()); z=zipfile.ZipFile(f); n=z.namelist()[0]; h=pd.read_csv(z.open(n),sep=';',encoding='latin1',nrows=3,dtype=str); print(n,z.getinfo(n).file_size/1e9,'GB'); print(h.drop(columns=[c for c in h if 'nasc' in c.lower()]).T.to_string())
    use=[c for c in h if any(k in c.lower() for k in('cod_ibge','data_assin','vlr_fin','desconto','vlr_compra','renda_fam','programa','taxa','cotista','nascimento','compatib','sexo','amortiz','qtd_uh'))]; w=None; N=0
    for d in pd.read_csv(z.open(n),sep=';',encoding='latin1',dtype=str,usecols=use,chunksize=400_000):
        g=lambda k:d[next(c for c in use if k in c.lower())]
        dt=pd.to_datetime(g('data_assin').str[:10],format='mixed',dayfirst=not g('data_assin').iloc[0][:4].isdigit(),errors='coerce'); nas=pd.to_numeric(g('nascimento').str.extract(r'((?:19|20)\d{2})')[0],errors='coerce')
        o=pd.DataFrame(dict(mun=pd.to_numeric(g('cod_ibge').str.replace('.',''),errors='coerce'),ano=dt.dt.year,mes=dt.dt.month,renda=br(g('renda_fam')),taxa=br(g('taxa')),financ=br(g('vlr_fin')),compra=br(g('vlr_compra')),sub_fgts=br(g('desconto_fgts')),sub_ogu=br(g('desconto_ogu')),idade=dt.dt.year-nas,programa=g('programa'),faixa=g('compatib'),cotista=g('cotista'),sexo=g('sexo'),sistema=g('amortiz')))
        t=pa.Table.from_pandas(o.astype({c:'float32' for c in('mun','ano','mes','idade')}),preserve_index=False); w=w or pq.ParquetWriter(OUT,t.schema,compression='zstd'); w.write_table(t.cast(w.schema)); N+=len(o)
    w.close(); print(N,'contratos')
if __name__=='__main__' and sys.argv[1]=='converter': converter()
COR=[('F1/F2',2640,(2023,7),(2025,3)),('F2/F3',4400,(2023,1),(2025,3)),('F3/fora',8000,(2023,1),(2025,3)),('F2/F3',4000,(2018,1),(2020,8)),('F2/F3',4000,(2020,10),(2022,6)),('F1/F2',2850,(2025,5),(2026,3)),('F2/F3',4700,(2025,5),(2026,3)),('F1/F2',3200,(2026,5),(2026,11)),('F2/F3',5000,(2026,5),(2026,11))]
def rd(x,y,h):
    m=abs(x)<=h; x,y=x[m],y[m]; k=1-abs(x)/(h*1.0001); D=(x>0)*1.; X=np.column_stack([np.ones(len(x)),D,x,x*D]); A=np.linalg.inv((X*k[:,None]).T@X); b=A@((X*k[:,None]).T@y); u=(k*(y-X@b))[:,None]*X; V=A@(u.T@u)@A; return b[1],V[1,1]**.5,b[0]
def testar():
    import duckdb; c=duckdb.connect(); c.execute("set memory_limit='900MB';set threads=3"); o=[]
    for n,k,a,b in COR:
        d=c.execute(f"select renda,taxa,compra,financ,idade,(sexo='F')::int fem,(cotista='S')::int cot from '{OUT}' where ano*100+mes between {a[0]*100+a[1]} and {b[0]*100+b[1]} and renda between {k-400} and {k+400} and taxa between 1 and 15").df(); x=(d.renda-k).values.astype(float); r=dict(corte=n,valor=k,periodo=f'{a[1]:02d}/{a[0]}–{b[1]:02d}/{b[0]}',n_400=len(d))
        # densidade: contagens em faixas de R$10, excluindo multiplos de 100 (arredondamento); log-contagem local linear
        z=d.renda.round(2).values; nr=np.mod(np.round(z*100),10000)!=0; q=np.floor((x[nr]-1e-6)/10)*10+5; bc=pd.Series(q).value_counts().reindex(np.arange(-295,300,10),fill_value=0); t,s,_=rd(bc.index.values.astype(float),np.log(bc.values+.5),300); r.update(dens_log=t,dens_ep=s,razao_50=((x[nr]>0)&(x[nr]<=50)).sum()/max(1,((x[nr]>-50)&(x[nr]<=0)).sum()))
        for v in('taxa','idade','fem','cot','compra'): w=d[v].notna().values; t,s,b0=rd(x[w],d[v].values[w].astype(float),200); r.update({v:t,v+'_ep':s,v+'_base':b0})
        w=(abs(x)>25)&d.taxa.notna().values; r['taxa_rosca']=rd(x[w],d.taxa.values[w].astype(float),200)[0]; o.append(r)
    o=pd.DataFrame(o); o.to_csv(T/'viabilidade_rd_renda.csv',index=False); print(o[['corte','valor','periodo','n_400','taxa','taxa_ep','taxa_rosca','dens_log','dens_ep','razao_50']].round(3).to_string()); print(o[['valor','periodo','idade','idade_ep','fem','fem_ep','cot','cot_ep','compra','compra_ep','compra_base']].round(3).to_string())
    # mudanca de limites: banda que troca de faixa x bandas vizinhas
    p=[]
    for nm,lo,hi,m0 in(('F2 abr/2025',4400,4700,202504),('F1 abr/2025',2640,2850,202504),('F2 abr/2026',4700,5000,202604),('F1 abr/2026',2850,3200,202604)):
        L=hi-lo
        for q,(a,b) in dict(abaixo=(lo-L,lo),banda=(lo,hi),acima=(hi,hi+L)).items():
            for per,(i,f) in dict(antes=(m0-8 if m0%100>8 else m0-100+4,m0-1),depois=(m0+1,m0+7)).items():
                s=c.execute(f"select avg(taxa),count(*),avg(financ),median(idade),avg((idade between 20 and 39 and sexo='F')::int) from '{OUT}' where ano*100+mes between {i} and {f} and renda>{a} and renda<={b}").fetchone(); meses=len([1 for y in range(2024,2027) for m in range(1,13) if i<=y*100+m<=f]); p.append(dict(mudanca=nm,banda=q,periodo=per,janela=f'{i}-{f}',taxa=s[0],contratos_mes=s[1]/meses,financ=s[2],idade=s[3],fem_20_39=s[4]))
    p=pd.DataFrame(p); p.to_csv(T/'viabilidade_mudanca_limites.csv',index=False); v=p.pivot_table(index=['mudanca','banda'],columns='periodo',values=['taxa','contratos_mes','financ']); v['d_taxa']=v[('taxa','depois')]-v[('taxa','antes')]; v['d_contr_%']=(v[('contratos_mes','depois')]/v[('contratos_mes','antes')]-1)*100; print(v.round(2).to_string())
    print(duckdb.connect().execute(f"select ano::int ano,count(*) n,avg((sexo='F' and idade between 20 and 39)::int) mulher2039,count(*) filter(sexo='F' and idade between 20 and 39 and renda between 4000 and 4800) alvo from '{OUT}' where ano>=2018 group by 1 order by 1").df().round(3).to_string())
def poder():
    from scipy.stats import norm; z=norm.ppf(.975)+norm.ppf(.8); o=[]
    # base: probabilidade anual de nascimento de mulher 20-39 (SINASC/pop 2025)
    t=pd.read_csv(T/'taxas_idade_simples.csv'); t=t[(t.ano==2025)&t.idade.between(20,39)]; p0=t.n.sum()/t.w.sum(); print('p anual 20-39',round(p0,4)); sd=(p0*(1-p0))**.5
    for ef in(.02,.05,.10,.16):
        for anos in(1,3): pa_=1-(1-p0)**anos; s=(pa_*(1-pa_))**.5; d=ef*pa_; o.append(dict(efeito_relativo=ef,anos=anos,p_base=pa_,n_por_braco_simples=2*(z*s/d)**2,n_por_braco_rd=4*2*(z*s/d)**2,**{f'n_itt_adesao_{int(a*100)}%':2*(z*s/(d*a))**2 for a in(.02,.05,.1)}))
    o=pd.DataFrame(o); o.to_csv(T/'poder_microdados.csv',index=False); print(o.round(4).to_string())
def poder_did():
    """Poder do desenho recomendado: banda beneficiada x vizinhas, renda PRE-DETERMINADA, ITT. p por mulher-ano; correlacao intra-pessoa ignorada; EP de DiD com grupos de tamanho n (banda) e 2n (vizinhas), antes e depois."""
    from scipy.stats import norm; z=norm.ppf(.975)+norm.ppf(.8); t=pd.read_csv(T/'taxas_idade_simples.csv'); t=t[(t.ano==2025)&t.idade.between(20,39)]; p=t.n.sum()/t.w.sum(); o=[]
    for n in(100e3,250e3,500e3,1e6,2e6):
        ep=(p*(1-p)*(2/n+2/(2*n)))**.5; m=z*ep/p; o.append(dict(mulheres_na_banda=int(n),mde_itt_rel=m,**{f'mde_por_contrato_ades_{a}pp':m/(a/100) for a in(1,2,5)}))
    o=pd.DataFrame(o); o.to_csv(T/'poder_did_limites.csv',index=False); print(o.round(4).to_string())
def poder_final():
    from scipy.stats import norm; z=norm.ppf(.975)+norm.ppf(.8); t=pd.read_csv(T/'taxas_idade_simples.csv'); t=t[(t.ano==2025)&t.idade.between(20,39)]; p1=t.n.sum()/t.w.sum(); p=1-(1-p1)**3; o=[]
    # A: sorteios do Rio (IZA DP 16113: ~600 mil inscritos; 8.507 + 2.580 casas em 7 sorteios 2011-15; ocupacao ~0,50). Hipotese NOSSA: fracao de mulheres 20-39 entre sorteados
    for fr in(.10,.20,.30):
        for anos in(3,10):
            n=11087*fr; nc=600000*fr; q=1-(1-p1)**anos; m=z*(q*(1-q)*(1/n+1/nc))**.5/q; o.append(dict(estudo=f'A sorteio Rio, {anos} anos',n=int(n),adesao_liq=.5,p_base=q,mde_itt_rel=m,mde_por_tratado_rel=m/.5))
    # B: mudanca de limites. 3 anos; banda n, vizinhas 2n, antes e depois
    for n in(500e3,2e6,5e6,10e6):
        for a in(.01,.02,.04): m=z*(p*(1-p)*(2/n+2/(2*n)))**.5/p; o.append(dict(estudo='B limites',n=int(n),adesao_liq=a,mde_itt_rel=m,mde_por_tratado_rel=m/a))
    o=pd.DataFrame(o); o.to_csv(T/'poder_estudos.csv',index=False); print('p 3 anos',round(p,4)); print(o.round(4).to_string())
if __name__=='__main__' and sys.argv[1]=='poder': poder_final()
if __name__=='__main__' and sys.argv[1]=='testar': testar(); poder(); poder_did(); poder_final()
