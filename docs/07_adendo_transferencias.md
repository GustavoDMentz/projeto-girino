# Adendo: Bolsa Família e creches

Regras fixadas antes de estimar em `plano_adendo_transferencias.md`. Tabelas: `mcmv_transferencias.csv`, `mcmv_transferencias_avancos.csv`, `exposicao_transferencias.csv`.

## Resposta
Os novos controles **não mudam nenhuma classificação**. (A revisão posterior rebaixou o MCMV para "insuficiente", por outro motivo.) Eles explicam cerca de um quinto da associação do MCMV Faixa 1 e quase nada do resultado de juros.

## 1. Validação das bases
- **Bolsa Família/Auxílio Brasil (MDS):** 13,9 milhões de famílias em mai/2014, 18,1 em mai/2022, 21,3 em mai/2023. Sem salto espúrio nas trocas de programa. Médias anuais usam fev, mai, ago e nov.
- **Creches (INEP):** 1,60 milhão de matrículas em 2007, 3,76 em 2019, 3,42 em 2021, 4,19 em 2024. O arquivo de 2025 (537 MB) não foi baixado: não é necessário com defasagem de um ano e painel até 2025.

## 2. Minha Casa Minha Vida
Efeito nos nascimentos, em %, por 1 unidade a cada 100 domicílios:

| Especificação | Faixa 1 entregue | p | FGTS contratado | p |
|---|---|---|---|---|
| Desde 2005, sem controles | +0,28 | 0,003 | 0,00 | 1,00 |
| Desde 2005, + Bolsa Família | +0,22 | 0,013 | −0,01 | 0,77 |
| Desde 2009, sem controles | +0,22 | 0,002 | −0,12 | 0,001 |
| Desde 2009, + Bolsa Família | +0,19 | 0,006 | −0,12 | 0,001 |
| Desde 2009, + creche | +0,21 | 0,004 | −0,12 | 0,001 |
| **Desde 2009, + ambos** | **+0,18** | **0,011** | **−0,12** | **0,001** |
| + ambos, não ponderado | +0,10 | 0,11 | −0,12 | <0,001 |
| + ambos, só efeito de ano | +0,01 | 0,88 | −0,01 | 0,70 |

**Faixa 1.** Falha na regra: avanços conjuntos ainda significativos (p = 0,046); vai a zero sem UF×ano. Sem ponderação, o resultado depende de um filtro que eu não havia declarado: +0,10% (p = 0,11) só com municípios de 2.500 mulheres ou mais; +0,14% (p = 0,009) com todos. **Classificação corrigida após revisão: insuficiente**, como o plano manda em caso de falha na pré-tendência.

**FGTS.** Com os controles, na amostra desde 2009, os avanços passam (p = 0,28) e o sinal é sempre negativo. As condições do adendo eram necessárias, não suficientes, e **não** promovo o resultado: ele é zero quando a amostra começa em 2005 e praticamente some só com efeito de ano, e a soma dos efeitos de 0 a 4 anos não é significativa (p = 0,18). A contratação também segue a demanda local. **Insuficiente: resultado sensível à especificação.**

## 3. Juros × exposição
Em %, por 1 DP de exposição e 1 p.p. de surpresa (p por aleatorização):

| Meses | Sem controles | + BF e creche pré-determinados | + BF e creche defasados (desde 2010) |
|---|---|---|---|
| 0–8 | −0,07 (0,56) | −0,08 (0,51) | −0,14 (0,33) |
| 9–12 | −0,04 (0,82) | −0,05 (0,76) | +0,01 (0,95) |
| 13–24 | −0,14 (0,28) | −0,16 (0,21) | −0,19 (0,28) |
| 25–36 | −0,21 (0,18) | −0,22 (0,13) | −0,13 (0,53) |
| 37–60 | −0,24 (0,12) | −0,21 (0,16) | −0,25 (0,21) |

- A exposição ao crédito quase não se correlaciona com o Bolsa Família (−0,09) nem com creche (0,00) depois dos controles originais. Por isso nada muda.
- Os resultados mais próximos do limiar são sem pandemia (p = 0,06 em 13–24 e 25–36 meses) e com swap (0,06). A regra usa a especificação principal.
- 3 de 102 testes têm p < 0,05, com ~5 esperados por acaso; menor q = 0,57.
- Sem São Paulo, 25–36 meses segue perto de zero (+0,01).

**H1 e H5: continuam insuficientes.**

## 4. O que não concluir
Os coeficientes do Bolsa Família (negativo) e de creche (positivo) **não são efeitos desses programas**. A cobertura acompanha pobreza e ciclo econômico, e matrículas dependem de nascimentos passados.

## 5. Limites que restam
Controles defasados ainda podem captar nascimentos anteriores. O Auxílio Emergencial de 2020–21 não entra. Contracepção, casamentos e desemprego municipal mensal seguem fora.
