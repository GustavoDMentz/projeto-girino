# Revisão independente e respostas

Feita em 31/12/2026 por outro agente de IA, sem acesso à conversa que gerou o trabalho. Refez as contas com código próprio. **Não substitui** parecer humano. Original: `results/revisao_independente/parecer.md`.

## Veredito
As contas se repetem e "evidência insuficiente" para juros resiste. Havia erros de **interpretação** no texto, já corrigidos.

## Críticas e respostas
Todas foram conferidas por mim em `src/15_conferencia_revisao.py`, com os mesmos números, salvo onde indicado.

| # | Crítica | Resposta |
|---|---|---|
| 1 | O teste de antecipação dos preços depende do modelo; com tendência por cidade, o do aluguel se inverte | Aceita. "Preços futuros preveem melhor" saiu do sumário |
| 2 | O repique de 2025 não contradiz a história de juros: metade das concepções veio após a queda da Selic | Aceita. Meu argumento estava errado |
| 3 | Filtro de 2.500 mulheres não declarado no MCMV sem ponderação | Aceita e declarada |
| 4 | Fecundidade de 2000 subestimada | Aceita; confirmada na série do IBGE (2,39 contra 2,06) |
| 5 | "Faixa 1" mistura programas | Aceita |
| 6 | 14% das unidades sem data são descartadas | Aceita; viés não medido |
| 7 | Com erro por UF, o p do MCMV vai de 0,011 a 0,068 | Aceita |
| 8 | Regra de "ausência de efeito" sem escala definida | Aceita; nota no plano |
| 9 | "Quanto, no máximo?" não era um máximo | Aceita; título trocado |
| 10 | Resultado favorável do Censo 2010 omitido no relatório | Aceita; incluído |
| 11 | Pré-tendência de juros é do tamanho do efeito (+0,22%; p = 0,11) | Aceita; não testei de novo a troca de base |
| 12 | Taxa de 15–19 incluía mães de 10–14 | Aceita: 80,6 → 36,8 |

## O que a conferência achou além do parecer
- **MCMV rebaixado para "insuficiente".** O plano manda isso quando a pré-tendência falha; a classificação "associação" descumpria a minha própria regra, e o revisor não notou.
- **O efeito fora do FAR (+0,68%) também não se sustenta:** pré-tendência com p < 0,0001. No FAR, a soma dos efeitos de 0 a 4 anos é −0,03% (EP 0,09).

## Não verificado por ninguém
Conversão dos arquivos originais do SINASC por segunda via; reestimação independente de H2 e H7; construção das bases de Bolsa Família e creche; possível atraso nas previsões do Focus, que puxaria o efeito para zero.
