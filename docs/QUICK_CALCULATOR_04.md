# Simples Híbrido na calculadora rápida

## Abertura em 02/12/2026

[DECISÃO] O Prompt 17 autoriza a estimativa empresarial híbrida doméstica ordinária de março/2027. A árvore iniciou limpa em main, com HEAD e origin/main em 1598271, precedido de 24aaa08. Objetivo e aceite: obter uma estimativa bruta em um envio, separar contas de IBS/CBS e permitir refinar preço, receita, histórico, exclusões e créditos sem perder entradas. Plano: consultar calendário e taxas, integrar as bases regulares ao núcleo dos cinco anexos, validar o contrato e reproduzir os exemplos e as jornadas anteriores. Dependências: edições nacionais fixadas, comparadores C01/C08/C09, grupos empresariais e núcleo de créditos. Riscos: confundir preço e receita, reutilizar histórico incompatível, atribuir crédito duas vezes ou aplicar a redução de transição duas vezes. Verificar software, compatibilidade, integrações e navegador em campanhas separadas.

## Primeiro envio e refinamento

[CÓDIGO] Em **/simular/**, informe a média mensal ou o total anual, escolha **Simples Híbrido**, março/2027 e o anexo ou atividade, leia e aceite as premissas. A convenção inicial é receita fiscal sem IBS e CBS. A calculadora apresenta DAS remanescente, débitos regulares, soma antes dos créditos e carga sobre o preço final identificado. Cada total indica as parcelas que abrange. A opção empresarial tem situação própria, inclusive quando o cálculo é apenas hipotético.

[HIPÓTESE] A estimativa inicial pressupõe empresa ao menos no 14º mês, regime de competência e vendas domésticas privadas ordinárias a taxas integrais. A média estima os meses faltantes do histórico fiscal híbrido e o movimento de março. O formulário permite indicar que a venda de março representa preço final, substituir a média histórica por outra média fiscal própria ou substituir cada mês. Aceitar a mesma média numérica como aproximação nas duas trajetórias não transforma preço de venda em receita fiscal observada. Cada trajetória tem sua própria série, de fevereiro/2026 a janeiro/2027 no recorte qualificado. [Metodologia da janela](QUICK_CALCULATOR_01.md)

[CÓDIGO] Após o primeiro envio é possível editar o valor de março, a base ou as exclusões por atividade, a taxa hipotética, a folha e a composição dos créditos. A troca de regime conserva as entradas. A referência tradicional é opcional, com volume e preço final conciliados e histórico tradicional próprio. Para receitas mistas, informe o valor de cada grupo. O software não estima a composição das atividades a partir de uma média única.

## Cobertura por atividade e faixa

| Anexo ou atividade | Faixas 1–5, com condições territoriais atendidas | Faixa 6, parcela federal remanescente identificável |
|---|---|---|
| I, revenda ordinária | Repartição de comércio, com ICMS no DAS. Exclusões da base regular informadas ou hipotéticas | IRPJ, CSLL e CPP |
| II, produção própria ordinária | Preserva a repartição com IPI e ICMS. O gestor informa os valores excluíveis contidos na receita | IRPJ, CSLL, CPP e IPI |
| III, serviço ordinário | ISS com repartição e teto aplicável. Admite hipótese de ISS proporcional em serviço homogêneo | IRPJ, CSLL e CPP |
| IV, serviço ordinário | ISS com teto e redistribuição próprios. CPP patronal fora do DAS, calculável quando o perfil e as bases forem qualificados | IRPJ e CSLL. Previdência externa separada |
| V, serviço ordinário | Repartição própria e ISS. O tratamento regular depende da natureza do serviço | IRPJ, CSLL e CPP |
| Serviços sujeitos ao Fator R | Folha e RBT12 da trajetória determinam III ou V. Com folha incompleta, o cálculo apresenta os ramos aplicáveis | Parcela federal do ramo correspondente |
| Múltiplas atividades | Até doze grupos, cada qual com composição própria, uma opção e duas contas para o CNPJ | Subtotais federais disponíveis por grupo e pendências do estabelecimento |

[CÓDIGO] A RBT12 define a faixa e, com a parcela a deduzir e a alíquota nominal, a alíquota efetiva. O núcleo empresarial calcula o DAS sobre as receitas fiscais e aplica a partilha inclusive após o teto de ISS e sua redistribuição. A jornada retira da partilha resultante exclusivamente IBS e CBS. Consolida os valores analíticos antes dos centavos, conserva as parcelas e os resíduos de exibição. Grupos sujeitos ao mesmo Fator R usam o mesmo ramo dentro de um cenário. Uma mudança no histórico híbrido pode alterar a faixa ou o ramo sem alterar a trajetória tradicional. [Tabelas e fronteiras](QUICK_CALCULATOR_02.md) · [Consolidação empresarial](QUICK_CALCULATOR_03.md)

[DOCUMENTADO] A parcela federal da sexta faixa não resolve a situação de ICMS/ISS. A triagem considera situação territorial e valores disponíveis por ano civil. A parcela patronal externa do IV exige bases previdenciárias de março e perfil ordinário. Em concomitância, a alocação da folha pode ficar pendente. Advocacia identificada exige qualificação própria da tributação regular. O estimador conserva o DAS calculável a partir de receita fiscal identificada. Regimes especiais, benefícios, exportações, monofasia, tratamento individual de produtos e tributos cobrados separadamente fora da convenção requerem apuração específica.

## Base regular, créditos e calendário

[CÓDIGO] Para cada grupo, P é o preço final, H a receita fiscal, X as exclusões contidas nessa receita, B a base comum regular e t a soma das alíquotas incidentes em forma decimal. Na convenção de venda usada aqui, P = H + t × B e B = H − X. Se o gestor informa preço, o cálculo resolve B = (P − X) ÷ (1 + t). Se informa receita fiscal, calcula B primeiro e reconstrói o preço. Uma base informada permite calcular cada débito com alíquota conhecida. Quando os dados permitem a conferência, o sistema reconcilia venda, exclusões e base ao centavo. Excluir o ICMS, ISS ou IPI efetivamente pertinente exige conhecer a composição da operação. O cenário inicial X = 0 corresponde à base máxima dentro dessa convenção. O gestor pode exigir exclusivamente dados identificados e receber resultado parcial.

[HIPÓTESE] Para um único grupo homogêneo de serviços, o gestor pode informar uma proporção de ISS excluível sobre H e as demais exclusões. Com proporção s, a equação passa a B = H × (1 − s) − X, sendo X as demais exclusões. A hipótese exige que a proporção corresponda à operação. A parcela de ISS, ICMS ou IPI do DAS não alimenta automaticamente a exclusão. [Metodologia de serviços](SIMPLES_SERVICES_HYBRID_01.md)

[OFICIAL] A revisão de 02/12/2026 conserva para 2027 IBS estadual de 0,05% e municipal de 0,05%. O art. 347 prevê redução transitória de 0,1 ponto percentual na CBS no recorte ordinário. O Acórdão TCU 2933/2026 calculou a referência de 11,3%. O AVS 1/2026 estava em tramitação no Senado. A consulta não identificou fixação definitiva da CBS incidente de março/2027. O art. 349, § 2º, disciplina o uso temporário do cálculo do TCU se ultrapassado o prazo de 22 de dezembro e os efeitos de fixação posterior. Verificar os atos vigentes antes do uso fiscal. A edição mantém o parâmetro oficial incidente em aberto. Os 10% do cenário já representam a taxa incidente após transição e são ajustáveis ou dispensáveis. [LC 214, arts. 12, 344, 347 e 349](https://www2.camara.leg.br/legin/fed/leicom/2025/leicomplementar-214-16-janeiro-2025-796905-normaatualizada-pl.html) · [Cálculo do TCU](https://legis.senado.leg.br/sdleg-getter/documento/download/e618b27c-0ccd-465d-99b6-ef35ef497900) · [Tramitação no Senado](https://www25.senado.leg.br/web/atividade/materias/-/materia/176221)

[OFICIAL][CÓDIGO] Para empresa madura, a janela excepcional para o primeiro semestre de 2027 foi de 01/09 a 30/10/2026, com cancelamento de 03/11 a 20/12/2026. Pedido ordinário em março de 2027 tem efeitos a partir de julho. A interface distingue vigência declarada, desconhecimento, avaliação futura, ausência e impedimento. Datas opcionais permitem detectar pedido fora da janela ou cancelamento. O resultado hipotético continua disponível com a situação da opção identificada. [Resolução CGSN 194/2026](https://www.in.gov.br/web/dou/-/resolucao-cgsn-n-194-de-25-de-setembro-de-2026-735097948) · [Manual da Receita Federal](https://www8.receita.fazenda.gov.br/simplesnacional/Arquivos/manual/Manual%20op%C3%A7%C3%A3o%20regime%20regular%20IBS%20e%20CBS%20no%20Simples%20Nacional.pdf) · [Resolução CGSN 196/2026 e quadros de partilha](https://www.in.gov.br/web/dou/-/resolucao-cgsn-n-196-de-16-de-novembro-de-2026-745832719)

[CÓDIGO] A conta da CBS e a conta do IBS recebem os débitos consolidados do CNPJ. O gestor pode registrar compras, base de aquisição e regime dos fornecedores para contextualizar a origem. O campo de crédito estimado permanece em aberto enquanto faltar fundamento. Crédito apurado, apropriação declarada, saldo anterior, ajuste e estorno são entradas distintas. A conta determina utilização e saldo credor por tributo. Ao declarar a conta completa, movimentos acessórios vazios valem zero. A apropriação em branco mantém a obrigação após créditos em aberto. A sensibilidade aplica o percentual informado a cada débito de forma independente. Os percentuais de 0%, 25% e 50% não comprovam direito nem antecipam a guia. [LC 214, arts. 41 a 53](https://www2.camara.leg.br/legin/fed/leicom/2025/leicomplementar-214-16-janeiro-2025-796905-normaatualizada-pl.html)

## Exemplos sintéticos de março de 2027

| Cenário | DAS remanescente | CBS bruta | IBS bruto | Antes de créditos | Após apropriações declaradas |
|---|---:|---:|---:|---:|---:|
| I, R$ 100.000 de receita fiscal, X = 0 e RBT12 de R$ 1,2 milhão | R$ 7.457,13 | R$ 10.000,00 | R$ 100,00 | R$ 17.557,13 | Em aberto |
| I, R$ 100.000 de preço final, exclusões de R$ 2.700 e a mesma RBT12 | R$ 6.791,52 | R$ 8.837,42 | R$ 88,37 | R$ 15.717,31 | R$ 14.202,31 com CBS de R$ 1.500 e IBS de R$ 15 |
| Mista, R$ 60.000 de preço no comércio e R$ 40.000 no serviço III | R$ 8.045,44 | R$ 8.500,00 | R$ 85,00 | R$ 16.630,44 | R$ 16.530,44 com CBS de R$ 100 e IBS zero |

[EXECUTADO] No primeiro exemplo, o preço final projetado é R$ 110.100. Os cenários de utilização de créditos de 0%, 25% e 50% dos respectivos débitos resultam em R$ 17.557,13, R$ 15.032,13 e R$ 12.507,13. No segundo, a base é R$ 88.374,21 e a receita fiscal R$ 91.074,21. A referência tradicional ao mesmo preço foi R$ 8.825. Os testes do terceiro exemplo usam RBT12 híbrida de R$ 1,19 milhão, folha de R$ 335.999,99 e exclusões de R$ 4.950 e R$ 1.465. No exemplo homogêneo de serviços, a mesma folha e RBT12 com preço de R$ 100.000 e proporção declarada de ISS de 4,226639% reproduzem R$ 18.709,52 antes dos créditos. Todos usam CBS hipotética de 10%. [Exemplo comercial C01](PHASE_04.md) · [Serviços C08](SIMPLES_SERVICES_HYBRID_01.md) · [Misto C09](SIMPLES_MIXED_HYBRID_01.md)

[EXECUTADO] Exemplo parcial com receita fiscal de R$ 100 mil no I e base máxima aceita: ao deixar a taxa da CBS em aberto, permanecem o DAS de R$ 7.457,13 e o débito de IBS de R$ 100. Ao exigir exclusões identificadas e omitir a base, resta o DAS. No IV exclusivo ordinário, com base de empregados zero e de contribuintes individuais de R$ 3.000, a contribuição externa adiciona R$ 600. Em combinação II + IV com folha sem alocação, o total com contribuição patronal fica em aberto.

## Contrato, memória e verificação

[OFICIAL] Na reconsulta de 06/12/2026, o Senado informava que a CAE tinha pautado a referência de 11,3% do TCU para 08/12. A CBS incidente de março seguia em aberto. O Decreto 13.194/2026 também atualizou o art. 41, § 5º, do regulamento da CBS sobre a vedação de saída do regime regular após ressarcimento no ano corrente ou anterior. A situação individual da empresa depende de conferência. [Pauta informada pelo Senado em 04/12](https://www12.senado.leg.br/noticias/materias/2026/12/04/calculo-da-aliquota-da-cbs-e-emprestimos-externos-estao-na-pauta-da-cae) · [Decreto 13.194/2026](https://legis.senado.leg.br/norma/44503082/publicacao/44507090)

[EXECUTADO] Em 06/12/2026, nova execução de `python -m pytest -q` no Windows retornou 507 aprovados e quatro integrações desmarcadas. O comando `replay_quick` conferiu as três memórias anteriores e reproduziu integralmente a memória híbrida. O roteiro `tests/browser/check_quick_hybrid.py` passou no Chrome 158.0.8127.108 a 320 e 1366 px, sem JavaScript. Nas duas larguras, o JSON exportado teve conteúdo idêntico à evidência arquivada.

[CÓDIGO] O formulário envia dados por POST. A memória exportada contém inputs tipados, edição e assinaturas, natureza, elegibilidade, completude e estado de validação, preços e origens por grupo em regular, meses e origens em hybrid_history, grupos em fiscal_groups e cenários em hybrid_cases. Cada cenário conserva partilha retirada e retida, totais, contas de IBS/CBS, sensibilidades, pendências e obrigações externas. Valores decimais são serializados em texto, ausências em null. A memória identifica fontes, competência, vigência e data da consulta. O cálculo agregado tem lista de motores vazia e guia indeterminada. [Memória sintética de referência](evidencias/rapida04/hibrido.json)

| Verificação em 02/12/2026 | Entrada, comando e retorno |
|---|---|
| Software, Windows | Ambiente virtual do projeto e chave efêmera. `python -m pytest -q` retornou 507 aprovados e quatro integrações desmarcadas. `python manage.py check` e `python -m pip check` retornaram zero |
| Software, Linux | `docker compose -p quick17 build web` e `docker run --rm --network none -e DJANGO_SECRET_KEY quick17-web python -m pytest -q -p no:cacheprovider`. 507 aprovados e quatro desmarcados |
| Integração real separada | Windows com `python -m adapters.launch` e Linux com `docker compose -p quick17 up -d --wait regular`. O marcador `python -m pytest -q -m engine_integration` passou nos quatro testes em cada plataforma. A jornada rápida funciona sem esse serviço |
| Interface | `python tests/browser/check_quick_hybrid.py http://127.0.0.1:8005 scratch/quick17/windows` e equivalente na porta 8030 contra o servidor Linux. Chrome 158.0.8127.107, 320 e 1366 px, JavaScript desativado. Primeiro envio, troca para preço, exclusão, apropriações e ida e volta entre regimes. Quatro memórias JSON coincidentes. Os roteiros check_quick.py e check_groups.py também passaram nas duas larguras no servidor Windows |
| Replay atual | `python manage.py replay_quick docs/evidencias/rapida04/hibrido.json` retornou reprodução integral. O teste de adulteração de um total foi rejeitado pelo replay |
| Conferência atual das edições anteriores | O mesmo comando para rapida01/refinado.json, rapida02/advocacia.json e rapida03/empresa.json retornou “Memória histórica conferida com a implementação atual” nas três |
| Produtores históricos | Exportações por `git archive` de c3c58fb, 24aaa08 e 1598271 em scratch/quick17. Dentro de cada árvore, `python manage.py replay_quick` com a respectiva memória retornou reprodução integral pelo código da edição |
| Ocorrências | Uma asserção de teste usava precisão decimal diferente na subtração esperada. A correção compara a obrigação final ao centavo e mantém a igualdade analítica entre ordenações. Uma repetição sem DJANGO_SECRET_KEY parou ao iniciar o Django. Com chave efêmera, as duas suítes terminaram com sucesso |

[EXECUTADO] Os ensaios verificam software, interface e compatibilidade com casos anteriores. [DOCUMENTADO] Permanecem pendentes a conferência das guias e demonstrativos oficiais de março/2027, a revisão profissional de elegibilidade, bases, atividade e créditos, e nova consulta dos atos aplicáveis à CBS. Publicação depende de autorização e revisão fiscal.

## Arquivos e continuidade

| Área | Criados | Alterados |
|---|---|---|
| Premissas e cálculo | parameters/quick_assumptions_04.json, parameters/data/regular-quick-2027-01.json, simulation/quick_hybrid.py | parameters/quick.py, simulation/quick.py |
| Formulário e resultados | web/hybrid_form.py, web/templates/web/hybrid_results.html | web/quick.py, web/templates/web/quick.html, web/management/commands/replay_quick.py |
| Evidências | tests/test_quick_hybrid.py, tests/browser/check_quick_hybrid.py, docs/evidencias/rapida04/hibrido.json | — |
| Documentação | docs/QUICK_CALCULATOR_04.md | README.md, ROADMAP, DECISIONS, PRODUCT_SPEC, WEB_EXPERIENCE, ASSUMPTIONS, TAX_PARAMETERS, TAX_SOURCES, TEST_SCENARIOS e KNOWN_LIMITATIONS em docs |

[DECISÃO] A próxima expansão proposta é uma primeira jornada rápida do Lucro Presumido, condicionada a autorização específica. O trabalho do Prompt 17 permanece na árvore local de main, sobre 1598271, sem commit, push ou publicação.
