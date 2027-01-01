# Projeto Girino

**Juro alto e moradia cara fazem os brasileiros ter menos filhos?**

Em 2025, a taxa de fecundidade do Brasil foi de **1,54 filho por mulher**, abaixo dos 2,1 que mantêm a população estável. Este projeto cruza **74,6 milhões de nascimentos** com juros, preços de imóveis, aluguéis e programas de habitação para descobrir se o custo do dinheiro e o custo de morar pesam nessa decisão.

**A resposta, com dados públicos: não dá para saber.** O sinal aparece na direção esperada, mas é pequeno demais para distinguir do acaso. Este repositório mostra como se chegou a isso e onde estão os limites.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="leiame/escuro/g1_mapa_fecundidade.png">
  <img src="leiame/g1_mapa_fecundidade.png" alt="Mapa do Brasil com filhos por mulher entre 2023 e 2025, em seis faixas. Em 303 cidades é até 1,2; em 364, passa de 2,1. Os valores mais altos se concentram no Norte e os mais baixos no Sudeste.">
</picture>

*Filhos por mulher em cada município, ajustado pela idade das mulheres. Em cidades pequenas, o número oscila por acaso.*

| Quero… | Vá para |
|:---|:---|
| Entender em 5 minutos | [As respostas curtas](#as-respostas-curtas), logo abaixo |
| Ver a minha cidade | [Painel interativo](painel/painel_girino.html): baixe o arquivo e abra no navegador. Funciona sem internet |
| Ler o resumo completo | [Sumário executivo](docs/00_sumario_executivo.md) |
| Conferir os métodos | [Relatório científico](docs/04_relatorio_cientifico.md) e [revisão independente](docs/08_revisao_independente.md) |
| Usar os dados ou o código | [Tabelas prontas](#tabelas-prontas) e [como reproduzir](#como-reproduzir) |

> **Antes de citar.** "Não detectado" não quer dizer "não existe". Este estudo **não** autoriza dizer que juros reduzem os nascimentos, nem que não reduzem.

**Nesta página:** [Respostas curtas](#as-respostas-curtas) · [O que aconteceu](#1-o-que-aconteceu-com-a-fecundidade) · [Por que não basta comparar](#2-por-que-não-basta-comparar-as-curvas) · [Juros](#3-o-teste-dos-juros) · [Moradia](#4-o-custo-de-morar) · [Minha Casa Minha Vida](#5-minha-casa-minha-vida) · [Sem resposta](#o-que-o-estudo-não-responde) · [Glossário](#glossário)

## As respostas curtas

| Pergunta | Resposta | Que tipo de resposta é |
|:---|:---|:---|
| A fecundidade caiu? | **Sim.** De cerca de 2,4 filhos por mulher em 2000 (IBGE) para 1,54 em 2025 | Fato contado nos dados |
| As mulheres estão adiando os filhos? | **Sim.** Caiu muito até os 29 anos e subiu depois dos 35 | Fato contado nos dados |
| Juro e fecundidade andam juntos? | **Só na aparência.** Ano contra ano, a relação some | Correlação enganosa |
| Uma alta de juros reduz os nascimentos? | **Não detectado.** O sinal é negativo, mas cabe no acaso | Insuficiente |
| O juro pesa mais no primeiro filho? | **Não dá para saber.** Os dados são imprecisos demais | Insuficiente |
| Imóvel e aluguel caros reduzem os nascimentos? | **Não dá para saber.** Cidades mais caras têm até mais nascimentos, mas o resultado muda com o modelo | Insuficiente |
| O Minha Casa Minha Vida aumentou os nascimentos? | **Não dá para saber.** As cidades beneficiadas já vinham em outro ritmo | Insuficiente |
| Ter acesso à casa própria aumenta os filhos? | **Sim**, segundo [outro estudo](https://conference.nber.org/conf_papers/f209752.pdf), com sorteios de consórcio no Brasil: +3,8% na chance de ter filho | Causa e efeito, **de outros autores** |

## 1. O que aconteceu com a fecundidade

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="leiame/escuro/g3_idades.png">
  <img src="leiame/g3_idades.png" alt="Nascimentos por mil mulheres em 2000 e 2025. De 15 a 19 anos, de 81 para 37. De 20 a 24, de 121 para 74. De 25 a 29, de 99 para 79. De 30 a 34, 65 nos dois anos. De 35 a 39, de 34 para 40. De 40 a 44, de 10 para 11.">
</picture>

- **A maior queda foi entre as jovens.** Dos 15 aos 19 anos, a taxa caiu mais da metade.
- **Ainda não se sabe se é só adiamento.** As gerações mais novas não chegaram à idade em que daria para conferir.

## 2. Por que não basta comparar as curvas

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="leiame/escuro/g2_fecundidade_e_selic.png">
  <img src="leiame/g2_fecundidade_e_selic.png" alt="Dois gráficos de 2000 a 2025. Os filhos por mulher caem de 2,39 em 2000 para 1,77 em 2013, ficam perto disso até 2018, com 1,76, e chegam a 1,54 em 2025. A Selic vai de 18% a 23% em 2003, cai a 8% em 2013, sobe a 14% em 2016, desce a 3% em 2020 e volta a 14% em 2025.">
</picture>

Mesmo assim, quem comparar os dois números mês a mês vai achar uma relação, e **ao contrário do esperado**: juro mais alto com *mais* filhos. É que os dois eram altos em 2000 e caíram desde então. Quando se compara a mudança de um ano para o outro, a relação some:

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="leiame/escuro/g7_relacao_some.png">
  <img src="leiame/g7_relacao_some.png" alt="Dois gráficos de pontos, um por mês. À esquerda, o nível da Selic e os filhos por mulher sobem juntos, com correlação de 0,50. À direita, as mudanças em 12 meses formam uma nuvem sem direção, com correlação de 0,03.">
</picture>

Isso ainda não prova que os juros não têm efeito: recessão, Zika e pandemia aconteceram no caminho e embaralham a conta. Por isso o estudo precisou de um teste melhor.

## 3. O teste dos juros

O Banco Central muda os juros por causa da economia, e a economia também afeta os nascimentos. Para separar as coisas, o estudo usou só as **surpresas**: decisões diferentes do que o mercado esperava na véspera.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="leiame/escuro/g4_surpresas.png">
  <img src="leiame/g4_surpresas.png" alt="Linha do tempo das reuniões do Copom de 2006 a 2026. Apenas 30 de 168 decisões diferiram da mediana do Focus, quase todas em 0,25 ponto; as três maiores, de 0,5 ponto, foram para baixo.">
</picture>

Depois comparou cidades onde mais gente pagava financiamento da casa com cidades onde quase ninguém pagava:

```mermaid
flowchart LR
    S["Surpresa<br/>nos juros"] --> A["Cidades com muito<br/>financiamento"]
    S --> B["Cidades com pouco<br/>financiamento"]
    A --> C{"Os nascimentos<br/>mudam mais<br/>nas primeiras?"}
    B --> C
    C --> R["Não detectado"]
```

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="leiame/escuro/g5_efeito.png">
  <img src="leiame/g5_efeito.png" alt="Efeito estimado por período após a surpresa. De 0 a 8 meses, menos 0,07%; de 9 a 12, menos 0,04%; de 13 a 24, menos 0,14%; de 25 a 36, menos 0,21%; de 37 a 60, menos 0,24%. Todos os intervalos incluem o zero.">
</picture>

- **Todas as barras cruzam o zero.** O efeito pode ser pequeno e negativo, nulo ou levemente positivo.
- **Faltou poder.** Com tão poucas surpresas, um efeito desse tamanho passaria despercebido.
- **O teste mede a diferença entre cidades,** não o efeito dos juros no país inteiro.

<details>
<summary><b>O que pesa a favor e contra um efeito</b></summary>

**A favor:** o sinal é negativo na grande maioria das 16 variações testadas, e uma delas, com a exposição medida em 2010, dá resultado significativo.

**Contra:** as variações usam os mesmos dados, então não são confirmações independentes. De 152 testes, 7 deram "significativo", e o acaso sozinho daria uns 8. A medida de 2010 é posterior a 9 das 30 surpresas. Tudo está no [relatório científico](docs/04_relatorio_cientifico.md).

</details>

## 4. O custo de morar

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="leiame/escuro/g6_esforco.png">
  <img src="leiame/g6_esforco.png" alt="Primeira prestação como parte da renda, no fim de 2019 e em meados de 2026. Rio de Janeiro, 81% e 97%. São Paulo, 73% e 95%. Curitiba, 52% e 85%. Florianópolis, 58% e 85%. Belo Horizonte, 74% e 81%. Brasília, 59% e 71%. Porto Alegre, 47% e 51%.">
</picture>

É um cenário padrão, não o gasto real das famílias. Serve para comparar cidades e épocas; o nível depende das [premissas](docs/03_dicionario.md).

**Morar ficou mais pesado, mas isso não mostra o efeito sobre os filhos.** Cidades onde imóveis e aluguéis subiram tiveram *mais* nascimentos do que as outras, provavelmente porque emprego e gente nova puxam as duas coisas. O resultado muda conforme o modelo.

## 5. Minha Casa Minha Vida

Para cada casa subsidiada entregue por 100 domicílios, os nascimentos foram 0,18% maiores, já descontados Bolsa Família e creches. **Não é efeito do programa:** essas cidades já seguiam outro ritmo antes das entregas. Só nas casas urbanas da Faixa 1 (FAR), a soma dos efeitos é zero.

## O que o estudo não responde

- **O efeito dos juros no Brasil como um todo.** A comparação entre cidades não enxerga o que atinge todas ao mesmo tempo.
- **Se proprietários e inquilinos reagem de forma diferente.** O registro de nascimento não diz quem é dono da casa.
- **Se a queda entre as jovens será compensada mais tarde.**
- **Quantos filhos as pessoas gostariam de ter.** Nada aqui mede desejo nem diz qual número é o ideal.

Mais em [limitações e métodos](docs/05_limitacoes_metodologicas.md).

## Como o estudo foi feito

```mermaid
flowchart LR
    D["Dados públicos<br/>SINASC, IBGE, Banco Central,<br/>FipeZap, MDS, Inep"] --> P["Regras escritas<br/>antes dos testes"]
    P --> A["Análise"]
    A --> U["Revisão<br/>independente"]
    U --> K["12 críticas,<br/>todas respondidas"]
    K --> R["Relatórios,<br/>painel e tabelas"]
```

O estudo não partiu da ideia de que juro alto reduz nascimentos. As regras para chamar algo de "causa" foram [escritas antes](docs/plano_analise.md) da análise completa, e nenhum resultado próprio as cumpriu.

| Documento | Conteúdo |
|:---|:---|
| [Sumário executivo](docs/00_sumario_executivo.md) | Os resultados em uma página |
| [Revisão da literatura](docs/01_revisao_literatura.md) | O que já se sabia no Brasil e no exterior |
| [Inventário das bases](docs/02_inventario_bases.md) | Fontes, cobertura e falhas de cada uma |
| [Relatório científico](docs/04_relatorio_cientifico.md) | Todos os resultados |
| [Limitações e métodos](docs/05_limitacoes_metodologicas.md) | Modelos e hipóteses |
| [Autocrítica](docs/06_parecer_adversarial.md) | Tentativas de derrubar os próprios achados |
| [Bolsa Família e creches](docs/07_adendo_transferencias.md) | O que muda com esses controles |
| [Revisão independente](docs/08_revisao_independente.md) | As 12 críticas e as respostas |
| [Limites de renda do FGTS](docs/09_limites_de_renda.md) | Um caminho testado e descartado |
| [Registro de decisões](docs/log_decisoes.md) | Erros encontrados e o que foi feito |

As perguntas e as decisões de escopo são de quem mantém o projeto. A coleta, o código, as análises e os textos foram feitos com o apoio do Claude, IA da Anthropic, em dezembro de 2026. A revisão independente também foi feita por uma IA, sem acesso à conversa original. **O trabalho não passou por revisão de pares.**

Parte dos artigos citados foi lida só em resumo; a [revisão da literatura](docs/01_revisao_literatura.md) diz quais.

## Glossário

| Palavra | O que quer dizer |
|:---|:---|
| **Fecundidade** | Quantos filhos, em média, uma mulher teria se vivesse toda a vida reprodutiva com as taxas daquele ano |
| **Selic** | A taxa básica de juros, decidida pelo Copom, do Banco Central |
| **Focus** | Pesquisa do Banco Central com as previsões do mercado |
| **SINASC** | Registro nacional de nascidos vivos, do Ministério da Saúde |
| **Exposição ao crédito** | Parte das casas da cidade que ainda estavam sendo pagas em 2000 |
| **Não detectado** | O teste não achou efeito. Isso não prova que ele seja zero |
| **Insuficiente** | Os dados não permitem concluir para nenhum lado |
| **Intervalo de 95%** | Faixa de valores compatível com os dados. Quanto mais larga, menor a certeza |

## O que há em cada pasta

| Pasta | Conteúdo |
|:---|:---|
| `dados/` | Tabelas prontas para usar |
| `painel/` | Painel por cidade, em um arquivo só |
| `docs/` | Relatórios, métodos, decisões e revisão |
| `results/` | Tabelas e figuras de cada teste, e os arquivos do revisor |
| `src/` e `tests/` | Código em Python e testes |
| `manifest/` | Endereço e hash SHA-256 dos arquivos baixados |

### Tabelas prontas

| Arquivo | Uma linha por | Colunas principais |
|:---|:---|:---|
| [`fecundidade_municipal`](dados/) (.parquet e .csv.gz) | município e ano, 2000 a 2025 | nascimentos, esperados pela média nacional, razão e `tft_padronizada` (filhos por mulher) |
| [`fecundidade_brasil.csv`](dados/fecundidade_brasil.csv) | ano | filhos por mulher, pelo SINASC |
| [`surpresas_copom.csv`](dados/surpresas_copom.csv) | reunião do Copom | Selic decidida, esperada e diferença |

```python
import pandas as pd
d = pd.read_parquet("https://github.com/GustavoDMentz/projeto-girino/raw/main/dados/fecundidade_municipal.parquet")
d[d.nome == "Porto Alegre"].plot(x="ano", y="tft_padronizada")
```

Em cidades pequenas, junte vários anos. Antes de 2013 o registro era incompleto, e os valores ficam abaixo dos reais.

## Como reproduzir

<details>
<summary><b>Instalar, testar e refazer tudo</b></summary>

Precisa de Linux, Python 3.12, [uv](https://docs.astral.sh/uv/) e `curl`. Usa cerca de 1,5 GB de memória e 6 GB de disco.

```bash
git clone https://github.com/GustavoDMentz/projeto-girino.git
cd projeto-girino
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r requirements.txt
.venv/bin/python -m pytest -q tests     # os que dependem dos dados são pulados
./executar.sh                           # baixa os dados e refaz tudo
```

Reserve de duas a três horas, quase tudo download; os cálculos levam poucos minutos. Se a rede cair, rode de novo: o que já baixou é reaproveitado. Se o disco do sistema for pequeno, defina `GIRINO_TMP` com uma pasta temporária em outro disco.

**Testado do zero em 31/12/2026**, a partir de uma cópia limpa deste repositório e com todos os dados baixados de novo. Na primeira tentativa, o teste parou quando o servidor do INEP cortou a conexão; o download foi corrigido e a execução, retomada até o fim. Todas as tabelas saíram iguais às publicadas (diferença menor que 0,000000001). O teste foi na mesma máquina do projeto, ainda não em outra. As fontes podem corrigir dados ou mudar endereços: se um número não bater, compare o hash com o de `manifest/`.

</details>

## Fontes e condições de uso dos dados

| Fonte | O que foi usado | Condição de uso |
|:---|:---|:---|
| Ministério da Saúde | SINASC e população por idade | Dados do governo federal, de uso livre com a fonte citada (Decreto 8.777/2016) |
| IBGE | Censos, PNAD Contínua, Registro Civil, PIB municipal e malha | Idem |
| Banco Central | Copom, Focus, taxas, crédito e ESTBAN | Idem |
| Ministério das Cidades | Minha Casa Minha Vida | Idem |
| Desenvolvimento Social e Inep | Bolsa Família e creches | Idem |
| FIPE | Índice FipeZap | Direitos da FIPE. Aqui só aparecem resultados derivados, não a série |

Os dados brutos não estão no repositório: o código os baixa da origem. Nenhum registro individual é publicado.

## Como citar

Se usar algo daqui, cite o **Projeto Girino** e a fonte original dos dados. O GitHub também gera a citação pelo botão *Cite this repository*, a partir de [`CITATION.cff`](CITATION.cff). Ao citar um efeito, inclua sempre o intervalo.

## Licença

| O que | Licença | O que pede |
|:---|:---|:---|
| Código (`src/`, `tests/`) | [MIT](LICENSE) | Manter o aviso de autoria |
| Textos, gráficos, painel e tabelas | [CC BY 4.0](LICENSE-TEXTOS.txt) | Citar o projeto |
