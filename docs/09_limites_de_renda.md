# Limites de renda do FGTS: dá para usá-los?

Pergunta: comparar famílias logo abaixo e logo acima do limite de renda do Minha Casa Minha Vida revelaria o efeito dos juros? **Não com dados públicos.**

Fonte: contratos do MCMV-FGTS (Ministério das Cidades, posição de 19/11/2026), 8.120.081 registros. Código: `src/14_viabilidade_rd.py`. Tabelas: `viabilidade_rd_renda.csv`, `viabilidade_mudanca_limites.csv`, `poder_estudos.csv`.

## 1. Comparar logo abaixo e acima do limite: não funciona

| Limite | Período | Salto na taxa (p.p.) | Contratos logo acima / logo abaixo* | Salto na idade (anos) |
|---|---|---|---|---|
| R$ 2.640 | jul/2023–mar/2025 | +0,45 | 0,33 | +0,3 |
| R$ 4.000 | jan/2018–ago/2020 | +1,13 | 0,45 | +3,6 |
| R$ 4.000 | out/2020–jun/2022 | +0,90 | 0,45 | +0,2 (n.s.) |
| R$ 4.400 | jan/2023–mar/2025 | +1,02 | 0,57 | +1,5 |
| R$ 8.000 | jan/2023–mar/2025 | +0,51 | 0,03 | +1,8 |
| R$ 2.850 | mai/2025–mar/2026 | +0,44 | 0,25 | +0,3 |
| R$ 4.700 | mai/2025–mar/2026 | +1,00 | 0,42 | −0,4 (n.s.) |
| R$ 3.200 | mai–nov/2026 | +0,18 | 1,09 | +1,7 |
| R$ 5.000 | mai–nov/2026 | +0,83 | 0,85 | −0,5 (n.s.) |

*Faixas de R$ 50, sem rendas múltiplas de R$ 100. Sem ajuste de renda, a razão ficaria perto de 1. n.s. = não significativo a 5%.

A taxa salta, mas a renda se amontoa abaixo do corte. Pode ser renda ajustada, famílias que desistem ou ambos; nos dois casos, os lados deixam de ser comparáveis. Nos limites de 2026 o amontoado ainda não aparece com clareza (só 7 meses), e o padrão anterior sugere que surgirá.

## 2. Mudança dos limites: primeiro estágio forte

| Mudança | Faixa de renda | Taxa antes → depois | Contratos por mês |
|---|---|---|---|
| Abr/2025, Faixa 2 | **4.400–4.700** | **7,78 → 6,79** | **+143%** |
| | vizinhas | 6,64 → 6,69; 7,78 → 7,82 | +16%; +12% |
| Abr/2025, Faixa 1 | **2.640–2.850** | **5,08 → 4,63** | **+117%** |
| | vizinhas | 4,63 → 4,63; 5,11 → 5,13 | +7%; +23% |
| Abr/2026, Faixa 2 | **4.700–5.000** | **7,81 → 6,88** | **+56%** |
| | vizinhas | 6,76 → 6,75; 7,81 → 7,79 | −26%; +2% |
| Abr/2026, Faixa 1 | **2.850–3.200** | **5,11 → 4,89** | **−1%** |
| | vizinhas | 4,63 → 4,62; 5,19 → 5,20 | −32%; −11% |

**Cuidado:** aqui a renda é a declarada no contrato. Parte do aumento pode ser gente de outras faixas ajustando a renda. Só uma renda medida antes, por outra fonte, resolveria, e ela não é pública.

Os meses "antes" e "depois" não são os mesmos meses do ano; as faixas vizinhas controlam a sazonalidade só em parte.

## 3. O que esta checagem não prova
Nada sobre nascimentos. Ela mostra apenas que o crédito muda e para quem.
