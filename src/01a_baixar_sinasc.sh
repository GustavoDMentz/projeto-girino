#!/bin/bash
# Download paralelo e retomavel do SINASC (tamanho conferido contra a listagem FTP).
cd "$(dirname "$0")/.."; B=ftp://ftp.datasus.gov.br/dissemin/publicos/SINASC
mkdir -p data/raw/sinasc/manifesto
curl -sS --retry 4 $B/1996_/Dados/DNRES/ | awk -v b=$B/1996_/Dados/DNRES/ '{print b $NF, $3}' > data/raw/sinasc/manifesto/lista.txt
curl -sS --retry 4 $B/PRELIM/DNRES/ | awk -v b=$B/PRELIM/DNRES/ '{print b $NF, $3}' >> data/raw/sinasc/manifesto/lista.txt
um(){ n=$(basename $1); y=${n:4:4}; d=data/raw/sinasc/$y; mkdir -p $d
  [ -f $d/$n ] && [ $(stat -c%s $d/$n) = $2 ] && return
  for k in 1 2 3 4; do curl -sS -m 900 -o $d/$n.part $1 && [ $(stat -c%s $d/$n.part) = $2 ] && mv $d/$n.part $d/$n && return; sleep 2; done; echo "FALHA $1"; }
export -f um
# anos >=2000, sem BR/EX; intercalado por ano
grep -iE 'DN[A-Z]{2}20[0-9]{2}\.dbc' data/raw/sinasc/manifesto/lista.txt | grep -viE 'DN(BR|EX)' | sort -k2 -n | xargs -P 8 -L 1 bash -c 'um $0 $1'
echo FIM
