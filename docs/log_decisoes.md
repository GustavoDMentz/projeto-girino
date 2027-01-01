# Registro de decisões, erros corrigidos e obstáculos

| # | Tema | O que aconteceu | Decisão |
|---|---|---|---|
| 1 | Armazenamento | SSD com 24 GiB livres (meta: 30) | Projeto movido para o HD |
| 2 | Renda do IBGE | A série 5932 é **real** (preços do último trimestre) e eu a dividia por preços nominais. Isso fazia o esforço de compra de 2012 parecer metade do correto e **invertia** a tendência no Rio e em Porto Alegre | Reconversão para nominal pelo IPCA; indicador refeito |
| 3 | Literatura | Eu havia atribuído aos autores do estudo de consórcios o alerta de que o efeito seria adiamento. O texto diz o contrário | Corrigido após releitura do trecho |
| 4 | Artigo errado | Um PDF baixado como candidato (Low e Sánchez-Marcos, 2024) trata de oferta de trabalho, não de fecundidade | Descartado |
| 5 | Surpresas do Copom | 138 de 168 reuniões têm surpresa zero contra a mediana Focus | Inferência por aleatorização; cálculo de poder; swap DI como choque alternativo |
| 6 | Swap DI 360 | Série SGS 7806 termina em set/2019 e não aparece no catálogo atual | Usada só como robustez, até 2019 |
| 7 | Séries SGS sem rótulo confirmado | 10777, 28763, 24369 e 7806 não constam do catálogo CKAN | 10777 não é usada; 24369 bate com a PNADC; as demais não entram em modelos principais |
| 8 | Juros imobiliários | A série do BCB começa em mar/2011 | Nenhuma retropolação; indicador de acessibilidade começa depois disso |
| 9 | Paridade | Ausente em 9%–17% dos registros até 2007 | Primeiro filho só a partir de 2012 |
| 10 | Idade gestacional | Semanas exatas só desde 2011; antes, faixas | Ponto médio da faixa; principal usa data de **nascimento**, concepção é robustez |
| 11 | Acesso negado | NBER 33446 e van Wijk e Feijten bloqueiam leitura automática | Marcados como não lidos; bloqueio não foi contornado |
| 12 | Rede | Queda de DNS durante o download | Tamanho conferido arquivo a arquivo e novas tentativas |
| 13 | Preços e esforço | Coeficientes "significativos" falharam no teste de antecipação | Rebaixados a associação sem leitura causal |
| 14 | MCMV | Pré-tendência conjunta p = 0,04 | Não classificado como causal |
| 15 | Swap DI | Efeito em 0–8 meses semelhante ao de 13–24 | Não conta como corroboração |
| 16 | Bolsa Família | Entre nov/2021 e fev/2023 o dado está em `pab_qtd_fam_benef_i`; campo de nome parecido traz quase o dobro | Série emendada e conferida pelos totais nacionais |
| 17 | Mau controle | Nascimentos geram benefício e matrícula | Controles só defasados ou pré-determinados; denominador fixo em 2010 |
| 18 | FGTS negativo | Cumpre as condições mínimas do adendo, mas depende da amostra | Não promovido |
| 19 | Limite de renda | Contratos públicos mostram amontoado abaixo do corte | Desenho por descontinuidade retirado; correção no sumário |
| 20 | Privacidade | Bases públicas podem trazer campos sensíveis | Nenhum cruzamento entre bases individuais; só idade em anos no arquivo processado |
| 21 | Receita e BCB | Sem canal de pesquisa localizado; SINASC basta para nascimentos | Proposta redirecionada ao CIDACS |
| 22 | Escopo | O responsável decidiu usar somente dados públicos | Proposta de microdados arquivada |
| 23 | Revisão independente | Contas replicadas; 12 críticas, todas conferidas com código próprio (`src/15_conferencia_revisao.py`) e aceitas | Textos corrigidos; ver `08_revisao_independente.md` |
| 24 | MCMV | A regra do plano exige "insuficiente" quando a pré-tendência falha; eu havia posto "associação" | Rebaixado |
| 25 | Teste do zero (31/12/2026) | Clone limpo, dados baixados de novo. Parou no Censo Escolar (conexão cortada pelo INEP); corrigido e retomado até o fim, 13 testes passando. Tabelas iguais às publicadas (< 1e-9); hashes dos arquivos de BCB, IBGE, MDS, INEP e MCMV idênticos | Download do INEP retomável; falhas de download agora interrompem a execução |
