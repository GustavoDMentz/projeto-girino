# Relatório metodológico: identificação e limitações

## 1. Modelo principal
Passo 1, em cada mês *t*, sobre municípios *m*:

`y_mt = a_t + b_t · E_m + X_m'g_t + d_uf,t + e_mt`

Passo 2, sobre meses:

`média(b_{t+h1..t+h2}) − média(b_{t−12..t−1}) = θ_h · s_t + defasagens de s + variação anual prévia de b + tendência + mês + u_t`

`E_m`: % de domicílios financiados em 2000. `s_t`: surpresa do Copom. Como `b_t` é uma única série nacional, a dependência espacial entre municípios já entra na variância temporal, e o N efetivo não é inflado.

**Hipóteses para θ_h ser causal (diferencial):**
1. *Exogeneidade do choque*: `s_t` não prevê, por outra via, mudança em `b`. **Ameaça:** a surpresa pode revelar informação do BC sobre a economia.
2. *Exposição sem confundidor variável*: nada correlacionado a `E_m`, além de `X_m` e UF, reage ao choque. **Ameaça forte:** municípios financiados são mais industriais, formais e paulistas, e reagem a juros também pelo emprego. O modelo **não** separa canal habitacional de canal de emprego.
3. *Exposição relevante*: correlação parcial com a medida de 2010 é 0,71; com 2022, 0,46; com MCMV-FGTS, 0,38.
4. *Sem transbordamento* entre municípios. Provavelmente falso em regiões metropolitanas.

**O que o desenho não estima:** o efeito comum a todos os municípios (o "intercepto ausente"). Somar diferenciais não gera efeito nacional.

## 2. Poder
Efeito mínimo detectável (80%), por 1 DP e 1 p.p. de surpresa: 0,33% a 0,48%. Os coeficientes estimados (0,04% a 0,24%) ficam **abaixo** disso: o desenho não detectaria efeitos desse tamanho mesmo se existissem. Um cenário de 1 p.p. de surpresa está **fora do suporte**, pois a maior observada foi 0,5.

## 3. Demais modelos

| Modelo | Hipótese necessária | Por que não se sustenta |
|---|---|---|
| Preço/aluguel com EF de cidade e trimestre | Preço local não responde a demanda ou composição | Falha na antecipação; sem instrumento público defensável |
| Preço × % proprietários | Diferença entre cidades reflete diferença entre pessoas | Falácia ecológica; some com região × trimestre |
| MCMV com UF×ano | Tendências paralelas entre municípios com mais e menos unidades | Pré-tendência p = 0,04; alocação negociada; migração; heterogeneidade temporal do efeito (viés conhecido de EF duplos) |
| Descontinuidade em 50 mil | Salto na oferta de unidades | Sem primeiro estágio |
| Selic × TFT nacional | Séries sem tendência comum nem confundidores | Tendência estocástica; Durbin-Watson ≈ 0,5 |

## 4. Estratégias avaliadas e não estimadas
- **Cumming e Dettling:** inviável (ver revisão, seção 4).
- **VI de preço por elasticidade de oferta:** não há índice brasileiro público validado; criar um só para este fim seria indefensável.
- **Limites de renda do MCMV/FGTS:** testado depois com contratos públicos. A descontinuidade no nível é inválida (renda ajustada); a mudança dos limites no tempo é viável só com renda externa e grande escala. Ver `09_limites_de_renda.md`.

## 5. Medidas
- População municipal é estimativa. Erro no denominador contamina `y`; com denominador fixo em 2010 os resultados são parecidos.
- Data de concepção usa ponto médio de faixas até 2010. Só vê gestações que terminam em nascimento vivo: **não mede abortos nem perdas**.
- A janela 0–8 meses inclui ainda prematuros concebidos depois do choque.
- Escolaridade, raça e situação conjugal existem no microdado, mas não têm denominador anual municipal.
- FipeZap mede anúncios em cidades grandes; não representa o país.
- Bolsa Família/Auxílio Brasil e creches foram incluídos no adendo (`07_adendo_transferencias.md`).
- **Não controlados:** Auxílio Emergencial, contracepção, casamentos em nível municipal, desemprego municipal mensal.

- **Sub-registro:** o SINASC subestima a fecundidade em cerca de 14% em 2000 e 9% em 2010 frente à série do IBGE. Controles por UF atenuam, mas não eliminam, diferenças de cobertura dentro dos estados.

## 6. Inferência
- Aleatorização permuta os choques entre meses e supõe que sejam trocáveis no tempo. Choques agrupados (2008–09, 2011) enfraquecem essa hipótese.
- Erros HAC são menores que os de aleatorização em janelas longas, sinal de que subestimam a incerteza ali.
- Em capitais, 16 agrupamentos são poucos; p-valores são otimistas.
- Uso de 1.999 permutações: p mínimo de 0,0005.
