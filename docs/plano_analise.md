# Plano de análise (congelado antes da estimação com a base completa)

Data: 31/12/2026, com o download do SINASC em cerca de 1/3. O código já tinha rodado sobre a base **parcial** só para depuração;
nenhum coeficiente dessas rodadas foi usado para escolher especificação. Não é um pré-registro público: é um registro local, com a limitação que isso traz.

## Especificação principal (H1 e H5)
1. Resultado: `y_mt` = nascimentos / nascimentos esperados pela taxa nacional por idade do mês (padronização indireta). Remove composição etária e **todo choque nacional comum**.
2. Exposição: % de domicílios "próprios ainda pagando" no Censo **2000**, padronizada (1 DP).
3. Passo 1: em cada mês, regressão transversal de `y_mt` na exposição, com UF, log população, urbanização, log renda e % aluguel (todos de 2000), pesos = mulheres 15–49 em 2010. Gera **uma** série `b_t`.
4. Passo 2: projeção local de `b_t` na surpresa do Copom (decisão − mediana Focus da véspera), 2006–2025, com 3 defasagens do choque, variação anual prévia de `b`, tendência e dummies de mês.
5. N efetivo = meses (e, na prática, reuniões com surpresa não nula), nunca municípios.
6. Inferência: aleatorização (1.999 permutações dos choques); HAC reportado como secundário. Benjamini–Hochberg nas 5 janelas e em todas as especificações.

Sinal previsto por H1/H5: **negativo** nas janelas ≥ 9 meses. A janela 0–8 meses é diagnóstico: a maior parte desses nascimentos foi concebida antes do choque.

## O que não é identificado por este desenho
O efeito **nacional** da Selic. O desenho só identifica o diferencial entre municípios mais e menos expostos.

## Regras de classificação (fixadas antes)
- **Causal robusta**: p-RI < 0,05 após BH na especificação principal; pré-tendência nula; mesmo sinal e magnitude parecida em ≥ 80% das variações; choque alternativo (swap) concordante.
- **Causal sugestiva**: p-RI < 0,10 sem correção, pré-tendência nula, choque alternativo com mesmo sinal.
- **Associação estatística**: relação condicional precisa, sem fonte defensável de variação exógena.
- **Descritiva**: fato medido sem inferência.
- **Insuficiente**: IC inclui zero **e** efeitos economicamente relevantes; ou falha de pré-tendência/placebo.
- *Nota posterior (revisão):* a regra abaixo não dizia em que escala medir o p.p. Foi aplicada a leitura mais exigente, por surpresa; a escolha veio depois dos dados.
- "Ausência de efeito" só é declarada se o IC excluir a magnitude internacional de referência (−2% a −3% nos nascimentos por +1 p.p.).

## Demais hipóteses
- H2: mesma especificação para primeiros nascimentos, a partir de 2012 (paridade ausente em 9%–17% antes).
- H3/H4: painel de cidades FipeZap, efeitos fixos de cidade e trimestre, preço real defasado; interação com % de proprietários em 2010; teste de antecipação com preço futuro.
- H6: painel município × ano com UF×ano, unidades MCMV por 100 domicílios, avanços e defasagens; descontinuidade em 50 mil habitantes só se houver primeiro estágio.
- H7: idade, tercil de renda, região. Escolaridade: só composição (não há denominador anual municipal por escolaridade).
- H8: sinal das janelas longas comparado às curtas e fecundidade acumulada por coorte.
