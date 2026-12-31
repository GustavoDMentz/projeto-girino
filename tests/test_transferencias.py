import pandas as pd,pytest; from pathlib import Path
P=Path(__file__).resolve().parents[1]/'data/processed'
pytestmark=pytest.mark.skipif(not (P/'creche.parquet').exists(),reason='bases nao processadas')
def test_totais_nacionais_bf():
    t=pd.read_parquet(P/'bolsa_familia.parquet').groupby('ano').fam.sum()/1e6
    assert 13.5<t[2014]<14.3 and 20.5<t[2023]<21.8 and (t.loc[2007:].pct_change().dropna().abs()<.35).all() and t.loc[2004:2007].is_monotonic_increasing  # 2004-06: implantacao do programa
def test_totais_nacionais_creche():
    t=pd.read_parquet(P/'creche.parquet').groupby('ano').creche.sum()/1e6; assert 3.7<t[2019]<3.8 and t[2021]<t[2020] and len(t)==18
def test_chaves_unicas():
    for a in('bolsa_familia','creche'): d=pd.read_parquet(P/f'{a}.parquet'); assert not d.duplicated(['mun','ano']).any() and d.mun.between(110000,539999).all()
