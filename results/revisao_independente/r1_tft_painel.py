"""Revisor: TFT anual e painel municipal reconstruidos do microdado (sem lib.py). Nao le o dia de nascimento."""
import duckdb,pandas as pd,numpy as np
from pathlib import Path
R=Path(__file__).resolve().parents[2]; P=R/'data/processed'; O=Path('/tmp/revisor_girino'); O.mkdir(exist_ok=True)
c=duckdb.connect(); c.execute("set memory_limit='1GB'; set threads=2; set temp_directory='/tmp/revisor_girino/t'; set preserve_insertion_order=false")
c.execute(f"""copy (select mun::int mun, ano_nasc::int a, mes_nasc::int m, idade::int idade, count(*)::int n, count_if(fvivo=0)::int n1
 from read_parquet('{P}/sinasc_micro/*/*.parquet',hive_partitioning=true) where ano::int<=2025 group by all) to '{O}/cel.parquet' (format parquet)""")
print(c.sql(f"select sum(n) total, sum(n) filter(a between 2000 and 2025 and m between 1 and 12) validos, sum(n) filter(mun%10000=0) ignorado, count(distinct mun) codigos from '{O}/cel.parquet'").df())
print('nasc de ano t em arquivo != t', c.sql(f"select count(*) from read_parquet('{P}/sinasc_micro/*/*.parquet',hive_partitioning=true) where ano::int<=2025 and ano_nasc<>ano::int").fetchall())
# TFT por idade simples, populacao de meio de ano
b=c.sql(f"select a,idade,sum(n) n from '{O}/cel.parquet' where a between 2000 and 2025 group by all").df(); w=c.sql(f"select ano a,idade::int idade,sum(mulheres)::double w from '{P}/pop_fem.parquet' group by all").df()
d=w.merge(b,how='left').fillna(0); d=d[d.a<=2025]; k=d[d.idade.between(15,49)]; t=(k.n/k.w).groupby(k.a).sum().rename('idade_simples_15_49')
g=d.assign(f=(d.idade//5*5).clip(15,45)); num=g.groupby(['a','f']).n.sum(); den=g[g.idade.between(15,49)].groupby(['a','f']).w.sum(); t5=(num/den*5).groupby('a').sum().rename('quinquenal_10_54')
pub=pd.read_csv(R/'results/tables/tft_anual.csv').set_index('mes').tft.rename('publicado'); x=pd.concat([t,t5,pub],axis=1); x['dif']=x.quinquenal_10_54-x.publicado; print(x.round(4).to_string())
s=(num/den*1000).unstack().round(1); print(s.loc[[2000,2025]]); z=d[d.idade.between(15,19)].groupby('a')[['n','w']].sum(); print('15-19 sem 10-14:',(z.n/z.w*1000).round(1).loc[[2000,2025]].to_dict())
f=c.sql(f"select a, avg((idade between 10 and 54)::int*1.0*1) x, sum(n) n from '{O}/cel.parquet' where a>=2000 group by a order by a").df(); print((f.n.pct_change()*100).round(2).iloc[-3:].tolist())
k=d.assign(co=d.a-d.idade); q=k[k.idade.between(15,24)&k.co.isin([1986,2001])]; print((q.n/q.w).groupby(q.co).sum())
