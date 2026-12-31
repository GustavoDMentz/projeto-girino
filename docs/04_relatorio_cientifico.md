# Política monetária, acessibilidade habitacional e fecundidade no Brasil: relatório preliminar

31/12/2026. Tabelas em `results/tables`, figuras em `results/figures`. Plano congelado antes da estimação: `docs/plano_analise.md`.

## 1. Dados
74,6 milhões de nascimentos (SINASC, 2000–2025), 5.571 códigos municipais, população por idade simples, Censos, ESTBAN, Copom/Focus, FipeZap e MCMV. Contra o Registro Civil, o SINASC tem 0,7% a mais em 2025 e 7,9% a mais em 2003, o que é compatível com sub-registro cartorial no passado.

## 2. Fatos descritivos
![](../results/figures/01_series_nacionais.png)
- **Trajetória:** 2,06 (2000), 1,70 (2010), 1,79 (2015), 1,49 (2024), 1,54 (2025). O nascimento a mais em 2025 (+2,9%) aparece também no Registro Civil (+3,0%), **Correção após revisão:** cerca de metade desses bebês foi concebida até set/2024, depois de a Selic cair de 13,75% para 10,50%. O repique é **compatível** com uma história de juros, embora um único ano não a prove. A versão anterior deste texto dizia o contrário.
- **Nível em 2000:** o SINASC subestima. A série do IBGE (SIDRA 3727) dá 2,39 em 2000 e 1,87 em 2010, contra 2,06 e 1,70 aqui; em 2014 as fontes coincidem (1,74 e 1,76). A queda real desde 2000 é maior que a mostrada, e o mesmo vale para as coortes mais antigas.
- **Quebra:** o maior sup-F de tendência ocorre em 2014 (13,9). Usei só 26 observações e não calculei valor crítico próprio; é indicativo.
- **Ciclos** (`ciclos.csv`), TFT de 12 meses antes do início contra 24 meses após o fim:

| Ciclo | Selic | Variação da TFT |
|---|---|---|
| Corte 2009 | 13,75 → 8,75 | −1,6% |
| Alta 2010–11 | 8,80 → 12,50 | +1,3% |
| Corte 2011–12 | 12,50 → 7,33 | +1,4% |
| Alta 2013–15 | 7,36 → 13,78 | −1,6% (inclui Zika) |
| Corte 2016–20 | 14,15 → 2,04 | **−7,4%** (inclui pandemia) |
| Alta 2021–22 | 2,34 → 13,70 | −8,3% |

O maior corte de juros da série foi seguido de forte queda da fecundidade. Não há padrão visual consistente.

- **Capitais** (`capitais_tft.csv`), 2005 → 2025: Porto Alegre 1,54 → 1,36; Curitiba 1,54 → 1,32; Florianópolis 1,34 → 1,32; São Paulo 1,71 → 1,40; Rio 1,54 → 1,20; Brasília 1,85 → 1,49; Belo Horizonte 1,43 → 1,28.

![](../results/figures/02_fecundidade_idade.png)

## 3. Acessibilidade habitacional
Cenário: 65 m², 20% de entrada, 360 meses, SAC, 1,5 renda média do trabalho. Primeira prestação sobre renda:

| Capital | 2012T4 | 2019T4 | 2026T3 | Aluguel 2026T3 |
|---|---|---|---|---|
| Porto Alegre | 61% | 47% | 51% | 32% |
| Curitiba | 61% | 52% | 85% | 37% |
| Florianópolis | 67% | 58% | 85% | 40% |
| São Paulo | 96% | 73% | 95% | 53% |
| Rio de Janeiro | 153% | 81% | 97% | 55% |
| Brasília | 88% | 59% | 71% | 38% |
| Belo Horizonte | 82% | 74% | 81% | 39% |

Em todas, o imóvel padrão excede o limite usual de 30% da renda. O nível depende das premissas; a comparação no tempo é mais confiável. Para um imóvel de R$ 400 mil, passar de 9% para 11% ao ano eleva a primeira prestação de R$ 3.311 para R$ 3.799 (+15%).

## 4. Choque monetário × exposição (H1, H5)
Queda ou aumento de nascimentos, em %, por 1 DP de exposição (5,3 p.p. de domicílios financiados) e 1 p.p. de surpresa:

| Meses após o choque | Coef. | IC 95% | p (aleatorização) | p após BH |
|---|---|---|---|---|
| 0–8 (diagnóstico) | −0,07 | −0,29 a 0,16 | 0,56 | 0,71 |
| 9–12 | −0,04 | −0,37 a 0,29 | 0,82 | 0,82 |
| 13–24 | −0,14 | −0,40 a 0,11 | 0,28 | 0,46 |
| 25–36 | −0,21 | −0,52 a 0,10 | 0,18 | 0,45 |
| 37–60 | −0,24 | −0,55 a 0,06 | 0,12 | 0,45 |

![](../results/figures/06_resposta_principal.png)

**A favor de um efeito:** sinal negativo em 81% a 94% das 16 variações de robustez, conforme a janela; pré-tendência não significativa; o swap DI dá p = 0,04 em 13–24 meses.

- Com a exposição medida no Censo 2010, o efeito é maior e significativo: −0,56% em 13–24 meses (p = 0,017) e −0,64% em 37–60 (p = 0,038). Não uso porque essa medida é posterior a 9 dos 30 choques.
- Uma janela única de 9 a 60 meses, escolhida pelo revisor depois de ver os dados, dá −0,21% (p = 0,06).

**Contra:**
- Nenhum dos 152 testes sobrevive à correção para múltiplos testes. Há 7 com p < 0,05, e cerca de 7,6 seriam esperados por acaso.
- As variações usam os mesmos dados. Sinais iguais entre elas **não** são confirmações independentes.
- Com o swap, o efeito em **0–8 meses** (−0,09) é quase igual ao de 13–24 (−0,12). A maior parte desses bebês já estava concebida, o que sugere confundidor.
- Sem São Paulo, a janela 25–36 troca de sinal.
- Pela exposição do ESTBAN o efeito é nulo ou positivo. Essa medida, porém, quase não se correlaciona com a principal depois dos controles (0,06), por registrar a agência e não o mutuário.

**Com Bolsa Família e creches** o quadro não muda: −0,16% em 13–24 meses (p = 0,21). Ver `07_adendo_transferencias.md`.

**Classificação: evidência insuficiente.** A regra fixada antes exigia p < 0,10 para "sugestiva".

### Comparação com o Reino Unido
Reescalando para 100% de exposição e +1 p.p. **acumulado na Selic**, 13–24 meses: −0,34% (−0,98 a +0,29), contra −5% em Cumming e Dettling. Mas a conversão supõe que a surpresa causou todo o movimento posterior da Selic (7,8 p.p. por 1 p.p. de surpresa), o que é improvável. Por 1 p.p. de **surpresa**, o intervalo vai de −7,5% a +2,1% e **não exclui** o valor britânico. Não afirmo ausência de efeito.

## 5. Primeiro filho (H2)
Coeficientes entre −0,88% e +1,05%, com intervalos de ±1 a 1,6 ponto. No máximo 17 surpresas utilizáveis desde 2012. **Insuficiente.** O efeito por +1 p.p. nos juros imobiliários não é estimável com segurança: o primeiro estágio é fraco (3,3; EP 1,3; F ≈ 6).

## 6. Preços, aluguéis e esforço (H3, H4)
Painel de 50 cidades (30 com aluguel; 16 capitais com esforço), efeitos fixos de cidade e trimestre:

| +10% em... | Nascimentos | IC 95% | Com o valor futuro no modelo |
|---|---|---|---|
| Preço real | +1,1% | −0,4 a +2,6 | passado vira **negativo**; futuro, positivo (p < 0,001) |
| Aluguel real | +1,5% | +0,9 a +2,1 | passado some (p = 0,23); futuro significativo |
| Esforço (+10 p.p. da renda) | +1,3% | +0,7 a +1,9 | futuro pesa o dobro do passado |

O sinal é **contrário** a H3. O teste de antecipação falha nos três casos **neste modelo**, mas o resultado depende da especificação. Com tendência linear por cidade: aluguel passado +0,072 (p = 0,03) e futuro +0,039 (p = 0,20); venda, +0,046 (0,22) e +0,101 (0,06); esforço, nada significativo. Além disso, 25 das 50 cidades só entram em 2019. Não há como escolher entre os modelos com estes dados. Em diferenças anuais, preço e aluguel não têm efeito (p = 0,33 e 0,99). A interação preço × proprietários (H4) é positiva (p = 0,055) e desaparece com região × trimestre (p = 0,91).

**H3 e H4: insuficiente.** A associação positiva é real, mas não informa o efeito do custo de morar.

**Esforço ou Selic?** O esforço ajusta um pouco melhor que a Selic (R² intracidade 0,797 contra 0,783), mas com sinal contrário ao esperado e quase todo o ajuste vindo de tendência e sazonalidade. Não sustenta que o comprometimento da renda "explique melhor" a decisão de ter filhos.

## 7. Minha Casa Minha Vida (H6)
- **Faixa 1, unidades entregues:** +0,29% por unidade a cada 100 domicílios (EP 0,10; p = 0,004). Problemas: avanços conjuntamente significativos (p = 0,04); o sinal **inverte** sem os efeitos UF×ano; famílias podem ter se mudado para o município.
- **FGTS contratado:** nulo no total (p = 0,63) e negativo entre 15 e 24 anos.
- **Descontinuidade em 50 mil habitantes:** sem salto na oferta de unidades (t entre 0,1 e 1,7). **Inviável**; nada se conclui do efeito nulo sobre nascimentos.

**Insuficiente** (ver correção abaixo). A evidência causal favorável a H6 vem dos consórcios.

**Atualização após revisão:** o número junta programas distintos. No FAR urbano são +0,11% (p = 0,14), com soma dos efeitos de 0 a 4 anos igual a zero. Em Rural, Entidades e Oferta Pública, +0,68%, mas a pré-tendência falha fortemente (p < 0,0001). Com erro agrupado por UF, o total passa a p = 0,07. Além disso, 14% das unidades (30% na Rural) ficam fora por não terem data de término.

**Classificação corrigida: insuficiente.** O plano previa isso para falha de pré-tendência; "associação" estava acima da regra.

Com Bolsa Família e creches, na amostra desde 2009, a Faixa 1 cai de +0,22% para +0,18% (p = 0,011), some sem UF×ano e segue falhando na pré-tendência. Ver `07_adendo_transferencias.md`.

## 8. Heterogeneidade (H7) e adiamento (H8)
- **H7:** nenhuma diferença por idade, renda ou região sobrevive à correção. Escolaridade não foi testada em taxas, por falta de denominador municipal anual. **Insuficiente.**
- **H8, descritivo:** mulheres nascidas em 1986 tiveram 0,84 filho entre 15 e 24 anos; as de 2001, 0,64. Entre 30 e 39 anos houve alta de 0,47 (coorte 1971) para 0,55 (coorte 1986). Há adiamento com recuperação parcial.
- **H8, ligado a juros:** as janelas longas não mostram recuperação (−0,24% em 37–60 meses), mas são imprecisas. **Insuficiente.**

![](../results/figures/09_coortes.png)

## 9. Quadro final

| Hipótese | Veredito |
|---|---|
| H1 choque contracionista reduz fecundidade | Insuficiente; efeito nacional não identificável |
| H2 juros imobiliários e primeiro filho | Insuficiente |
| H3 pior acessibilidade reduz ou adia | Insuficiente; associação bruta tem sinal oposto |
| H4 proprietários × não proprietários | Insuficiente no Brasil; causal no exterior |
| H5 municípios mais expostos reagem mais | Insuficiente; sinal esperado, não significativo |
| H6 programas habitacionais | Insuficiente aqui; causal externa (consórcios) |
| H7 heterogeneidade | Insuficiente |
| H8 adiamento | Descritiva para a tendência; insuficiente para juros |
