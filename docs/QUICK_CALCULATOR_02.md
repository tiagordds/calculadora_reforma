# Calculadora rápida dos cinco anexos

## Abertura em 01/12/2026

[DECISÃO] O Prompt 15 autoriza ampliar a jornada de março/2027 em um único envio. Git inicial limpo em main, HEAD e origin/main em c3c58fb, precedido de 1183992 e ee52103. Dependências: quadros da Resolução CGSN 196, LC 123, regras previdenciárias, catálogos fixados e núcleo decimal da fase anterior.

[DECISÃO] Plano: conferir as partilhas e exceções, versionar parâmetros e premissas, integrar II e IV e o subtotal federal da sexta faixa, depois exercitar refinamentos, replay e regressão. Riscos: confundir RBT12 com receita do ano civil, atribuir um anexo sem confirmação e tratar CPP desconhecida como zero. Aceite: confrontar cálculos com aritmética independente, testar os dois tamanhos de tela sem JavaScript e relatar separadamente cobertura, compatibilidade e pendências fiscais.

## Cobertura e dados mínimos

[CÓDIGO] Uma média mensal ou um total anual, regime tradicional, competência, anexo ou atividade específica e aceite bastam para o primeiro resultado. O valor anual é usado para estimar a média e a janela histórica. A pessoa pode substituir meses isolados, informar doze receitas reais, alterar o anexo e informar a receita efetiva de março no mesmo formulário. Cada mês conserva a origem. A opção efetiva pelo regime e a elegibilidade dependem de conferência.

| Março/2027 | Faixas 1 a 5, RBT12 até R$ 3,6 milhões | Faixa 6, acima de R$ 3,6 milhões até R$ 4,8 milhões |
|---|---|---|
| I · comércio | DAS de revenda ordinária com ICMS | IRPJ, CSLL, CBS e CPP |
| II · indústria | DAS de venda ordinária de produção própria com ICMS e IPI | IRPJ, CSLL, CBS, CPP e IPI |
| III · serviços | DAS com ISS, inclusive aplicação do teto previsto na tabela | IRPJ, CSLL, CBS e CPP |
| IV · serviços | DAS com ISS e teto próprio. Previdência patronal externa | IRPJ, CSLL e CBS. Previdência patronal externa |
| V · serviços | DAS com ISS | IRPJ, CSLL, CBS e CPP |

[HIPÓTESE] A coluna das faixas 1 a 5 pressupõe receita homogênea, doméstica, por competência e integralmente sujeita ao tratamento ordinário. Na faixa 6, a tabela acima enumera as parcelas calculadas no DAS. Nos serviços sujeitos ao Fator R, o histórico empresarial e a folha de fevereiro/2026 a janeiro/2027 determinam o ramo III/V. A escolha direta do anexo dispensa reclassificação. Indústria e advocacia são hipóteses informadas pelo gestor. O tipo genérico “serviços” exige a identificação da prestação. Implantação, retenções, regimes especiais, exportações, revenda com substituição e atividades mistas exigem análise própria.

## Tabelas, transição e fontes

[OFICIAL] Consulta em 01/12/2026. A LC 123, arts. 3º, 13, 13-A e 18 e respectivos anexos, fundamenta as bases empresariais, segregação, tributação do produto industrializado pelo contribuinte e serviços do § 5º-C, inclusive advocacia. A Res. CGSN 140, com alterações das Resoluções 190 e 196, disciplina a janela deslocada, tributação no período, vigência e repartição. O quadro de 2027–28 já discrimina CBS e IBS. A LC 238/2026 trata do MEI, excluído desta jornada. [LC 123 consolidada](https://www.planalto.gov.br/ccivil_03/leis/lcp/lcp123.htm) · [Resolução CGSN 140](https://normas.receita.fazenda.gov.br/sijut2consulta/link.action?idAto=92278) · [Publicação do Ministério da Fazenda sobre a Resolução 196](https://www.gov.br/fazenda/pt-br/assuntos/noticias/2026/novembro/comite-gestor-do-simples-nacional-publica-novas-regras-para-o-simples-nacional-e-para-a-transicao-da-reforma-tributaria)

[OFICIAL][EXECUTADO] O HTML do DOU devolveu HTTP 502 nesta consulta. Foram usados os quadros de 2027–28 da publicação de 24/11/2026, seção 1, páginas 39–42, preservados em scratch/services01. Get-FileHash sobre os PDFs retornou para a p. 40 (II e III) SHA-256 1dc26404ba81688659c8727d9cee936ad1c19ba2c06dc8f98b2bfdebac726c4b e para a p. 41 (IV) 1b6d201a082b4a0973c9ae67c3b11769f240fa5c5ac85e8a11c9850e471d2cc6. Os hashes das pp. 39 e 42 coincidiram com o registro do C09. [Página 40](https://pesquisa.in.gov.br/imprensa/servlet/INPDFViewer?jornal=515&pagina=40&data=24/11/2026&captchafield=firstAccess) · [Página 41](https://pesquisa.in.gov.br/imprensa/servlet/INPDFViewer?jornal=515&pagina=41&data=24/11/2026&captchafield=firstAccess) · [Evidência das demais páginas](SIMPLES_MIXED_01.md)

[CÓDIGO] As novas edições separam regras legais e premissas de uso. O carregador verifica os SHA-256 com normalização de fins de linha. A tela limita o PA a março/2027. No II, a primeira até a quinta faixa atribuem 7,50% da partilha ao IPI. A calculadora estima a receita agregada sob incidência ordinária. A classificação de um produto, o IPI na importação e o direito a tratamentos específicos exigem análise separada. No IV, o ISS da quinta faixa tem teto efetivo de 5%. Sobre a parcela remanescente, o quadro distribui 31,33% para IRPJ, 32% para CSLL, 36,27% para CBS e 0,40% para IBS. [Catálogo completo com faixas, deduções e partilhas](../parameters/data/sn-quick-2027-02.json) · [Premissas da edição](../parameters/quick_assumptions_02.json)

## Limites e parcela federal

[OFICIAL] A RBT12 escolhe a faixa. Para a permanência, examina-se a receita do ano-calendário, com limite nacional de R$ 4,8 milhões no mercado interno. Em 2026 o sublimite de R$ 3,6 milhões abrangia ICMS e ISS em todos os estados e DF. Em 2027 o sublimite alcança também o IBS. Para a empresa já estabelecida, o excesso de até 20% em regra produz efeitos a partir do ano seguinte. Acima de 20%, os efeitos em regra começam no mês seguinte à ultrapassagem. No ano de abertura há proporcionalização por meses de atividade e possível retroatividade ao início. A margem de 20% define efeitos temporais e não amplia as faixas da tabela. [Sublimite de 2026](https://www8.receita.fazenda.gov.br/SIMPLESNACIONAL/noticias/noticiacompleta.aspx?id=0603496D-44CE-4997-B59F-D4693AC35165) · [Regras para 2027](https://www8.receita.fazenda.gov.br/SIMPLESNACIONAL/noticias/noticiacompleta.aspx?id=E595D010-1E04-4C3B-95D9-185FC58594B5) · [LC 123, arts. 3º e 20](https://www.planalto.gov.br/ccivil_03/leis/lcp/lcp123.htm)

[CÓDIGO] Para março, a janela histórica omite janeiro/2026 e fevereiro/2027. Os totais parciais por ano incluem os meses disponíveis e a receita de março, com origens registradas. Uma soma conhecida acima do sublimite suspende a estimativa integral, mesmo quando a RBT12 ainda está na quarta faixa. O gestor também pode informar impedimento vigente ou situação incerta no refinamento. Quando há impedimento declarado, o subtotal federal aparece como DAS sob essa condição e as obrigações externas ficam em aberto. Quando os efeitos são incertos, o mesmo subtotal fica identificado apenas como parcela federal. Se a RBT12 ou o acumulado disponível ultrapassa R$ 4,8 milhões, esta edição pede conferência do recorte. A tela não determina a data de exclusão.

[DECISÃO] As linhas da sexta faixa repartem a parcela federal. As notas dos quadros preveem fórmulas próprias para ICMS/ISS e IBS com parâmetros da quinta faixa, e os arts. 21–24 disciplinam a receita excedente. A RBT12 sozinha não resolve a aplicação dessas fórmulas, a parcela da receita atingida ou a apuração externa. Para automatizar o restante, obter ano anterior completo, acumulado até fevereiro e março, mês de abertura e de ultrapassagem, separação de receitas e situação vigente do estabelecimento. Qualificar limites proporcionais, momento dos efeitos, ISS máximo e incidência local com exemplos do PGDAS-D.

## Previdência e exemplos reproduzíveis

[OFICIAL] A CPP do IV segue o regime previdenciário aplicável à empresa. No recorte exclusivamente do IV, com folha ordinária integral, a contribuição básica incide separadamente sobre empregados/avulsos e contribuintes individuais. O RAT alcança empregados e avulsos. O exemplo oficial ilustra a diferença entre as bases com RAT de 2%. O enquadramento do estabelecimento, o ajuste previdenciário, atividade concomitante, substituição por receita, construção civil e adicionais podem mudar a apuração. [Lei 8.212, art. 22](https://www.planalto.gov.br/ccivil_03/leis/l8212compilado.htm) · [IN RFB 2.110, arts. 170–171](https://normas.receita.fazenda.gov.br/sijut2consulta/link.action?idAto=126687) · [Exemplos da Receita Federal](https://www.gov.br/receitafederal/pt-br/assuntos/orientacao-tributaria/cobrancas-e-intimacoes/contribuicao-previdenciaria-anexo-iv-do-simples-nacional)

[CÓDIGO] Confirme o tratamento ordinário e informe as duas bases tributáveis de março. Campo em branco deixa a parcela pendente. Uma base declarada zero gera zero nessa parcela. O RAT pode ser estimado para um estabelecimento, com fator de ajuste igual a 1 e grau informado de 1%, 2% ou 3%. Sem essas condições, as parcelas básicas conhecidas continuam disponíveis. FGTS, descontos dos segurados, encargos trabalhistas, compensações e guia final ficam fora do total abrangido. A projeção exibida repete somente o DAS, sob as condições da edição.

| Exemplo sintético | Conta independente | Resultado de março |
|---|---|---|
| Indústria, média mensal de R$ 100 mil | (1.200.000 × 11,2% − 22.500) ÷ 12 | DAS de R$ 9.325,00. IPI de R$ 699,38 na partilha. Projeção de DAS de R$ 111.900,00 |
| Advocacia, mesma média, folha desconhecida | (1.200.000 × 14% − 39.780) ÷ 12 | DAS de R$ 10.685,00. CPP e RAT pendentes |
| Mesmo IV com bases ordinárias de R$ 10 mil de empregados e R$ 3 mil de individuais, RAT de 2% e fator 1 | 10.685 + 2.000 + 600 + 200 | R$ 13.485,00 calculados no recorte, carga de 13,485%. A efetiva do DAS é 10,685% |
| Mesmo IV, base de empregados zero e pró-labore tributável de R$ 3 mil | 10.685 + 600 | R$ 11.285,00 calculados. Deixar a base de empregados em branco mantém CPP sobre empregados e RAT em aberto |
| Indústria, total anual de R$ 4,2 milhões e receita efetiva de março de R$ 100 mil | 100.000 × (4.200.000 × 29,9% − 720.000) ÷ 4.200.000 | Parcela federal de R$ 12.757,14. Situação de ICMS e IBS em aberto |

## Contrato para a próxima fatia mista

[DECISÃO] A edição atual mantém uma receita mensal homogênea. A extensão proposta acrescenta uma lista opcional de grupos com identificador estável, tratamento, anexo ou regra de Fator R, receita mensal e origem. Manter competência, histórico empresarial, base da alíquota e folha em um único registro da empresa. Exemplo de fragmento de entrada futura com quantias decimais em reais:

```json
{"groups":[{"id":"g1","treatment":"ordinary","annex":"II","revenue":"60000.00","origin":"informada"},{"id":"g2","treatment":"ordinary","annex":"IV","revenue":"40000.00","origin":"informada"}]}
```

[DECISÃO] Na próxima edição, adaptar a receita simples a um grupo implícito. Validar identificadores únicos, conciliar soma com o total declarado e manter valores desconhecidos distintos de zero. Determinar a faixa uma vez por base empresarial, aplicar o anexo e tratamento à receita de cada grupo e usar a consolidação analítica por tributo de simulation/mixed.py antes dos centavos. Calcular obrigações da folha uma única vez, qualificando o rateio previdenciário para atividades concomitantes. Registrar origem, grupo e pendências na memória. Testar equivalência de um grupo com esta edição, equivalência do C09, invariância à ordem, grupo parcial e dupla contagem. O C09 atual fixa duas atividades e circunstâncias locais. Sua jornada detalhada permanece disponível. [Implementação de referência](../simulation/mixed.py) · [C09](SIMPLES_MIXED_01.md)

## Verificação interna e reprodução

[EXECUTADO] Campanha de 01/12/2026, entradas sintéticas, chave de desenvolvimento efêmera, ambiente Windows da raiz e Linux no Docker Desktop 28.5.1. A suíte padrão usa referências racionais independentes das funções de produção. A conferência das duas implementações aritméticas é evidência de software. A homologação fiscal requer confronto com demonstrativos oficiais e revisão profissional.

| Verificação | Comando ou entrada | Retorno |
|---|---|---|
| Software Windows | `python -m pip check`, `python manage.py check`, `python -m pytest -q` | Dependências íntegras, zero problemas de sistema, 471 aprovados, 4 integrações selecionadas à parte |
| Compatibilidade Linux | `docker compose -p quick15 build web` e `docker run --rm --network none -e DJANGO_SECRET_KEY quick15-web python -m pytest -q -p no:cacheprovider` | 471 aprovados, 4 integrações selecionadas à parte |
| Integração real | Lançador privado do README no Windows e `docker compose -p quick15 up -d --wait regular` no Linux, seguidos de `python -m pytest -q -m engine_integration` no ambiente correspondente | 4 aprovados em cada plataforma, inclusive resposta parcial e exigência de certificado. O cálculo rápido funciona sem o motor |
| Interface | `python tests/browser/check_quick.py http://127.0.0.1:8005 scratch/quick15/windows`, repetido com servidor Linux na porta 8026 | Chrome 158.0.8127.37, JavaScript desligado, 320 e 1366 px. Primeiro envio, navegação por teclado, receita real, Fator R, troca para indústria, CPP em advocacia e faixa 6. Sem rolagem horizontal |
| Replay | `python manage.py replay_quick docs/evidencias/rapida02/advocacia.json` e `python manage.py replay_quick docs/evidencias/rapida01/refinado.json` | A nova memória reproduz a entrada do navegador. Na antiga, o comando confere a assinatura de origem de c3c58fb e recalcula com o código atual, comparando entradas, estados, contas e parâmetros. Para executar exatamente o produtor anterior, usar c3c58fb em cópia separada |
| Git | `git diff --check` e `git status -sb` | Diferenças locais em main, revisão base c3c58fb. Entrega sem commit, push ou publicação |

[EXECUTADO] No início da campanha o daemon Docker estava parado. Após iniciar o Docker Desktop, as compilações e os testes terminaram. Na repetição final do navegador contra um contêiner novo, a primeira navegação recebeu ERR_EMPTY_RESPONSE durante a inicialização. Após esperar HTTP 200 na raiz, as duas larguras passaram novamente. A consulta HTML ao DOU teve a falha registrada acima. O ensaio de interface é automatizado, sem pesquisa com usuários. A memória de advocacia contém o histórico refinado do roteiro, inclusive RBT12 de R$ 1,18 milhão. [Memória sintética](evidencias/rapida02/advocacia.json) · [Testes de fronteira e partilha](../tests/test_quick.py) · [Roteiro do navegador](../tests/browser/check_quick.py)

## Arquivos da entrega

| Área | Criados | Alterados |
|---|---|---|
| Cálculo e catálogos | tax/quick.py, parameters/data/sn-quick-2027-02.json, parameters/quick_assumptions_02.json | simulation/quick.py, parameters/quick.py |
| Jornada e replay | docs/evidencias/rapida02/advocacia.json | web/quick.py, web/templates/web/quick.html, web/templates/web/home.html, web/management/commands/replay_quick.py |
| Verificação | — | tests/test_quick.py, tests/browser/check_quick.py, .dockerignore |
| Documentação | docs/QUICK_CALCULATOR_02.md | README.md, docs/ROADMAP.md, docs/DECISIONS.md, docs/PRODUCT_SPEC.md, docs/WEB_EXPERIENCE.md, docs/ASSUMPTIONS.md, docs/TAX_PARAMETERS.md, docs/TEST_SCENARIOS.md, docs/KNOWN_LIMITATIONS.md |
