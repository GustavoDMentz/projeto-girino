#!/bin/bash
# Repete download+conversao ate completar todos os arquivos listados (max 12 voltas).
cd "$(dirname "$0")/.."
while pgrep -f '01a_baixar_sinasc.sh' >/dev/null; do sleep 15; done
for v in $(seq 12); do
  bash src/01a_baixar_sinasc.sh > results/logs/download_v$v.log 2>&1
  .venv/bin/python src/01b_processar_sinasc.py >> results/logs/processar.log
  n=$(find data/processed/sinasc_micro -name '*.parquet' | wc -l); echo "volta $v: $n"; [ $n -ge 729 ] && break; sleep 20
done
[ "$n" -ge 729 ] || { echo "INCOMPLETO: $n de 729 arquivos. Rode de novo; o que ja baixou e reaproveitado."; exit 1; }
echo COMPLETO $n
