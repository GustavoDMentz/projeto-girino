import pyarrow.parquet as pq,pytest; from pathlib import Path
F=Path(__file__).resolve().parents[1]/'data/processed/fgts_contratos.parquet'
@pytest.mark.skipif(not F.exists(),reason='nao processado')
def test_sem_identificadores():
    c=[x.lower() for x in pq.read_schema(F).names]; assert not any(k in x for x in c for k in('nasc','hash','cpf','nis','nome','empreend','dia'))
