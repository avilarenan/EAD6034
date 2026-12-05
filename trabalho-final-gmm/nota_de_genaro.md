# De Genaro e Astorino (2022): reprodução, auditoria e aplicação ao Brasil

A sugestão do professor Rafael Palazzi entra como **reprodução complementar**. Mantemos Hansen e Singleton (1982/1984) como alvo histórico. O [tutorial de Alan de Genaro e Paula Astorino](https://doi.org/10.1590/1982-7849rac2022210287.por) fornece, pelo [Harvard Dataverse](https://doi.org/10.7910/DVN/ZQRNZA), os dados de Verbeek (2004) e o script em R. São 418 meses de fevereiro de 1959 a novembro de 1993, com 10 carteiras ordenadas por tamanho na NYSE, Treasury bill de três meses (retorno mensal na base) e crescimento do consumo de não duráveis e serviços dos EUA.

## O que muda em relação à nossa primeira reprodução

Na Tabela I de Hansen–Singleton, estimamos uma equação de Euler para uma carteira e construímos vários momentos com defasagens de consumo e retorno. No tutorial, **os mesmos β e γ** têm que satisfazer a Euler do T-bill e dez Eulers de excesso de retorno ao mesmo tempo. O erro da primeira equação é `m*R_f - 1`; nas demais é `m*(R_i - R_f)`. O fator de desconto estocástico é `m = β*g_c^(-γ)` (`γ = -α` no nosso código histórico). Com constante, são 11 momentos para dois parâmetros; com constante e consumo defasado, 22 momentos para dois parâmetros. A extensão conjunta do tutorial não preenche a Tabela III de Hansen–Singleton, que tem outra amostra, ativos e instrumentos.

## Rodada literal, rodada corrigida e amostra comum

A [conferência com as tabelas publicadas](resultados/de_genaro_publicado.csv) reproduz de perto os principais valores de γ e J nas seis colunas com o código depositado. A Tabela 2 imprime β = 0,98 para iterado e CUE; ambos dão aproximadamente **0,998** no código. O depósito usa `vcov="iid"`, embora a legenda diga HAC. Por isso preservamos as duas escolhas em rodadas distintas, sem relabelar i.i.d. como HAC.

| Variante | N | Momentos | γ | J (g.l.) | p-valor |
| --- | ---: | ---: | ---: | ---: | ---: |
| Tabela 1, duas etapas literal | 418 | 11 | 62,08 | 4,55 (9) | 0,872 |
| Tabela 2, duas etapas literal | 418 | 20 | 33,90 | 133,38 (18) | <0,001 |
| Tabela 2, duas etapas com consumo defasado | 417 | 22 | 45,43 | 16,81 (20) | 0,665 |
| Tabela 2, iterado com consumo defasado | 417 | 22 | −1,25 | 30,21 (20) | 0,0666 |
| Tabela 2, CUE com consumo defasado | 417 | 22 | −1,24 | 30,21 (20) | 0,0666 |

Na chamada `euler2J.gmm.fit2S`, o [arquivo original](dados/de_genaro/original_GMM_CCAPM.R) passa `eulerDataJ.mat` onde as outras chamadas passam `eulerData2J.mat`. A função toma a última coluna como instrumento: no primeiro caso, é o **excesso de retorno contemporâneo da carteira 10**, que também sai do conjunto de ativos testados. No segundo, é o consumo defasado e as dez carteiras ficam. A correção ainda elimina o primeiro mês para formar a defasagem. O p da rodada literal reproduz o número impresso, mas não é um teste válido das restrições declaradas no artigo. A correção não implica que o modelo funcione: γ continua muito alto em duas etapas e muda de sinal entre os estimadores i.i.d. A 5%, o iterado e o CUE i.i.d. não rejeitam, apesar de γ negativo; a 10%, rejeitam.

Em [amostra comum](resultados/de_genaro_estimas.csv) (417 meses, 10 carteiras e um T-bill), o GMM duas etapas com i.i.d. passa de p = 0,880 (constante) para 0,665 (constante + consumo defasado); com HAC do pacote R, de 0,807 para 0,280. O iterado com consumo defasado muda de γ = −1,25 no i.i.d. para γ = 66,84 com HAC. É uma sensibilidade de ponderação e inferência, não evidência de que uma estimativa recupera a verdadeira aversão ao risco. A [reconstrução dos pontos da Figura 1](resultados/de_genaro_pricing.csv), com pesos identidade no primeiro passo, encontra prêmio anualizado previsto de 10,08% para a menor carteira (11,34% observado) e 6,22% para a maior (4,35% observado). São médias dentro da amostra, não previsões fora dela.

## Aplicação brasileira inspirada no tutorial

A [comparação brasileira](resultados/de_genaro_brasil.csv) usa os mesmos 100 trimestres, GMM duas etapas com HAC do pacote R, constante e crescimento do consumo de dois e três trimestres antes. No primeiro painel há apenas a Euler do Ibovespa; no segundo, a Euler da Selic e a equação de excesso do Ibovespa sobre a Selic. Mantendo a inflação realizada como deflator, a referência sai de p = **0,098** (γ = **6,59**, EP 3,89) para p = **0,414** (γ = **−1,97**, EP 0,49). O J não rejeita a 5% em nenhum dos dois, mas a aversão negativa no sistema conjunto contraria a interpretação usual das preferências CRRA. Os testes têm graus de liberdade diferentes e não são um teste formal de diferença entre os modelos. Tampouco se trata de comparar diretamente os níveis de γ Brasil/EUA: amostra, frequência, ativos, consumo e instrumentos diferem.

A [Selic SGS 4390](https://dadosabertos.bcb.gov.br/dataset/4390-taxa-de-juros---selic-acumulada-no-mes) é composta dos três retornos mensais do trimestre; o retorno bruto nominal é dividido pelo crescimento do IPCA no trimestre. É **proxy ex post**, não título real livre de risco conhecido antes do trimestre. Os instrumentos de consumo têm folga de divulgação, mas usam dados revisados retrospectivamente. A estimativa principal brasileira anterior (um ativo, lags de consumo e retorno e HAC Bartlett(2) em Python) continua no [painel original](resultados/extensao_brasil.csv); não é a especificação-base desta comparação.

## Como rodar

Na pasta do trabalho, instale as dependências Python e o pacote R `gmm` (testado com R 4.5.0, gmm 1.8 e sandwich 3.1-1) e rode `python executar.py`. Sem R, `python executar.py --sem-r` regenera os resultados em Python e os slides com as tabelas em R que já vêm calculadas. Os dados e o script originais do Dataverse (CC0 1.0) ficam separados do nosso código. Nenhuma conta, WRDS ou GPU é necessária.
