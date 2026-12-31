# Adendo ao plano: Bolsa Família e creches (congelado antes de estimar, 31/12/2026)

**Escopo:** só MCMV (H6) e robustez da exposição (H1/H5). As demais hipóteses não são refeitas. O resultado original já era conhecido; o adendo não é cego.

**Variáveis**, com denominador fixo (domicílios de 2010), porque população de 0 a 3 anos depende dos próprios nascimentos:
- `bf`: famílias beneficiárias por 100 domicílios, média anual. Bolsa Família até out/2021 e desde mar/2023; Auxílio Brasil entre eles.
- `bfv`: valor real mensal por domicílio. Secundária: em 2020–21 o Auxílio Emergencial substituiu parte do pagamento.
- `cr`: matrículas em creche por 100 domicílios (Censo Escolar, 2007–2024).

**Risco de mau controle:** nascimentos geram elegibilidade e matrículas. Por isso:
1. Só entram defasadas em 1 ano; versão com 2 anos como sensibilidade.
2. Na exposição, há também versão pré-determinada (BF 2004–05; creche 2007), preferida.
3. Não interpreto o coeficiente de `bf` ou `cr` como efeito.

**Regras:**
- Comparar com e sem controles **na mesma amostra**.
- O MCMV só sobe de classificação se: avanços conjuntos p > 0,10 **e** mesmo sinal ponderado/não ponderado **e** sinal que não inverte entre efeitos UF×ano e ano.
- H1/H5 segue a regra do plano original (p-RI < 0,10 sem correção, pré-tendência nula, choque alternativo concordante e sem efeito equivalente em 0–8 meses).
