"""SINASC micro -> contagens mun x mes (nascimento e concepcao) + taxas nacionais/UF + matriz de razoes padronizadas por idade.
Razao padronizada y_mt = nascimentos_mt / sum_a(taxa_nacional_at * mulheres_amt): remove composicao etaria e choques nacionais comuns."""
import duckdb,sys,os,tempfile
from pathlib import Path
R=Path(__file__).resolve().parents[1]; P=R/'data/processed'; INI,FIM='2000-01-01','2025-12-01'
c=duckdb.connect(); c.execute("set memory_limit='1300MB'; set threads=3; set preserve_insertion_order=false; "); c.execute(f"set temp_directory='{os.environ.get('GIRINO_TMP') or tempfile.gettempdir()}/girino_duck'")
# semanas: SEMAGESTAC (2011+) ou ponto medio da categoria; concepcao ~ nascimento - (semanas*7-14) dias
c.execute(f"""create view s as select mun::int mun, make_date(ano_nasc::int,mes_nasc::int,least(greatest(dia::int,1),28)) dn, idade::int idade, esc::int esc, fvivo::int fvivo, gest::int gest, sem::int sem,
 case when sem between 19 and 45 then sem when gest=1 then 21 when gest=2 then 25 when gest=3 then 30 when gest=4 then 35 when gest=6 then 42 else 39 end::int w, ano::int arq
 from read_parquet('{P}/sinasc_micro/*/*.parquet',hive_partitioning=true) where ano_nasc between 1999 and 2026 and mes_nasc between 1 and 12""")
c.execute(f"""copy (with t as (select mun, date_trunc('month',dn)::date mn, date_trunc('month',dn - (w*7-14)::int)::date mc, case when idade between 10 and 54 then least(greatest(idade//5*5,15),45) else -1 end fx, esc, fvivo from s where arq<=2025),
 u as (select 'n' base,mun,mn mes,fx,esc,fvivo from t union all select 'c',mun,mc,fx,esc,fvivo from t)
 select base,mun,mes,fx::int fx,count(*)::int n,count_if(fvivo=0)::int n1,count_if(fvivo>=0)::int npar,count_if(esc=5)::int nsup,count_if(esc between 1 and 3)::int nbaixa,count_if(esc between 1 and 5)::int nesc from u where mes between date '{INI}' and date '{FIM}' group by all) to '{P}/nasc_mun_mes.parquet' (format parquet,compression zstd)""")
c.execute(f"""copy (select arq ano,count(*) n,avg((idade not between 10 and 54)::int) idade_inv,avg((esc not between 1 and 5)::int) esc_inv,avg((fvivo<0)::int) paridade_aus,avg((fvivo=0)::int) primeiro,avg((sem not between 19 and 45)::int) sem_aus,avg((gest not between 1 and 6)::int) gest_aus,avg(idade) filter(idade between 10 and 54) idade_media, avg((mun%10000=0)::int) mun_ign from s group by 1 order by 1) to '{R}/results/tables/qualidade_sinasc.csv' (header)""")
print(c.sql(f"select * from '{R}/results/tables/qualidade_sinasc.csv'").df().round(4).to_string())
# mulheres por faixa: interpolacao linear mensal entre meados de ano (10-14 alocado ao numerador 15-19, convencao usual)
c.execute(f"""create table wf as select ano::int ano,mun,case when idade>=45 then 45 else idade//5*5 end::int fx,sum(mulheres)::double w from '{P}/pop_fem.parquet' where idade between 15 and 49 group by all""")
c.execute(f"""copy (with g as (select unnest(generate_series(date '{INI}',date '{FIM}',interval 1 month))::date mes), k as (select mes, year(mes - interval 6 month) a0, ((month(mes)-7+12)%12)/12.0 f from g)
 select k.mes,x.mun,x.fx,(x.w*(1-f)+coalesce(y.w,x.w)*f)::float w from k join wf x on x.ano=greatest(a0,2000) left join wf y on y.ano=a0+1 and y.mun=x.mun and y.fx=x.fx where a0>=2000 or true) to '{P}/mulheres_mes.parquet' (format parquet,compression zstd)""")
for b in 'nc':
    c.execute(f"""create or replace table tx as select a.mes,a.fx,n,n1,npar,w,n/w t,n1/w t1 from (select mes,fx,sum(n) n,sum(n1) n1,sum(npar) npar from '{P}/nasc_mun_mes.parquet' where base='{b}' and fx>0 group by 1,2) a join (select mes,fx,sum(w) w from '{P}/mulheres_mes.parquet' group by 1,2) q using(mes,fx)""")
    c.execute(f"copy tx to '{P}/tx_nac_{b}.parquet' (format parquet)")
    c.execute(f"""copy (with e as (select m.mun,m.mes,sum(m.w*t) e,sum(m.w*t1) e1,sum(m.w) w,{','.join(f"sum(m.w*t) filter(fx in {f}) e_{k}" for k,f in dict(j='(15,20)',m='(25,30)',v='(35,40,45)').items())} from '{P}/mulheres_mes.parquet' m join tx using(mes,fx) group by 1,2),
     o as (select mun,mes,sum(n) n,sum(n1) n1,sum(nsup) nsup,sum(nesc) nesc,{','.join(f"sum(n) filter(fx in {f}) n_{k}" for k,f in dict(j='(15,20)',m='(25,30)',v='(35,40,45)').items())} from '{P}/nasc_mun_mes.parquet' where base='{b}' and fx>0 group by 1,2)
     select e.*,coalesce(o.n,0)::int n,coalesce(o.n1,0)::int n1,coalesce(nsup,0)::int nsup,coalesce(nesc,0)::int nesc,coalesce(n_j,0)::int n_j,coalesce(n_m,0)::int n_m,coalesce(n_v,0)::int n_v from e left join o using(mun,mes)) to '{P}/painel_{b}.parquet' (format parquet,compression zstd)""")
print(c.sql(f"select year(mes) ano,sum(t*5*12)/12 tft from '{P}/tx_nac_n.parquet' group by 1 order by 1").df().round(3).T.to_string())
print(c.sql(f"select count(distinct mun),count(*),sum(n) from '{P}/painel_n.parquet'").fetchall())
