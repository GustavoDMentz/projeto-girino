# Dicionário de dados (`data/processed`)

| Arquivo | Chave | Variáveis |
|---|---|---|
| `sinasc_micro/ano=/UF.parquet` | nascimento | `mun` (6 díg.), `ano_nasc`, `mes_nasc`, `dia`, `idade`, `esc` (1–5), `gest` (faixa), `sem` (semanas), `fvivo` (filhos vivos anteriores), `estciv`, `raca`; −1 = ausente |
| `nasc_mun_mes.parquet` | `base`,`mun`,`mes`,`fx` | `base` n = mês do nascimento, c = mês provável da concepção; `n`; `n1` = primeiro filho; `npar` = paridade informada; `nsup`, `nbaixa`, `nesc` |
| `painel_n/c.parquet` | `mun`,`mes` | `n` nascimentos; `e` esperados pela taxa nacional por idade; sufixos `1` (1º filho), `_j` 15–24, `_m` 25–34, `_v` 35–49; `w` mulheres 15–49 |
| `tx_nac_n/c.parquet` | `mes`,`fx` | `t` taxa mensal por mulher; TFT anualizada = soma × 60 |
| `mulheres_mes.parquet` | `mun`,`mes`,`fx` | `w` mulheres, interpolação linear entre meados de ano |
| `censo_mun.parquet` | `mun` | `pagandoAAAA`, `propAAAA`, `aluguelAAAA` (frações), `urb2000`, `renda2000`, `rendapc2010` |
| `estban.parquet` | `mun`,`ano` | `imob` = verbete 169; `cred` = 160 (R$) |
| `copom_choques.csv` | reunião | `s_focus`, `s_focus_media`, `s_swap` (p.p.) |
| `macro_mensal.parquet` | `mes` | `selic`, `real_ante`, `real_post`, `tx_imob`, `ivgr_real`, `endiv`, ... |
| `acessibilidade.parquet` | `mun`,`tri` | `esf` 1ª prestação SAC/renda; `esf_price`; `esf_aluguel`; `preco_renda` (anos); `anos_entrada`; sufixos `_merc`, `_reg` |
| `mcmv.parquet` | `mun`,`ano` | `uh_fgts`, `uh_far`, `uh_ogu` contratadas; `uh_ogu_entregue` |
| `bolsa_familia.parquet` | `mun`,`ano` | `fam` famílias beneficiárias; `val` valor mensal real (R$ de nov/2026) |
| `creche.parquet` | `mun`,`ano` | `creche` matrículas; `creche_pub` rede pública |

Premissas de `esf`: 65 m², 20% de entrada, 360 meses, SAC, MIP de 0,02% a.m. sobre o saldo, DFI de 0,0066% a.m. sobre o valor, tarifa de R$ 25, renda familiar = 1,5 rendimento médio do trabalho na capital. Seguros e tarifa são **valores de cenário**, não médias observadas.
