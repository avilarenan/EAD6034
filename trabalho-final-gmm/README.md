# GMM do consumo: reprodução e extensão brasileira

**Renan de Luca Avila · EAD6034 – Econometria de Séries Temporais · FEA-USP.**

[Enunciado original (DOCX)](enunciado_original.docx) · [Slides finais](resultados/seminario_final.pdf) · [Roteiro de fala](roteiro_seminario.md) · [PDF do checkpoint](resultados/checkpoint_19_11.pdf) · [Tabela lado a lado](resultados/tabela_I.csv) · [De Genaro: reprodução e comparação](nota_de_genaro.md) · [Dados e fontes](dados/README.md) · [Estimador em Python](estimate.py) · [Especificações alternativas](resultados/sensibilidade.csv)

## O que foi entregue

| Etapa | O que fizemos | Resultado principal |
| --- | --- | --- |
| Hansen–Singleton (1982/1984) | Implementamos a estimação em Python e comparamos oito linhas da Tabela I corrigida: dois blocos de consumo com retorno ponderado por valor e 1, 2, 4 e 6 defasagens. | Quatro estatísticas J coincidem a três casas com dados históricos de Gallant; as outras quatro usam uma reconstrução pública. [Tabela](resultados/tabela_I.csv) |
| Robustez dos dados nos EUA | Fixamos o consumo e substituímos a série de retorno real e suas defasagens. | Com dois lags e consumo de não duráveis, p passa de 0,0682 para 0,1010 no ajuste principal. A decisão muda a 10%, mas não a 5%, nas cinco variantes. [Resultados](resultados/retornos_cruzados.csv) |
| De Genaro e Astorino (2022) | Executamos o script depositado em R, conferimos as Tabelas 1 e 2, reconstruímos os pontos da Figura 1 e estimamos a especificação descrita no artigo. | Na Tabela 2, o p da rodada literal em duas etapas é <0,001; no desenho corrigido, 0,665 com i.i.d. e 0,280 com HAC. [Auditoria](nota_de_genaro.md) |
| Brasil | Estimamos a equação de um ativo e, separadamente, comparamos Ibovespa sozinho com um sistema que também inclui uma proxy ex post da Selic real. Ambos os exercícios usam 100 trimestres. | Na especificação principal de um ativo, J = 4,592 (p = 0,204). No comparativo do sistema conjunto, a aversão estimada muda de 6,59 para −1,97, embora nenhum dos dois testes rejeite a 5%. [Um ativo](resultados/extensao_brasil.csv) · [Comparação conjunta](resultados/de_genaro_brasil.csv) |
| Diagnósticos e simulação | Aplicamos ADF e Ljung–Box no exercício brasileiro, testamos outras janelas e instrumentos e rodamos 200 réplicas por cenário no Monte Carlo. | A 5%, o teste rejeitou em 3/200 réplicas sob a nula e em 126/200 sob a alternativa especificada. [Diagnósticos](resultados/diagnosticos_brasil.csv) · [Simulação](resultados/monte_carlo.csv) |

**Limites.** Não reproduzimos a Tabela I integral nem a Tabela III de Hansen–Singleton. O teste de troca de retornos não isola carteira, deflator e safra. A extensão brasileira usa séries revisadas e não reconstrói o conjunto de informações disponível em cada data. Não rejeitar o teste J não valida o modelo nem garante uma estimativa estável da aversão ao risco.

## Reprodução histórica

[Hansen (1982)](https://doi.org/10.2307/1912775) é o artigo designado: estabelece propriedades do estimador GMM e do teste das restrições sobreidentificadoras. Como não contém tabela empírica, seguimos a proposta enviada em outubro: reproduzir a aplicação de [Hansen e Singleton (1982)](https://doi.org/10.2307/1911873). Os números de referência vêm da [errata de 1984, p. 268, Tabela I](https://doi.org/10.2307/1911486); os autores corrigiram as séries de consumo. A aceitação deste desenho como **replicação estrita** continua sujeita à confirmação do professor.

A reprodução contém os dados mensais e **oito linhas da Tabela I**: os dois blocos de retorno ponderado pelo valor de mercado (VWR), com 1, 2, 4 e 6 defasagens. O primeiro bloco usa um arquivo histórico publicado; o outro usa uma aproximação pública. A Tabela I completa inclui também retornos igualmente ponderados. A Tabela III usa múltiplos retornos simultâneos: não foi reproduzida. O resultado de referência da tabela conjunta não foi recuperado com os dados disponíveis. Não foi necessário usar WRDS, Capital IQ nem Economática.

## Leitura da tabela

A condição de Euler é que o erro de apreçamento, `β × (crescimento bruto do consumo real per capita)^α × (retorno bruto real) − 1`, seja ortogonal aos instrumentos conhecidos antes do retorno. β é o fator de desconto **mensal** e −α mede aversão relativa ao risco no modelo CRRA. Para cada ativo e medida de consumo, a constante e L defasagens de cada uma das duas variáveis produzem 1+2L momentos para dois parâmetros. Há 239 observações transformadas de fevereiro/1959 a dezembro/1978; sobram 238, 237, 235 e 233 observações após formar os instrumentos.

O CSV traz coeficientes, erros-padrão, J, graus de liberdade, p-valores, datas e diferenças. A coluna *Prob* da publicação é a probabilidade **acumulada**. Para julgar rejeição usamos a **cauda superior**. Todos os p-valores da reconstrução principal excedem 5%. Isso não prova que o modelo é verdadeiro: no painel histórico a estimativa de α muda de sinal ao passar de uma para duas defasagens e os erros-padrão são grandes. A precisão da replicação numérica e a precisão com que se identifica a aversão ao risco são questões diferentes.

O estimador foi escrito para este trabalho. A configuração principal usa GMM iterado com covariância dos momentos centrada; a conferência do bloco histórico orientou essa escolha. Também reportamos GMM em duas etapas, matrizes não centradas e amostra comum. O texto dos autores descreve duas etapas e admite centrar os momentos; a coincidência numérica não demonstra qual rotina histórica foi executada. Consulte [Método e sensibilidade](metodo_gmm.md).

## Reproduzir com um comando

Ambiente de referência: Python 3.12. Após instalar as dependências, a execução não precisa de rede, senha nem arquivos externos. Os dois CSVs históricos contêm as séries transformadas; os insumos brasileiros congelados ficam em `dados/fontes_br/`. Instale também R e o pacote `gmm` (`install.packages("gmm")` em R). A partir desta pasta:

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
python executar.py
```

O script verifica a integridade dos dados, as datas, o posto das matrizes e a proximidade dos resultados com a errata; regenera o PDF, as tabelas comparativas, a análise de sensibilidade e o [manifesto](resultados/manifesto.json) com hashes e versões. A estimação é determinística; o Monte Carlo usa semente fixa. Sem R, use `python executar.py --sem-r` para rodar os módulos Python e recompor os slides com as estimativas em R já incluídas.

## Extensão brasileira e robustez

A [extensão trimestral](resultados/extensao_brasil.csv) aplica a mesma equação de Euler a consumo das famílias real por habitante e ao Ibovespa de retorno total, deflacionado pelo IPCA. A especificação principal usa GMM em duas etapas com covariância dos momentos centrada, pesos Bartlett HAC(2) e instrumentos 1, retorno e crescimento do consumo com 2 e 3 trimestres de defasagem. A amostra de estimação é 2001T4–2026T3 (100 observações). Veja [fontes e construção](dados/fontes_brasil.md).

O teste J é 4,592 (3 g.l.; p = 0,204), e o Ljung–Box(4) do erro de apreçamento dá p = 0,101. As séries em log do nível de consumo e do índice real não rejeitam raiz unitária pelo ADF com constante; suas taxas de crescimento/retorno log rejeitam. Esses são diagnósticos da amostra, não prova de estacionariedade em todos os regimes. A aversão relativa ao risco estimada é 3,12 (EP 3,02); a magnitude é imprecisa e muda de sinal conforme a janela ou os instrumentos. A segunda defasagem dá margem à divulgação; **as séries revisadas não constituem uma base point-in-time**. A especificação de uma defasagem é apenas contraste retrospectivo. As quatro especificações principais/sensibilidade na amostra cheia usam os mesmos 100 períodos. As duas janelas reduzidas são contínuas, sem juntar trimestres não consecutivos.

Nos EUA, os [retornos cruzados](resultados/retornos_cruzados.csv) mantêm o consumo e trocam a série de retorno bruto real, inclusive como instrumento. Com dois lags e consumo só de não duráveis, p = 0,0682 (QuantEcon) e 0,1010 (Gallant); as cinco variantes cruzam 10%, mas não 5%. A troca combina carteira, deflator e safra, sem atribuir causalmente a diferença a um deles.

O [Monte Carlo](resultados/monte_carlo.csv) usa semente 6034 e 200 réplicas emparelhadas por cenário. Simula crescimento positivo e um retorno obtido invertendo a Euler com alpha = −2 e beta = 0,99. O erro é independente sob a nula; no cenário alternativo, acrescenta-se uma função do choque de consumo do período anterior. Com o mesmo GMM em duas etapas, rejeição nominal a 5% ocorre em 1,5% e 63,0% das réplicas, respectivamente. Os valores descrevem este desenho simulado, não o tamanho ou poder universal do teste J.

**Reproduzibilidade.** `executar.py` regenera o checkpoint, as tabelas, os slides e o manifesto de versões/hashes. Os dados congelados são pequenos e o script roda em CPU, sem downloads depois de instalar as dependências. A extensão não é uma reprodução da Tabela III nem uma comparação estrutural direta entre frequências mensal e trimestral.


## Reprodução complementar: De Genaro e Astorino (2022)

A [nota técnica](nota_de_genaro.md) compara a nossa equação de um ativo com o CCAPM de dez carteiras do [tutorial](https://doi.org/10.1590/1982-7849rac2022210287.por), usando o [depósito dos autores](https://doi.org/10.7910/DVN/ZQRNZA). Reproduzimos os valores centrais do script e auditamos suas diferenças em relação ao texto. Na chamada de duas etapas da Tabela 2, a matriz do script usa o excesso contemporâneo da carteira 10 como instrumento e retira essa carteira dos ativos testados (418 meses, 20 momentos). A especificação descrita no artigo usa consumo defasado e mantém as dez carteiras e o T-bill (417 meses, 22 momentos). Na execução i.i.d., J passa de 133,38 para 16,81 (p de <0,001 para 0,665); com HAC, o p corrigido é 0,280. A comparação literal/corrigida muda instrumento, ativos e amostra ao mesmo tempo. No Brasil, com os mesmos 100 trimestres, instrumentos e estimador, comparamos a Euler do Ibovespa com um sistema de duas equações: Euler para a proxy Selic real e excesso de retorno do Ibovespa sobre essa proxy. Os p-valores são 0,098 e 0,414, com 1 e 4 graus de liberdade, respectivamente; a diferença de p-valores não é um teste entre modelos. Mantemos separados a [comparação com o publicado](resultados/de_genaro_publicado.csv), os [experimentos de sensibilidade](resultados/de_genaro_estimas.csv), os [pontos da Figura 1](resultados/de_genaro_pricing.csv) e o [painel brasileiro](resultados/de_genaro_brasil.csv).
