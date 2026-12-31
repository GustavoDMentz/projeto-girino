# Parecer independente: Projeto Girino

## Veredito
1. A conta está certa: refiz do zero a TFT, o resultado Copom × exposição, o MCMV e a antecipação de preços, e os números publicados se repetem.
2. "Evidência insuficiente" para juros resiste. Nenhum erro encontrado muda a classificação de uma hipótese.
3. Precisam de correção: a leitura do teste de antecipação, o argumento sobre 2025, o nível da TFT em 2000 e a descrição do MCMV Faixa 1.

## Meus números contra os publicados
| Item | Publicado | Meu |
|---|---|---|
| TFT 2000 / 2010 / 2024 / 2025 | 2,060 / 1,695 / 1,485 / 1,542 | 2,063 / 1,695 / 1,486 / 1,542 (população de meio de ano) |
| Nascimentos 2000–2025 | 74,6 mi | 74.645.840 |
| Coortes 1986 e 2001, 15–24 anos | 0,84 e 0,64 | 0,840 e 0,637 |
| Inclinações mensais b_t (312 meses) | – | diferença máxima 5e-7 |
| Copom 0–8 meses | −0,07 (p 0,56) | −0,066 (0,56) |
| 9–12 | −0,04 (0,82) | −0,040 (0,82) |
| 13–24 | −0,14 (0,28) | −0,141 (0,27) |
| 25–36 | −0,21 (0,18) | −0,210 (0,17) |
| 37–60 | −0,24 (0,12) | −0,243 (0,12) |
| Faixa 1 desde 2004 | +0,29 (0,004) | +0,287 (0,004) |
| Faixa 1 com BF e creche, 2009+ | +0,18 (0,011) | +0,176 (0,011) |
| Avanços conjuntos MCMV | p 0,04 / 0,046 | 0,040 / 0,046 |
| Venda: passado / futuro juntos | −0,128 / +0,275 | −0,128 / +0,275 |
| Aluguel: passado / futuro juntos | +0,044 / +0,144 | +0,044 / +0,144 |

MCMV em % por unidade a cada 100 domicílios. O passo de preços usa o painel de concepção já pronto (`painel_c`).

## Problemas confirmados com código

### Mudam uma afirmação do texto (não a classificação)
**1. "O teste de antecipação falha nos três casos" depende de não haver tendência por cidade.** `src/11_antecipacao.py:6`; relatório linha 85; sumário linha 16. Com tendência linear por cidade (r4 e r6):

| Medida | Passado | Futuro |
|---|---|---|
| Venda | +0,046 (p 0,22) | +0,101 (p 0,055) |
| Aluguel | **+0,072 (p 0,034)** | +0,039 (p 0,20) |
| Esforço | −0,036 (p 0,15) | +0,035 (p 0,53) |

No aluguel o padrão se inverte; no esforço some tudo. A frase "preços futuros preveem melhor" não vale para aluguéis nessa versão. O teste também omite o preço contemporâneo, e 25 das 50 cidades só entram em 2019T1. H3 segue insuficiente: o sinal continua contrário, o resultado muda com a especificação e não há variação exógena.

**2. O argumento sobre 2025 está errado.** Relatório linha 10: bebês de 2025 teriam sido concebidos "com a Selic já em alta". A meta caiu de 13,75% (jul/2023) a 10,50% (mai/2024) e só subiu em 18/set/2024. Cerca de metade das concepções (abr/2024–mar/2025) ocorreu no fundo do ciclo. O repique é compatível com a história simples de juros; não a contradiz, nem a prova.

**3. "Perde significância sem ponderação" (adendo, linha 26) vem de um filtro não declarado nos textos.** `src/13_reestimacao.py:32` e `src/08_modelos.py:110` retiram municípios com menos de 2.500 mulheres. Sem ponderar: +0,10% (p 0,11) com o filtro; **+0,14% (p 0,009)** com todos. A classificação não muda: os avanços ainda falham e o efeito ainda é zero só com efeito de ano.

### Mudam número ou interpretação
**4. A TFT de 2000 não corrige o sub-registro do SINASC.** O Censo do IBGE dá 2,38 (2000), 1,90 (2010) e 1,55 (2022); o projeto, 2,06, 1,70 e 1,57. A queda de 2000 a 2022 é de 24% aqui e de 35% no Censo. Parte da diferença pode ser de método. O sumário (linha 12) não avisa. O inventário só cita cobertura menor no N/NE.

**5. A associação da Faixa 1 vem sobretudo de fora do FAR.** Na especificação final: FAR urbano +0,11% (p 0,14); Rural, Entidades e Oferta Pública **+0,68%** (p < 0,001). O texto não separa. O coeficiente único mistura programas e tipos de município.

**6. 14% das unidades entregues (248 mil) são descartadas** por falta de data de término (`src/06_habitacao.py:33-35`); na modalidade Rural, 30%. O inventário diz "ausente em parte", sem a proporção. Não medi o viés.

**7. Erro-padrão do MCMV.** Agrupado por UF, o p de +0,18% passa de 0,011 para 0,068 (27 grupos).

### Apresentação
**8. A regra de "ausência de efeito" não define a escala** (`docs/plano_analise.md`). Para 100% de exposição e +1 p.p. de Selic acumulada, o IC (−0,98 a +0,29) exclui −2%; por 1 p.p. de surpresa (−7,5 a +2,1), não. A escolha conservadora é defensável, mas foi feita depois de ver os dados.

**9. "Quanto, no máximo?" (sumário, linha 22) não é um máximo.** É um diferencial entre municípios, na exposição média, em uma janela. Na janela 37–60 o limite inferior é −2.307, não −1.644.

**10. O relatório omite, na lista "a favor", a exposição do Censo 2010:** −0,56% (p 0,017) em 13–24 e −0,64% (p 0,038) em 37–60. A razão para descartá-la (medida após 9 choques) é boa, mas só está no parecer 06.

**11. Pré-tendência "não significativa" não é nula.** Entre −12 e −7 meses o coeficiente é +0,22% (p 0,11 a 0,13), do tamanho do efeito principal. Trocar a base para −24 a −13 meses não altera os resultados.

**12. A taxa de 15–19 anos (84 → 38) inclui mães de 10–14.** Sem elas: 80,6 → 36,8. Só a figura 2 avisa.

## Inferência e poder
- **Aleatorização adequada.** Permutar só entre meses com reunião, trocar sinais, deslocar a série ou permutar blocos de 12 meses dá p entre 0,08 e 0,86. Com os choques reais e um nulo AR(12), a rejeição a 5% fica entre 2,7% e 7%.
- **Poder correto.** Em 13–24 meses, 85% de poder para 0,36% (o MDE publicado) e 22% para o efeito estimado de 0,14%.
- **Ponto a relatar.** Uma janela única de 9 a 60 meses dá −0,21% (p 0,06). Escolhi essa janela depois de ver os dados: não promove H1, mas mostra que o resultado está perto do limiar e que "insuficiente" não é "nulo".
- **Concentração.** O número efetivo de municípios, pelos pesos, é 137. Dez municípios somam 21% da informação que identifica b_t; sem eles o sinal se mantém (−0,08 a −0,29%).
- **Janela 0–8.** Tratá-la como diagnóstico é correto.
- **Regras.** A classificação seguiu o plano. O plano foi salvo às 16:25, após a rodada parcial completa (16:22–16:24); isso está declarado.

## O que resistiu
- Surpresas do Copom: previsão sempre anterior à reunião; 168 reuniões, 30 não nulas, nenhuma sem Focus desde 2006. O swap usa o dia seguinte, o alinhamento certo.
- Denominadores, pesos, padronização por idade, defasagens e conversão de escala.
- Contagens de testes (7 de 152; 3 de 102) e sinais (81% a 94%).
- Correlações da exposição (0,71 e 0,46), tabela de esforço, ciclos, capitais e razões com o Registro Civil.
- MCMV como associação; H1, H2, H4, H5 e H7 como insuficientes.

## O que o parecer 06 deixou passar
Os itens 1 a 9 e 12. Ele já trazia o Censo 2010 (10) e a falta de poder.

## O que não verifiquei
- Conversão dos DBC originais e downloads: parti dos Parquet.
- Reestimação de H2, H7, da corrida esforço × Selic, da descontinuidade em 50 mil e do adendo de exposição: só conferi textos contra tabelas, e nem todos os números.
- Construção própria das bases de Bolsa Família e creche.
- Coeficientes da literatura citada.
- Se a tendência por cidade é a especificação certa: ela também pode absorver efeito verdadeiro.
- Suspeita, não medida: a mediana Focus pode conter previsões antigas, o que puxaria o efeito para zero.

## Reproduzir
Rodar `r1` antes dos demais, com o Python do projeto. r1 e r2 chegaram a 1,1 GB de RAM; o mais lento cronometrado (r2) levou 70 s. `notas_antes_do_06.md` é a lista feita antes de abrir o parecer 06.
Fonte do item 4: [Agência IBGE](https://agenciadenoticias.ibge.gov.br/en/agencia-news/2184-news-agency/news/43856-2022-census-shows-a-country-with-less-children-and-less-mothers) e [Agência Gov](https://agenciagov.ebc.com.br/noticias/202506/censo-2022-brasil-tem-o-menor-numero-de-filhos-por-muher-da-historia), vistas em resultado de busca.
