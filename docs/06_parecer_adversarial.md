# Parecer adversarial

**Aviso de independência:** este parecer foi escrito pelo mesmo agente que fez a análise. Contém uma reimplementação por outra rota numérica, mas **não é revisão independente**. Antes de publicar, um econometrista e um demógrafo externos deveriam repetir o exercício.

## A. Tentativas de derrubar o resultado principal

| Ataque | Resultado | Consequência |
|---|---|---|
| Erro de código | `b_t` refeito com statsmodels em 4 meses e projeção local refeita do zero: iguais até a 6ª casa. Testes sintéticos recuperam o efeito plantado na janela certa | Não derrubado |
| "O sinal é sempre negativo, logo há efeito" | As 16 variações compartilham dados e choques | **Argumento inválido**; retirado como evidência |
| Garimpo de p-valores | 7 de 152 com p < 0,05; ~7,6 esperados ao acaso; menor q = 0,59 | Compatível com ruído |
| Censo 2010 dá p = 0,017 | Exposição medida **depois** de 9 dos 30 choques (2006 a jul/2010): pode ser resultado, não causa | Não usar |
| Swap confirma o Focus | Efeito quase igual em 0–8 meses, quando a maioria das gestações já existia | **Corroboração enfraquecida** |
| Depende de um lugar | Sem SP, 25–36 meses passa de −0,21% para +0,04%, e 9–12 vai de −0,04% para −0,32% | Resultado frágil |
| Placebo geográfico | Embaralhar exposição dentro da UF: p entre 0,13 e 0,83 | Indistinguível de exposição aleatória |
| Exposição a aluguel (placebo) | p = 0,08 em 37–60 meses, sinal oposto | Mostra que p ≈ 0,1 surge sem mecanismo |

## B. Tentativas de derrubar o resultado "nulo"
- **Falta de poder.** Correto. O efeito mínimo detectável supera os coeficientes. "Não detectado" não é "não existe".
- **Exposição antiga e grosseira.** Correto. O Censo 2000 é anterior ao boom de crédito; erro de medida puxa o coeficiente para zero.
- **O efeito é nacional.** Correto, e invisível para este desenho.
- **Surpresas pequenas não movem famílias.** Plausível. O que importa pode ser o nível persistente de juros, que não tem variação exógena aqui.

## C. Alegações que este projeto **não** autoriza
1. "Juros altos reduzem nascimentos no Brasil."
2. "Juros não afetam nascimentos no Brasil."
3. "Imóvel caro aumenta a fecundidade."
4. "O MCMV aumentou a natalidade."
5. Qualquer total nacional de bebês "perdidos" por causa da Selic.

## D. Pontos fracos do processo
- O plano foi congelado localmente, depois de rodadas de depuração com base parcial. Não é pré-registro público.
- A revisão não foi exaustiva; vários coeficientes vieram de resumos.
- Bolsa Família e creches entraram depois, com o resultado original já conhecido. As regras foram fixadas antes, mas o adendo não é cego.
- Um erro grave de deflação foi pego no caminho (`log_decisoes.md`, item 2). Outros podem restar.

## E. Veredito
A classificação "insuficiente" para H1–H5 e H7 resiste. O MCMV foi depois rebaixado para "insuficiente" (ver `08_revisao_independente.md`). A conclusão mais segura é sobre **identificação**: dados públicos agregados não respondem à pergunta central; microdados ligados responderiam.
