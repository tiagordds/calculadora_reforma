# Lucro Real trimestral na simulação rápida

[DECISÃO] Abertura em 12/12/2026. O Prompt 19 autoriza a estimativa individual de Lucro Real do primeiro trimestre de 2027 e a atualização normativa das jornadas rápidas. A árvore iniciou limpa em main, HEAD 5d0e55b. O plano é conferir fontes, versionar a CBS, compartilhar consumo e folha, implementar três formas de estimar o resultado e confrontar o conjunto com as referências A a F. Dependências incluem Django, as contas decimais e o contrato de replay. Riscos principais são duplicar despesas, usar um saldo para dois tributos e modificar memórias antigas. O aceite exige estimativa em um envio, refinamento empresarial, resultados parciais, quatro jornadas acessíveis, Chrome sem JavaScript, regressão nas duas plataformas e reprodução das cinco edições anteriores.

## Jornada e matriz de março de 2027

[CÓDIGO] Em [Simulação rápida local](http://127.0.0.1:8005/simular/), escolha Lucro Real trimestral, informe a média mensal ou o total anual, a atividade e a competência e aceite as premissas. O primeiro envio apresenta três cenários antes das compensações. Expanda uma margem para ver os tributos e os saldos. Ao refinar, selecione o modo de resultado, preencha os dados correspondentes e recalcule. A jornada usa o servidor Django local e funciona sem JavaScript, Java ou Docker. [Iniciar localmente](../README.md)

| Recorte de empresa não financeira | Resultado trimestral | Consumo privado ordinário em março | Demais obrigações |
|---|---|---|---|
| Comércio | Empresarial | IBS e CBS regulares | ICMS e folha |
| Indústria | Empresarial | IBS e CBS regulares | ICMS, IPI por produto e folha |
| Serviços ordinários | Empresarial | IBS e CBS regulares | ISS e folha |
| Misto | Uma apuração para até 12 grupos | Base e débitos por grupo, duas contas de crédito no CNPJ | Tributos pertinentes e uma folha |
| Especial ou a classificar | Fora da cobertura | Conferir tratamento | Conferir incidências |

[HIPÓTESE] A entrada representa receita após cancelamentos, devoluções e descontos incondicionais, com ICMS ou ISS próprios e sem IBS, CBS ou IPI por fora. O total anual dividido por 12 estima cada mês. Cada valor real, inclusive zero, substitui um mês. A empresa mista pode começar com a média empresarial para as margens. A segregação é necessária para atribuir incidências às atividades. Não há rateio automático de faturamento nem de custos. Em caso de divergência entre médias de grupos e da empresa, confira o faturamento. O resultado contábil informado continua independente da distribuição.

## Resultado e cálculo

| Modo ativo | Convenção | Tratamento do desconhecido |
|---|---|---|
| Margens | Receita de janeiro a março multiplicada pela margem tributável, já ajustada antes de compensações, igual para as duas bases por hipótese. Campo opcional aceita zero e negativos | Campo vazio oferece 10%, 20% e 30% sem escolher uma hipótese |
| Contábil | Resultado consolidado antes de IRPJ e CSLL, inclusive negativo. Somar adições e subtrair exclusões de cada tributo | Preencher os ajustes, inclusive zeros, ou declarar que inexistem. Falta em um tributo preserva o outro |
| Formação simplificada | Receita trimestral mais outras receitas, menos custo vendido, despesas operacionais, financeiras e outras, folha, encargos e tributos não recuperáveis ainda fora das demais parcelas. Aplicar os ajustes de cada tributo | Todos os componentes devem ser conhecidos ou explicitamente zerados. Demais obrigações de março continuam disponíveis |

[HIPÓTESE] A margem é uma sensibilidade matemática. Margens bruta, operacional, líquida, EBITDA e coeficientes de presunção têm definições próprias. Só o modo selecionado determina o resultado. A formação simplificada exclui IRPJ e CSLL, tributos já abatidos, valores recuperáveis e qualquer despesa já computada. Compras contextualizam apropriações. O valor patronal de março entra no subtotal de obrigações. O usuário informa no resultado apenas o custo trimestral ainda ausente das despesas. A classificação e a dedutibilidade dependem da escrituração.

[OFICIAL] Corte em 12/12/2026 para o primeiro trimestre completo de 2027. A apuração parte do resultado contábil ajustado por tributo. A CSLL é indedutível na determinação de ambas as bases. A periodicidade adotada encerra em 31/03. A opção anual por estimativas, balanços de suspensão ou redução e encerramento anual exigem outra metodologia. [DL 1.598, art. 6º](https://www.planalto.gov.br/ccivil_03/decreto-lei/del1598.htm) · [RIR/2018, art. 258](https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/decreto/d9580.htm) · [Lei 9.316, art. 1º](https://www.planalto.gov.br/ccivil_03/leis/l9316.htm) · [Lei 9.430, arts. 1º e 2º](https://www.planalto.gov.br/ccivil_03/leis/l9430.htm) · [IN RFB 1.700 consolidada](https://normas.receita.fazenda.gov.br/sijut2consulta/link.action?idAto=81268)

[OFICIAL][CÓDIGO] Cada conta aplica a menor quantia entre o saldo disponível e 30% do resultado ajustado positivo. A simulação pressupõe uso máximo autorizado e documentação comprobatória. O saldo final soma o remanescente e a perda fiscal gerada pelo resultado ajustado negativo. O prejuízo contábil isolado não gera saldo disponível. Se o saldo anterior for desconhecido, o débito antes da compensação continua visível. Quando a base ajustada é negativa, a compensação e o tributo são zero mesmo com saldo inicial desconhecido. A comprovação do saldo final continua pendente. [Lei 8.981, arts. 42 e 58](https://www.planalto.gov.br/ccivil_03/leis/l8981.htm) · [Lei 9.065, arts. 15 e 16](https://www.planalto.gov.br/ccivil_03/leis/l9065.htm)

[OFICIAL] IRPJ de 15% e adicional único de 10% sobre o excesso da base empresarial após compensação acima de R$ 20 mil por mês do período, ou R$ 60 mil no trimestre completo. CSLL de 9% no recorte não financeiro. A elegibilidade contempla opção, obrigatoriedade declarada, hipótese ou situação a confirmar. Verificar receita total anterior acima de R$ 78 milhões, proporcionalização para período inferior a doze meses e demais hipóteses legais, como rendimentos ou ganhos no exterior e determinados benefícios. [Lei 9.249, art. 3º](https://www.planalto.gov.br/ccivil_03/leis/l9249.htm) · [Lei 7.689, art. 3º, III](https://www.planalto.gov.br/ccivil_03/leis/l7689.htm) · [Lei 9.718, arts. 13 e 14](https://www.planalto.gov.br/ccivil_03/leis/l9718compilada.htm)

[DECISÃO] Decimal com precisão de 50 dígitos. Arredondar as bases simuladas, tributos individuais e provisão ao centavo, com metade para cima. Truncar o teto de compensação no centavo para respeitar o máximo. O equivalente gerencial divide o total trimestral por três. O subtotal mensal soma essa provisão após compensações e as obrigações líquidas ou componentes conhecidos de março. A taxa exibida usa o subtotal sobre a receita de março quando positiva. Pagamento líquido, retenções e antecipações permanecem em aberto. Completude numérica, natureza, sucesso técnico, elegibilidade e homologação fiscal são dimensões independentes.

## CBS e demais obrigações

[OFICIAL] A Resolução 61 de 10/12/2026 entrou em vigor na publicação, DOU de 11/12, nº 233, p. 4. A referência oficial de 2027 é 10,5%. Na falta de lei específica divergente, aplica-se a referência pelo art. 14, § 3º. O art. 347 reduz a alíquota em 0,1 ponto percentual em 2027 e 2028. O parâmetro ordinário derivado para março é 10,4%. O IBS de 0,05% estadual e 0,05% municipal é calculado separadamente. O redutor das compras governamentais e combustíveis em regime específico ficam fora do cenário. Até o corte, a consulta não identificou ato complementar com incidência divergente neste recorte. Reconsultar antes da competência. [Registro e DOU](https://legis.senado.gov.br/norma/44612226) · [Texto oficial do Senado](https://legis.senado.leg.br/sdleg-getter/dadosabertos/documento/7f4d3873-8d5d-4886-9fa6-c94f650ae982) · [PRS 76/2026](https://www25.senado.leg.br/web/atividade/materias/-/materia/176876) · [LC 214, arts. 12, 14, 344 e 347](https://www.planalto.gov.br/ccivil_03/leis/lcp/lcp214compilado.htm)

[CÓDIGO] A edição regular-quick-2027-02 vale no Híbrido, Presumido e Real rápidos. A taxa personalizada entra como hipótese incidente final. As memórias 04 e 05 mantêm o padrão de 10% daquela época. Cada grupo admite base própria, exclusões ou preço final. Na convenção de preço, a base é (preço menos exclusões) dividida por um mais as taxas incidentes em fração. No cenário de receita fiscal, a base inicial máxima considera exclusões zero. Apropriações desconhecidas preservam débitos brutos e sensibilidades de 0%, 25% e 50% por tributo. Uma apropriação declarada autoriza considerar movimentos acessórios em branco como zero. As contas do CNPJ preservam estornos, ajustes, créditos utilizados e saldos credores sem compensação cruzada.

[OFICIAL][CÓDIGO] A transição ordinária de 2027 exclui PIS e Cofins da estimativa. ICMS e ISS permanecem. A redução a zero do IPI tem exceções ligadas à industrialização incentivada na Zona Franca de Manaus. Confirmar produto, local e eventual Imposto Seletivo. O formulário aceita líquido apurado ou base e taxa, com créditos necessários para o líquido de ICMS e IPI. Para a folha ordinária, o total patronal informado prevalece sobre CPP de 20% das bases de empregados, avulsos e individuais incluindo pró-labore, RAT informado ajustado por FAP sobre empregados e avulsos e terceiros informados. Excluem-se FGTS, descontos dos segurados, substituições e adicionais especiais. [EC 132, ADCT arts. 126 e 128](https://www.planalto.gov.br/ccivil_03/constituicao/emendas/emc/emc132.htm) · [Lei 8.212, art. 22](https://www.planalto.gov.br/ccivil_03/leis/l8212compilado.htm)

[DECISÃO] A reconsulta da LC 239 e das orientações oficiais disponíveis até 12/12 não identificou instrução suficiente para distribuir a majoração da CSLL no primeiro trimestre de transição do Presumido. Permanece parcial a CSLL nesse regime quando há excedente. Os coeficientes e a majoração do Presumido são exclusivos daquela apuração. [LC 239, arts. 4º e 15](https://www.planalto.gov.br/ccivil_03/leis/lcp/lcp239.htm) · [Delimitação da etapa anterior](QUICK_CALCULATOR_05.md)

## Referências independentes

[DOCUMENTADO] Prompt 19, caso A. Receita mensal de R$ 100 mil e trimestral de R$ 300 mil, sem compensações. Valores em reais.

| Margem | Base | IRPJ | Adicional | CSLL | Trimestre | Mensal |
|---|---:|---:|---:|---:|---:|---:|
| 5% | 15.000 | 2.250 | 0 | 1.350 | 3.600 | 1.200 |
| 10% | 30.000 | 4.500 | 0 | 2.700 | 7.200 | 2.400 |
| 20% | 60.000 | 9.000 | 0 | 5.400 | 14.400 | 4.800 |
| 30% | 90.000 | 13.500 | 3.000 | 8.100 | 24.600 | 8.200 |
| 40% | 120.000 | 18.000 | 6.000 | 10.800 | 34.800 | 11.600 |

[DOCUMENTADO] B gera R$ 30 mil em cada conta de perda fiscal e imposto zero sobre resultado ajustado de menos R$ 30 mil. C usa R$ 30 mil dos R$ 80 mil em cada saldo sobre R$ 100 mil ajustados, restando R$ 50 mil em cada conta. Os tributos somam R$ 17.800. D ajusta R$ 80 mil para R$ 90 mil de IRPJ e R$ 85 mil de CSLL, com R$ 24.150 no trimestre. E soma R$ 60 mil de comércio e R$ 40 mil de serviços por mês e chega a R$ 4.800 mensais com margem de 20%. F aplica sobre R$ 100 mil CBS de R$ 10.400 e IBS de R$ 100. Com apropriações de R$ 2.500 e R$ 25, os líquidos são R$ 7.900 e R$ 75.

## Contrato, implementação e evidências

[CÓDIGO] POST com CSRF na rota existente. A edição rapida-06 aceita os regimes traditional, hybrid, presumed e actual. No Real, mode seleciona margin, accounting ou build. Os grupos g1 a g12 guardam descrição, atividade, média mensal ou anual, janeiro a março e origens. A memória contém inputs normalizados, null para ausência, decimais em texto, parâmetros, fontes, escopo, estados, débitos, contas, cenários antes e depois das compensações, subtotais e SHA-256 dos produtores. A troca de regime reaproveita faturamento e competência e exige rever premissas. Entre os dois regimes sobre o lucro, também transfere campos comuns dos grupos, consumo e folha. Sem persistência financeira.

[CÓDIGO] Novos módulos em parameters/quarter.py, tax/actual.py, tax/money.py, simulation/actual.py, simulation/company.py, web/actual_form.py e web/company_form.py. A integração ajusta simulation/quick.py, simulation/quick_hybrid.py, simulation/presumed.py, tax/presumed.py, web/quick.py, web/presumed.py, web/presumed_form.py e web/management/commands/replay_quick.py. Os templates actual_fields, actual_premises e actual_results complementam home, quick, presumed e presumed_premises com o CSS de web/static/web/site.css. Os componentes compartilhados usam tax/regular.py e tax/credits.py. Os ensaios estão em [test_actual.py](../tests/test_actual.py), [check_actual.py](../tests/browser/check_actual.py) e [check_quick_hybrid.py](../tests/browser/check_quick_hybrid.py).

[EXECUTADO] Em 12/12/2026, com chave efêmera, a campanha final retornou 546 testes aprovados e quatro integrações desmarcadas em cada plataforma. As quatro integrações reais passaram separadamente em cada ambiente. Django e dependências retornaram zero nas duas plataformas. O pip no contêiner desativou o cache local sem permissão de escrita. No Linux, a imagem web foi construída com as dependências fixadas. Os comandos principais foram executados na raiz com os ambientes correspondentes ativos.

```text
python -m pytest -q --tb=short
python manage.py check
python -m pip check
docker compose -p quick19 build web
docker run --rm --network none -e DJANGO_SECRET_KEY quick19-web python -m pytest -q -p no:cacheprovider --tb=short
python -m adapters.launch --java scratch/jdk/jdk-21.0.13+9/bin/java.exe --openssl "C:/Program Files/Git/usr/bin/openssl.exe"
python -m pytest -q -m engine_integration --tb=short
docker compose -p quick19 up -d --wait regular
docker compose -p quick19 run --rm --no-deps web python -m pytest -q -p no:cacheprovider -m engine_integration
docker compose -p quick19 down
```

[EXECUTADO] Chrome 158.0.8127.108 sem JavaScript nem motor, 320 e 1366 px, com Django local e CSS servido por `python manage.py runserver 127.0.0.1:8139 --noreload --insecure`. No ambiente Playwright local, `python tests/browser/check_actual.py http://127.0.0.1:8139 scratch/quick19/browser` percorreu margens, ajustes, compensação, despesas, erro de entrada, memória e troca dos quatro regimes. Também passaram check_presumed.py, check_quick_hybrid.py, check_quick.py e check_groups.py com os mesmos argumentos. As oito duplas de memórias tiveram SHA-256 idêntico nas duas larguras. A extração inicial deixou uma referência a ZERO sem importação, corrigida antes da regressão. O roteiro antigo do Híbrido esperava 10% no primeiro envio. A atualização verifica R$ 17.957,13 no cenário ordinário e preserva o refinamento histórico com taxa personalizada de 10%.

[EXECUTADO] O comando `python manage.py replay_quick docs/evidencias/rapida06/margens.json` reproduziu integralmente a memória. Repetir para [ajustes](evidencias/rapida06/ajustes.json) e [compensação](evidencias/rapida06/compensacao.json). As três memórias, incluindo [margens](evidencias/rapida06/margens.json), e as outras cinco exportações sintéticas de navegador passaram. O teste de adulteração rejeitou a referência alterada. O produtor atual conferiu as cinco memórias rápidas arquivadas. As árvores de c3c58fb, 24aaa08, 1598271, 85c8a26 e 5d0e55b, extraídas por git archive em scratch/quick19, reproduziram integralmente, respectivamente, refinado.json, advocacia.json, empresa.json, hibrido.json e comercio.json das edições 01 a 05. Use o manage.py da árvore correspondente e o caminho da memória original.

[EXECUTADO] Em 12/12/2026, `python -` leu em UTF-8 o README e os 14 documentos alterados ou criados, verificou o fechamento dos blocos de código, a largura das tabelas e o destino de 292 links locais, sem apontamentos. A verificação de links cobre caminhos locais. `git diff --check` e `git diff --exit-code -- docs/evidencias/rapida01 docs/evidencias/rapida02 docs/evidencias/rapida03 docs/evidencias/rapida04 docs/evidencias/rapida05` retornaram zero.

[DECISÃO] A homologação requer confronto profissional de escrituração, ajustes, saldos de prejuízo fiscal e base negativa, apurações de março e atos vigentes na competência. Restrições societárias, prejuízos não operacionais, regimes especiais, apuração anual e guias ficam fora do recorte. O Prompt 20 proposto tratará do Comparador Generalista dos Quatro Enquadramentos quando autorizado.
