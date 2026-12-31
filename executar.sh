#!/bin/bash
# Reproduz tudo. Pico de RAM ~1,5 GB; ~5 GB em disco; o download do SINASC domina o tempo.
set -e; cd "$(dirname "$0")"; PY=.venv/bin/python
[ -x $PY ] || { uv venv --python 3.12 .venv; uv pip install --python $PY -r requirements.txt; }
mkdir -p results/{logs,tables,figures} data/{raw,processed}
$PY src/02_macro.py; $PY src/03_municipal.py; bash src/00_mcmv.sh; bash src/01c_supervisor.sh
$PY src/01b_processar_sinasc.py --manifesto
for t in pop estban censo pib; do $PY src/04_processar_municipal.py $t; done
$PY src/05_choques.py; $PY src/06_habitacao.py; $PY src/07_painel.py
for s in exposicao cidades mcmv nacional; do $PY src/08_modelos.py $s; done
$PY src/12_transferencias.py baixar; $PY src/12_transferencias.py processar
$PY src/13_reestimacao.py mcmv; $PY src/13_reestimacao.py exposicao
$PY src/14_viabilidade_rd.py converter; $PY src/14_viabilidade_rd.py testar
$PY src/10_extras.py; $PY src/11_antecipacao.py; $PY src/15_conferencia_revisao.py; $PY src/09_figuras.py; $PY src/16_publicar.py; $PY -m pytest -q tests
