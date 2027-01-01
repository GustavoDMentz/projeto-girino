#!/bin/bash
set -e
baixar(){ [ -s "$1" ] || { curl -fsSL --retry 5 --retry-all-errors -o "$1.part" "$2" && mv "$1.part" "$1"; }; }
cd "$(dirname "$0")/.."; mkdir -p data/raw/mcmv data/raw/pop; cd data/raw/mcmv
A=https://www.gov.br/cidades/pt-br/acesso-a-informacao/acoes-e-programas/habitacao/programa-minha-casa-minha-vida/arquivos
baixar ogu.zip $A/view_dados_abertos_ogu_20261127.zip
baixar fgts_sint.zip $A/view_dados_abertos_fgts_sintetico_20261130.zip
baixar fgts_analitico.zip https://www.cidades.gov.br/images/stories/ArquivosSNH/ArquivosZIP/view_dados_abertos_fgts_analitico_20261127.zip  # 430 MB
sha256sum -c ../../../manifest/mcmv_sha256.txt
baixar ../pop/POPTBR09.zip ftp://ftp.datasus.gov.br/dissemin/publicos/IBGE/POPTCU/POPTBR09.zip
