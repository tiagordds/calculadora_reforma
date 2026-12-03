# Apuração empresarial por grupos de receita

## Abertura · 01/12/2026

[DECISÃO] O Prompt 16 autoriza a segregação geral tradicional de março/2027. A árvore iniciou limpa em main, HEAD e origin/main em 24aaa08, depois de c3c58fb. Objetivo: obter DAS por receita e por empresa com uma base histórica e um Fator R. Plano: integrar grupos opcionais ao formulário, reaproveitar a seleção e as regras da edição 02 e a consolidação do C09, conferir referências, replays, navegador e regressão nas duas plataformas. Riscos principais: perder dados ao editar, duplicar folha e arredondar antes de somar. Aceite: reproduzir os três totais de referência, preservar grupos parciais, integridade histórica e as jornadas de uma atividade.

## Uso e contrato

[CÓDIGO] Em /simular/, uma atividade continua funcionando com um envio. Para segregar, selecione **Tenho atividades com receitas de tipos diferentes**, mantenha o regime tradicional, março/2027 e confira as premissas. Na etapa seguinte, atribua o anexo ou regra de Fator R e a receita de março a cada grupo. A descrição é opcional. Acrescente ou remova linhas e recalcule. Pode passar de uma simulação homogênea à segregada e voltar escolhendo o anexo. As linhas ficam no formulário durante essa troca. A edição aceita até 12 grupos por envio.

[CÓDIGO] O contrato rapida-03 mantém os dados empresariais no registro de entradas e acrescenta uma lista groups. Cada item guarda id estável durante a edição, description, annex, treatment, revenue e origin. Na jornada homogênea, o anexo principal continua dirigindo o cálculo. Na segregada, a memória contém group_reconciliation, histórico empresarial, rate_basis, known_calendar_revenue, RBT12r, decisões de Fator R, company_cases e uma apuração previdenciária empresarial. Cada cenário contém os resultados dos grupos e sua consolidação. A memória mantém os hashes de parâmetros e software, premissas, estados e entradas. [Coordenação](../simulation/groups.py) · [Contrato do formulário](../web/group_form.py)

[DECISÃO] Pedir valores em reais evita transformar percentuais aproximados em receitas aparentemente precisas. Campo vazio significa desconhecido, zero significa ausência declarada de receita naquele grupo. Quando todas as receitas estão preenchidas, a soma determina a receita empresarial de março, salvo total real explicitamente declarado. Nesse caso as partes devem reconciliar com o total, mesmo que a média histórica seja diferente. Um excesso conhecido já aciona a triagem, inclusive quando o grupo que contém a receita ainda não tem tratamento identificável.

## Matriz de março de 2027

| Grupo ou combinação | Faixas 1–5 | Faixa 6 ou situação territorial incerta |
|---|---|---|
| I comércio e II indústria | DAS ordinário sobre a receita própria do grupo, com partilha de ICMS e, no II, IPI | Subtotal federal, ICMS e IBS em aberto |
| III e V serviços | DAS com ISS, segundo o anexo informado | Subtotal federal, ISS e IBS em aberto |
| Serviço sujeito ao Fator R | Todos os grupos vinculados seguem o mesmo ramo III ou V | Mesmo ramo empresarial, apenas parcelas qualificadas |
| IV serviços | DAS com ISS. CPP externa, independente do cálculo do DAS | Subtotal federal e pendências da previdência e dos tributos territoriais |
| Combinações e grupos repetidos | Faixa pela RBT12 empresarial. A soma do DAS pode estar completa mesmo com a carga abrangida pendente | O impedimento vigente declarado permite identificar o DAS federal. Tributos externos continuam em aberto |
| Receita desconhecida, anexo incerto ou tratamento especial | Parcela afetada em aberto, preservando valores das demais atividades | Aplicam-se as mesmas restrições por grupo e os limites da empresa |

[OFICIAL] Consulta em 01/12/2026. A LC 123, art. 18, e os arts. 21, 25 e 26 da Resolução CGSN 140, no texto aplicável em março/2027, vinculam a alíquota à história empresarial e a incidência às receitas segregadas. No mercado interno do recorte, RBT12r coincide com a RBT12. A folha elegível de fevereiro/2026 a janeiro/2027 rege todos os serviços declarados sujeitos ao fator. A fronteira de 28% inclui a igualdade. Com informação parcial, o piso de folha pode bastar para fixar o III. Nos demais casos a tela apresenta duas hipóteses empresariais. [LC 123](https://www.planalto.gov.br/ccivil_03/leis/lcp/lcp123.htm) · [Resolução CGSN 140](https://normas.receita.fazenda.gov.br/sijut2consulta/link.action?idAto=92278) · [Tabelas, vigências e fontes da edição anterior](QUICK_CALCULATOR_02.md)

[OFICIAL] A IN RFB 2.110, arts. 170–171, distingue trabalhadores exclusivos de atividades do IV, exclusivos dos demais anexos e concomitantes. Para os primeiros, apura-se a contribuição patronal ordinária sobre a base devida fora do DAS conforme o regime aplicável. Para os segundos, a substituição ocorre pelo Simples. Para os concomitantes, a parcela patronal segue a proporção de receita do IV sobre a receita total na competência. Há regras próprias de décimo terceiro. A consulta Cosit 169 esclarece inclusive a competência sem receita do IV para trabalhadores concomitantes. [IN RFB 2.110](https://normas.receita.fazenda.gov.br/sijut2consulta/link.action?idAto=126687) · [Solução de Consulta Cosit 169](https://normas.receita.fazenda.gov.br/sijut2consulta/anexoOutros.action?idArquivoBinario=74473)

[DECISÃO] As bases atuais descrevem o estabelecimento exclusivamente no IV. Quando todos os grupos são ordinários IV, a CPP sobre bases de empregados/avulsos e individuais e o RAT qualificado são avaliados uma única vez. Em combinação com outro anexo, a memória identifica as contribuições externas pendentes. Para qualificar essa extensão, obter bases de março por vínculo e categoria, receita do IV e total, RAT e ajuste aplicável, adicionais, CPRB, obras e condições específicas. A folha histórica utilizada para o fator não discrimina essas bases. FGTS, descontos dos segurados e demais encargos permanecem fora do total.

## Consolidação e exemplos independentes

[CÓDIGO] A memória preserva a conta e a receita de cada grupo. Para consolidar, reúne receitas ordinárias equivalentes por anexo no cenário, calcula as rubricas analíticas e usa a consolidação do C09. O centavo mínimo é aplicado aos valores exibidos. Os resíduos medem a diferença entre o consolidado e as somas exibidas por grupo e tributo. Assim três grupos de R$ 0,01 no I, com alíquota de 8,825%, exibem um centavo por grupo e consolidam em R$ 0,01, com resíduo de R$ 0,02. [Núcleo do C09](../simulation/mixed.py)

| RBT12 de R$ 1,2 milhão | Conta sobre os grupos em março | DAS consolidado |
|---|---|---|
| R$ 60 mil no I e R$ 40 mil no III | 60.000 × 8,825% + 40.000 × 13,03% | R$ 10.507,00 |
| Mesmas receitas, serviço no V | 60.000 × 8,825% + 40.000 × 19,075% | R$ 12.925,00 |
| R$ 60 mil no II e R$ 40 mil no IV | R$ 5.595,00 + R$ 4.274,00 | R$ 9.869,00, com previdência externa pendente |
| Cinco grupos de R$ 20 mil, um por anexo | 20.000 × (8,825% + 9,325% + 13,03% + 10,685% + 19,075%) | R$ 12.188,00, com previdência externa pendente |

[CÓDIGO] Para total anual extrapolado, o DAS consolidado precisa ser determinável e a repetição da receita mensal precisa permanecer dentro do sublimite projetado. A extrapolação considera condições constantes. Um total parcial ou uma soma conflitante fica fora do cálculo de carga efetiva completa. A triagem distingue RBT12, receita disponível por ano civil, limite nacional e sublimite. Situações territoriais diferentes por estabelecimento ou grupo exigem outra apuração.

## Próxima expansão proposta

[DECISÃO] A futura calculadora rápida do Simples Híbrido pode utilizar os mesmos identificadores, histórico, opções empresariais, cenários vinculados e consolidação. A próxima fatia precisará versionar a trajetória híbrida, base e exclusões por grupo, registrar créditos uma vez por tributo da empresa e reconciliar a opção empresarial e as obrigações regulares com fontes independentes. A implementação e a publicação dependem de autorização própria.

## Evidências da campanha

[EXECUTADO] Em 01/12/2026, a campanha usou exemplos sintéticos, chave efêmera, ambiente virtual do projeto no Windows e imagem web do Compose em Linux. A sondagem inicial encontrou o daemon Docker desligado. Após iniciar o Docker Desktop, as execuções concluíram.

| Verificação | Comando, entrada e retorno |
|---|---|
| Software Windows | `python -m pytest -q` executou 488 testes, todos aprovados, com quatro integrações desmarcadas. `python manage.py check` e `python -m pip check` retornaram zero |
| Compatibilidade Linux | `docker compose -p quick16 build web` e `docker run --rm --network none -e DJANGO_SECRET_KEY quick16-web python -m pytest -q -p no:cacheprovider`: 488 aprovados e quatro integrações desmarcadas |
| Motor fiscal privado | Após o canário do lançador Windows e do serviço regular do Compose, `python -m pytest -q -m engine_integration` passou os quatro casos em cada plataforma. A apuração rápida registra lista de motores vazia |
| Interface | `python tests/browser/check_groups.py http://127.0.0.1:8005 scratch/quick16/windows`, repetido na porta 8028 contra Linux. Chrome 158.0.8127.37, JavaScript desligado, servidor web sem dependência da JVM, larguras de 320 e 1366 px, retorno 0. Abrir estimativa inicial, segregar, adicionar e remover grupo, conferir R$ 9.869,00 e voltar ao I preservando as receitas. O roteiro homogêneo check_quick.py também passou nas duas larguras no Windows |
| Replay atual | As quatro exportações do navegador coincidiram após normalização de fim de linha. `python manage.py replay_quick docs/evidencias/rapida03/empresa.json` reproduziu a memória atual. A suíte rejeitou alteração no DAS consolidado |
| Conferência histórica | Na árvore atual, `python manage.py replay_quick docs/evidencias/rapida01/refinado.json` e o equivalente para rapida02/advocacia.json conferiram parâmetros, resultados e a assinatura do produtor arquivado |
| Reprodução pelo produtor histórico | Exportações de `git archive c3c58fb` e `git archive 24aaa08` em scratch/quick16. Dentro de cada árvore, o mesmo comando replay_quick reproduziu integralmente a memória da respectiva edição com seu próprio código. Retorno 0 em ambos |
| Conformidade fiscal | Confronto com PGDAS-D e demonstrativos previdenciários oficiais de março/2027, avaliação da atividade e revisão profissional permanecem pendentes. O ensaio de interface foi automatizado |

[Memória de indústria e serviços](evidencias/rapida03/empresa.json) · [Referências aritméticas e regressão empresarial](../tests/test_groups.py) · [Jornada de navegador](../tests/browser/check_groups.py)

## Arquivos da entrega

| Área | Criados | Alterados |
|---|---|---|
| Apuração | simulation/groups.py, parameters/quick_assumptions_03.json | simulation/quick.py, parameters/quick.py |
| Interface e replay | web/group_form.py, web/templates/web/group_results.html | web/quick.py, web/templates/web/quick.html, web/management/commands/replay_quick.py |
| Evidências | tests/test_groups.py, tests/browser/check_groups.py, docs/evidencias/rapida03/empresa.json | — |
| Documentação | docs/QUICK_CALCULATOR_03.md | README.md, docs/ROADMAP.md, docs/DECISIONS.md, docs/PRODUCT_SPEC.md, docs/WEB_EXPERIENCE.md, docs/ASSUMPTIONS.md, docs/TAX_PARAMETERS.md, docs/TEST_SCENARIOS.md, docs/KNOWN_LIMITATIONS.md |

[EXECUTADO] Entrega na árvore local de main, base 24aaa08. Sem commit, push ou publicação.
