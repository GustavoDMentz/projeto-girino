"""Teste de antecipacao: preco/aluguel/esforco FUTURO nao deveria prever concepcoes de hoje."""
import pandas as pd,numpy as np; from lib import *
d=pd.read_parquet(P/'painel_cidades.parquet'); o=[]
for v in('lp','la','esf','esf_aluguel'):
    z=d.dropna(subset=[v+'_l',v+'_f']); 
    for rot,x in(('so_passado',[v+'_l']),('so_futuro',[v+'_f']),('ambos',[v+'_l',v+'_f'])):
        r=twfe(z,'y',x,'mun','tt','e'); r['modelo']=v+'_'+rot; o.append(r)
o=pd.concat(o); o.to_csv(T/'antecipacao_cidades.csv',index=False); print(o[['modelo','var','coef','ep','p','n','grupos']].round(4).to_string(index=False))
