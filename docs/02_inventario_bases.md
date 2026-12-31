# Inventário e auditoria das bases

Coleta em 31/12/2026. Hashes SHA-256 em `data/raw/**/manifesto*.json` e `data/raw/mcmv/sha256.txt`.

## Usadas

| Base | Fonte | Cobertura | Granularidade | Limitações e quebras |
|---|---|---|---|---|
| SINASC | FTP DATASUS `SINASC/1996_/Dados/DNRES` | 2000–2025 finais; 2026 preliminar (baixado, **não usado** nos modelos) | Nascimento; município de residência | Cobertura menor no N/NE no início; escolaridade e formulário mudaram em 2010–11; paridade ausente em até 17%; semanas exatas só desde 2011 |
| População por idade e sexo | DATASUS `IBGE/POPSVS` | 2000–2026 | Município, idade simples | **Estimativa**, não contagem; 2026 e anos intercensitários dependem de projeção; migração municipal mal captada |
| População TCU 2009 | DATASUS `IBGE/POPTCU` | 2009 | Município | Usada só como variável de corte dos 50 mil habitantes |
| Censos 2000, 2010, 2022 | SIDRA 1435, 3216, 9930, 2415, 3563 | 3 pontos | Município | Condição de ocupação e renda; 62 municípios criados após 2000 ficam fora |
| ESTBAN | BCB | Dez. de 2000 a 2025 | Município **da agência** | Não é o município do mutuário; Caixa concentra o saldo; quebra em 2001 (reestruturação da carteira imobiliária da Caixa) |
| Copom e Focus | BCB (site e Olinda) | Focus por reunião utilizável desde jan/2006 | Reunião | Mediana arredonda para múltiplos de 0,25; atualização não é diária para todos |
| Swap DI 360 | SGS 7806 | 1999–set/2019 | Diária | Descontinuada; inclui prêmio de risco |
| Juros e concessões imobiliárias | SGS 20772–20774, 20702–20704, 20610–20612 | Taxas e concessões desde mar/2011; saldo desde mar/2007 | Brasil | Taxa média das novas concessões; muda com a composição FGTS/SBPE |
| Endividamento e comprometimento | SGS 29034–29038 | Desde 2005 | Brasil | Média nacional |
| IVG-R | SGS 21340 | Desde mar/2001 | 11 regiões metropolitanas | Valor de garantia, suavizado; não é preço de transação |
| FipeZap | FIPE | Venda: 2 cidades em 2008, 7 em 2010, 56 hoje; aluguel: menos cidades | Cidade | **Anúncios**, não transações; mercado formal; entrada de cidades não aleatória |
| MCMV-FGTS e OGU | Ministério das Cidades | 2009–2026 | Município × ano / empreendimento | Contratação ≠ ocupação; data de término ausente em parte |
| PNADC | SIDRA 5436, 4099, 4093, 4708 | Desde 2012 | UF e capitais | Renda publicada em termos **reais** |
| PIB municipal | SIDRA 5938 | 2002–2023 | Município | Defasagem |
| Registro Civil | SIDRA 2612, 4412 | 2003–2025; 2013–2025 | Brasil/UF | Usado para validar o SINASC |
| Bolsa Família/Auxílio Brasil | MDS/SAGI, API `misocial` | 2004–2025 (fev, mai, ago, nov) | Município | Campo muda entre nov/2021 e fev/2023; `pbf_qtd_familias_benef_i` tem quase o dobro das famílias e **não** deve ser usado; valores de 2020–21 distorcidos pelo Auxílio Emergencial |
| Matrículas em creche | INEP, Censo Escolar | 2007–2024 | Escola → município | Antes de 2007 sem série comparável; queda em 2021 pela pandemia |

## Buscadas e não obtidas ou não usadas

| Variável do pedido | Situação |
|---|---|
| Nascimentos ligados a hipoteca | Não há base pública; só registros restritos (BCB/Receita) |
| Posse do imóvel **por mãe** | O SINASC não informa; H4 só pode ser testada de forma ecológica |
| Preços de imóveis fora de ~56 cidades | Não existe índice público comparável |
| Taxa imobiliária antes de 2011 em série comparável | Não localizada; não foi estimada |
| Déficit habitacional municipal | Fundação João Pinheiro publica por UF/RM, com quebras metodológicas; não integrado |
| Migração anual municipal | Não existe; testada só por denominador fixo |
| SCR municipal | Dados públicos agregados por UF; sem detalhe municipal |
