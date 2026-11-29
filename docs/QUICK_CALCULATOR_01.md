# Calculadora rápida e refinamento progressivo

## Abertura · 28/11/2026

[DECISÃO] O Prompt 14 autoriza a jornada local de estimativa agregada de DAS bruto. A prioridade passa a ser começar por poucos dados e refinar a mesma simulação. A autorização abrange o Simples tradicional ordinário de março/2027 nos anexos I, III e V, faixas 1 a 5. A publicação e os novos regimes dependem de decisões próprias.

[EXECUTADO] Antes da implementação, `git status --short --branch` mostrou apenas `## main...origin/main`. `git log -5` começou por `1183992a6f4165663baa9ab2826ee411db4625d7`, `ee52103` e `98fe96b`.

[DECISÃO] Plano e dependências. Conferir os quadros oficiais e o alcance do cálculo nacional por receita ordinária, usar os catálogos fixados do C09 e C08, conectar histórico e folha ao núcleo existente, entregar o formulário Django e conferir navegador, replays e regressão. O C01 detalhado qualifica uma revenda específica na faixa 4, o C08 qualifica software sob encomenda no estabelecimento em Florianópolis e o C09 segrega essas duas atividades do mesmo CNPJ.

[DECISÃO] Riscos e aceite. Uma atividade genérica não determina anexo ou direito ao ISS/ICMS no DAS. A média pode alterar a faixa e o Fator R. Exigir aceite do recorte, distinguir lacunas de zeros, confrontar fronteiras com contas independentes e preservar os recortes detalhados. Concluir quando o gestor obtiver o DAS em um envio e conseguir substituir a média e refinar a folha no mesmo formulário, em desktop e celular, sem Java ou JavaScript, com memória reproduzível. Relatar software, compatibilidade e pendências fiscais separadamente.

## Como usar

[CÓDIGO] Na página inicial, escolha **Iniciar simulação rápida**. O gestor informa um valor em reais e escolhe média mensal ou total anual. Confere o regime e a competência já visíveis, escolhe o anexo ou a descrição da atividade e aceita as condições exibidas. O primeiro envio calcula o DAS quando os dados bastam. A opção “Não sei informar” deixa o anexo em aberto e orienta o próximo passo. A simulação dispensa cadastro, documentos fiscais, endereço, motor Java e JavaScript. [Formulário](../web/quick.py) · [Tela](../web/templates/web/quick.html)

[CÓDIGO] No resultado, a pessoa pode corrigir o anexo, informar a receita efetiva da competência ou substituir um ou mais meses do histórico. A folha aparece quando o serviço depende do Fator R. O mesmo formulário devolve os valores anteriores, inclusive em erros de entrada. A área de detalhamento explica os perfis da papelaria, do software e do CNPJ misto. Os links específicos de revenda e software abrem um formulário separado por escolha do usuário e indicam as condições locais que ainda precisam ser conferidas.

## Matriz da jornada rápida

| Regime | Anexo e faixa | Competência | Saída |
|---|---|---|---|
| Simples tradicional | I, III e V, faixas 1 a 5, até R$ 3,6 milhões de histórico | Março/2027 | DAS bruto de receita ordinária homogênea, alíquota, partilha e projeção simplificada sob condições constantes |
| Simples tradicional | Serviço declarado sujeito ao Fator R, inclusive software sob encomenda no estabelecimento | Março/2027 | Cenários condicionais III e V quando ambos são possíveis. A folha completa define o ramo. Se a parcela conhecida já atingir o limiar, só o III é possível sob a hipótese adotada |
| Simples tradicional | II, IV, faixa 6, empresa nova, tratamentos especiais ou receitas mistas | — | Fora do recorte rápido. O C09 detalhado tem segregação própria para seu par de atividades |
| Simples Híbrido | Sem recorte generalista habilitado | — | Opção futura no formulário rápido. As comparações detalhadas de março/2027 continuam acessíveis |
| Lucro Presumido e Lucro Real | Sem recorte habilitado | — | Opções futuras |
| Qualquer regime | Qualquer faixa | Outra competência | A seleção retorna o mês qualificado e mantém os dados no formulário |

## Fundamento e alcance da generalização

[OFICIAL] A LC 123/2006, art. 18, §§ 1º a 4º, vincula a alíquota efetiva à receita histórica, à nominal e à dedução da faixa aplicável. A incidência mensal depende da receita segregada. Os §§ 5º-D, 5º-M e 24 a 26 sustentam o teste da folha nas atividades abrangidas. A Res. CGSN 140/2018, arts. 21, 22, 25, 26 e 45-A, com as alterações aplicáveis em 2027, disciplina a janela, as hipóteses de zero e os centavos. Consulta em 28/11/2026. [LC 123 consolidada](https://www.planalto.gov.br/ccivil_03/leis/lcp/lcp123.htm) · [Resolução CGSN 140](https://normas.receita.fazenda.gov.br/sijut2consulta/link.action?idAto=92278) · [Alterações para 2027](https://www.gov.br/fazenda/pt-br/assuntos/noticias/2026/agosto/cgsn-atualiza-regras-do-simples-nacional-para-adequacao-a-reforma-tributaria-do-consumo)

[OFICIAL][EXECUTADO] Para as tabelas, a revisão utilizada é a publicada pela Res. CGSN 196, DOU de 24/11/2026, seção 1, pp. 39, 40 e 42, quadros de 2027–28. Em 28/11, o endereço HTML do DOU devolveu HTTP 502 na consulta externa. Conferimos as cópias oficiais preservadas. `Get-FileHash scratch/services01/p39.pdf,scratch/services01/p40.pdf,scratch/services01/p42.pdf` retornou os três SHA-256 já registrados no C09. Conferimos as faixas e a partilha nos quadros das mesmas páginas, incluindo o teto de ISS do Anexo III. [Registro dos hashes e fontes](SIMPLES_MIXED_01.md) · [Publicação da Receita Federal](https://www.gov.br/receitafederal/pt-br/assuntos/noticias/2026/novembro/comite-gestor-do-simples-nacional-publica-novas-regras-para-o-simples-nacional-e-para-a-transicao-da-reforma-tributaria/)

[DECISÃO] Sob a hipótese de uma única receita ordinária no mercado interno, com ICMS ou ISS integral no DAS conforme o anexo, a fórmula federal pode ser aplicada ao faturamento sem identificar o produto nem o município. A localização volta a ser relevante para determinar retenções, benefícios, local de incidência ou tributo devido fora do DAS. A memória usa do catálogo C01/C09 apenas os parâmetros nacionais aplicáveis à conta comercial. A opção em vigor, os anos civis completos, o eventual sublimite proporcional e o tratamento local integram o aceite condicional. A soma conhecida por ano pode contradizer o aceite e bloquear a estimativa. [Sublimite de 2026](https://www8.receita.fazenda.gov.br/SIMPLESNACIONAL/noticias/noticiacompleta.aspx?id=0603496D-44CE-4997-B59F-D4693AC35165) · [Sublimite e transição de 2027](https://www8.receita.fazenda.gov.br/SIMPLESNACIONAL/noticias/noticiacompleta.aspx?id=E595D010-1E04-4C3B-95D9-185FC58594B5)

## Premissas, valores ausentes e memória

[HIPÓTESE] Para empresa no 14º mês ou posterior, março/2027 usa fevereiro/2026 a janeiro/2027. A média aceita pode estimar cada mês sem receita informada e a própria competência. O valor anual é repartido em centavos pelos doze meses, com o restante nos meses iniciais. Ao corrigir um mês, os demais continuam com sua origem original. A soma pode, portanto, mudar. Doze valores reais substituem integralmente a estimativa. Sem média ou série completa, o histórico permanece em aberto. [Premissas da edição](../parameters/quick_assumptions.json) · [Construção da série](../simulation/history.py)

[CÓDIGO] A folha recebe quatro totais empresariais da mesma janela. Separar salários elegíveis, pró-labore, CPP e FGTS efetivamente pagos ou recolhidos. Excluir lucros e aluguéis. Zero é um valor declarado. Um campo em branco deixa o total em aberto. Com ambos os totais positivos, o núcleo compara a folha com 28% da receita histórica antes de arredondar. Com folha zero, aplica o fator legal de 1%. Com folha positiva e receita histórica zero, aplica 28%. Para a alíquota, a base substituta de R$ 1,00 conserva a RBT12 original zero. Os anexos informados diretamente dispensam folha para a estimativa condicional. [Regras do fator e teto de ISS](../tax/services.py)

[CÓDIGO] O cálculo usa a faixa, a nominal, a dedução e a repartição das edições fixadas `sn-03-02`, `sn-retail-2027-01` e `sn-services-01`, conforme o ramo. A função de DAS mantém divisão decimal com 34 dígitos e arredondamento de metade para cima. Exibe o resíduo entre soma das parcelas arredondadas e DAS global. A projeção multiplica o DAS mensal exibido por doze somente sob condições constantes e fica aberta se a receita repetida ultrapassar o sublimite. [Coordenação](../simulation/quick.py) · [Núcleo monetário](../tax/traditional.py)

[CÓDIGO] O contrato `quick-01.1` guarda o cenário normalizado em `inputs`, com regime, competência, receita, histórico e folha. Valores monetários são decimais serializados como texto e ausências são `null`. A memória identifica origens por campo e mês, aceite e revisão das hipóteses, fontes e vigência oficiais, base derivada da alíquota, ramos, repartições, valores analíticos e hashes. O POST usa CSRF, rejeita dados na URL e retorna `no-store` e `noindex`. O usuário pode copiar o JSON para armazenamento próprio. O comando abaixo recebe um arquivo local e confronta toda a memória com novo cálculo. [Comando](../web/management/commands/replay_quick.py) · [Memória sintética do navegador](evidencias/rapida01/refinado.json)

```sh
python manage.py replay_quick docs/evidencias/rapida01/refinado.json
```

[DECISÃO] Para ampliar o contrato, a próxima edição poderá acrescentar grupos opcionais em `inputs` para compras, créditos por tributo e estágio, custos e margens. Cada grupo precisa de titular, origem, unidade e competência. O comparador precisará também de convenção econômica e perímetro comum. A edição atual rejeita campos extras e não pede esses valores.

## Exemplos sintéticos de março/2027

| Dados e refinamento | Conta independente | Resultado mensal |
|---|---|---:|
| Média R$ 100 mil, Anexo I, 12 meses estimados | (1.200.000 × 10,70% − 22.500) ÷ 1.200.000 = 8,825%. Março de R$ 100 mil | R$ 8.825,00 |
| Mesmo cenário, substituir fevereiro/2026 por R$ 80 mil | Histórico cai para R$ 1.180.000. Março × (1.180.000 × 10,70% − 22.500) ÷ 1.180.000 | R$ 8.793,22 |
| Serviço sujeito ao fator, histórico R$ 1,2 milhão, março R$ 100 mil, folha desconhecida | III: (192.000 − 35.640) ÷ 1.200.000 = 13,03%. V: (246.000 − 17.100) ÷ 1.200.000 = 19,075% | III R$ 13.030,00 ou V R$ 19.075,00 |
| Mesmo serviço, FS12 R$ 336.000,00 ou R$ 335.999,99 | A igualdade atinge 28%. Um centavo abaixo escolhe V | R$ 13.030,00 ou R$ 19.075,00, respectivamente |
| Exemplo exportado, histórico corrigido para R$ 1,18 milhão, folha de R$ 330.400 | 330.400 ÷ 1.180.000 = 28%. III na faixa 4, março de R$ 100 mil | R$ 12.979,66 |
| III na quinta faixa, histórico R$ 3,6 milhões e março de R$ 300 mil | (3.600.000 × 21% − 125.640) ÷ 12 = 52.530. ISS limitado a R$ 15.000 e CBS de 23,20% do restante | R$ 52.530,00 |

[EXECUTADO] No primeiro exemplo, a projeção simplificada é R$ 105.900,00. No arquivo exportado, é R$ 155.755,92. Na ausência da receita de março e de uma média, uma série real completa ainda permite exibir a alíquota sem atribuir valor ao DAS. Os testes de fronteira usam referências de nominal/dedução transcritas e frações de inteiros, independentes da aritmética da aplicação. [Testes de referência](../tests/test_quick.py)

## Verificações de 28/11/2026

[EXECUTADO] A campanha usou dados sintéticos, CPython 3.14.10, Django 5.2.19, pytest 9.2.0 e chave efêmera conforme o README. Linux foi executado no Docker Desktop 28.5.1 da estação Windows. Chrome 158.0.8127.37 foi executado no Windows contra os dois servidores.

| Dimensão | Comando e entrada | Retorno |
|---|---|---|
| Software Windows | `python -m pip check`, `python manage.py check`, `python -m pytest -q` | Dependências íntegras, zero problemas do Django, 419 testes aprovados, quatro integrações reais desmarcadas |
| Software Linux sem JVM e sem rede | `docker compose -p quick14 build web`, depois `docker run --rm --network none -e DJANGO_SECRET_KEY quick14-web python -m pytest -q -p no:cacheprovider` | 419 testes aprovados, quatro integrações reais desmarcadas |
| Motor real, campanha separada | `docker compose -p quick14 up -d --wait regular` e `docker compose -p quick14 run --rm --no-deps web python -m pytest -q -m engine_integration -p no:cacheprovider` | Quatro aprovados, incluindo C03 contra a captura anterior e C15 parcial |
| Motor real no Windows | Lançador privado do README, seguido de `python -m pytest -q -m engine_integration --record-engine scratch/quick14/engine` | Quatro aprovados após o canário C03. Motor e servidor temporários encerrados ao final |
| Navegador sem JavaScript e sem serviço fiscal | `python tests/browser/check_quick.py http://127.0.0.1:8024 scratch/quick14/windows`. Repetido contra o serviço web isolado do Compose na porta 8025 | Saída 0 nos dois servidores a 320 e 1366 px. Entrada por teclado, primeiro envio, substituição de fevereiro, dois ramos do fator e folha na igualdade, foco no resultado e ausência de rolagem horizontal. As quatro exportações coincidiram byte a byte |
| Regressão da navegação documental | `python tests/browser/check_pen.py --origin http://127.0.0.1:8024 --state offline --output scratch/quick14/pen` | Saída 0. Retorno 503 esperado para o item com motor desligado, nas duas larguras |
| Replay rápido | `python manage.py replay_quick docs/evidencias/rapida01/refinado.json` | Saída 0. O teste de regressão também reproduz o arquivo e rejeita adulteração do resultado em uma memória de teste |
| Replays históricos | `python manage.py replay_traditional docs/evidencias/05/c01.json`, comandos `replay_services`, `replay_service_comparison`, `replay_mixed` e `replay_mixed_comparison` em todos os JSON das respectivas pastas, `replay_comparison` em zero/middle/high das fases 04 e 05 | 18 memórias reproduzidas na árvore atual. Também reproduzidos o C01 da 03 e os três casos da 04 nos checkouts locais das revisões de emissão |

[EXECUTADO] Na primeira execução da suíte, o teste de CSRF enviou multipart e obteve 415 antes da verificação de token. Corrigido o formato do teste para envio de formulário URL-encoded, o servidor retornou 403 sem token e a regressão passou nos dois ambientes. O daemon Docker estava desligado na primeira sondagem. Após `docker desktop start`, build e testes concluíram.

## Inventário de arquivos

[CÓDIGO] Inventário da entrega local na branch `main`, sobre `1183992`. A árvore contém dez arquivos novos e dezesseis modificados.

| Área | Novos | Modificados |
|---|---|---|
| Coordenação, premissas e replay | `simulation/quick.py`, `parameters/quick.py`, `parameters/quick_assumptions.json`, `web/management/commands/replay_quick.py` | — |
| Entrada Django e interface | `web/quick.py`, `web/templates/web/quick.html` | `config/urls.py`, `web/middleware.py`, `web/templates/web/home.html`, `web/static/web/site.css` |
| Verificação | `tests/test_quick.py`, `tests/browser/check_quick.py`, `docs/evidencias/rapida01/refinado.json` | `.dockerignore` para incluir a memória no ensaio Linux, `tests/test_home.py`, `tests/browser/check_pen.py`, `tests/performance/measure_local.py` para atualizar a entrada pela home |
| Documentação | `docs/QUICK_CALCULATOR_01.md` | `README.md` e, em `docs/`, `ROADMAP.md`, `DECISIONS.md`, `PRODUCT_SPEC.md`, `WEB_EXPERIENCE.md`, `ASSUMPTIONS.md`, `TEST_SCENARIOS.md` e `KNOWN_LIMITATIONS.md` |

[EXECUTADO] `git diff --check` retornou 0. A conferência de links locais da documentação e espaços finais nos 26 arquivos terminou com saída 0. O histórico, as tabelas legais anteriores e as memórias arquivadas de C01, C08 e C09 foram preservados. Nenhum arquivo foi preparado para commit.

## Pendências e próxima fatia

[DOCUMENTADO] O aceite é de software para estimativa interna. A competência futura requer conferência independente no PGDAS-D, conciliação da composição e dos centavos, revisão profissional da vigência e do tratamento de cada receita. O ensaio de interface usou larguras de celular e desktop em navegador real. Falta observar gestores e profissionais em uso e verificar aparelhos físicos.

[DECISÃO] Recomenda-se, na próxima fatia, refinar o histórico empresarial e as receitas segregadas para quem tem mais de um tratamento, começando pela segregação comércio/serviço já exercitada em C09. Antes de habilitar cada combinação, definir referência independente, regras de elegibilidade e condições locais. Expansão, homologação e publicação têm autorizações próprias.
