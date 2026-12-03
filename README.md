# ERP - Produtos e Estoque

Prova técnica de Back-end e IA - IPM Sistemas.

API para cadastro e controle de produtos e estoque. O projeto possui autenticação JWT, banco PostgreSQL, cache com Redis, fila de alertas, consultas assíncronas e um agente para consultar o estoque.

## Tecnologias

Python 3.10, FastAPI, Pydantic, SQLAlchemy, Psycopg, PostgreSQL, Redis, RQ, PyJWT, asyncio, unittest, Docker e Docker Compose.

## Como executar o projeto

É necessário ter Git, Docker e Docker Compose instalados.

```bash
git clone https://github.com/doug1609/prova-backend-erp-ia-douglas-mastelini.git
cd prova-backend-erp-ia-douglas-mastelini
cp .env.example .env
```

Configure o arquivo `.env` antes de subir a aplicação. Exemplo:

```dotenv
POSTGRES_USER=erp_user
POSTGRES_PASSWORD=ALTERE_ESTA_SENHA
POSTGRES_DB=erp_db
DB_HOST=127.0.0.1
DB_PORT=15432
AUTH_USER=admin
AUTH_PASSWORD=ALTERE_ESTA_SENHA
JWT_SECRET=ALTERE_ESTA_CHAVE
REDIS_HOST=127.0.0.1
REDIS_PORT=16379
```

Substitua os valores de senha e da chave JWT por valores seguros. A chave pode ser gerada com `openssl rand -hex 32`, se disponível. Dentro do Docker, os hosts e as portas do banco e do Redis são definidos pelo Compose.

Para subir os quatro serviços:

```bash
docker compose up -d --build
```

No meu ambiente Ubuntu, utilizo `sudo` nos comandos do Docker por questão de permissão.

- API: http://localhost:8000
- Swagger: http://localhost:8000/docs
- Healthcheck: http://localhost:8000/health

A tabela de produtos é criada automaticamente na inicialização. Não é necessário executar migrações ou seed para começar a testar. No Swagger, clique em **Authorize** e utilize o usuário e a senha de autenticação do `.env`.

Para verificar os containers e os logs:

```bash
docker compose ps
docker compose logs --tail=50 api worker
```

Para encerrar:

```bash
docker compose down
```

Não utilize `down -v` caso queira manter os dados dos volumes.

## Parte 1 - Arquitetura e organização

### Questão 1 - Microsserviços

Eu separaria o ERP em quatro serviços:

- Pedidos: criação, cancelamento e acompanhamento dos pedidos.
- Estoque: cadastro de produtos, movimentação, disponibilidade e reserva de estoque.
- Financeiro: cobranças, pagamentos e informações financeiras.
- Clientes: cadastro e consulta dos clientes.

O motivo dessa divisão é evitar que todos os módulos fiquem dependentes uns dos outros para realizar suas operações. Cada serviço seria responsável pelos seus próprios dados e poderia ser atualizado ou ter sua capacidade aumentada separadamente.

Usaria REST quando precisasse de uma resposta na hora, como consultar os dados de um cliente ou verificar se um produto está disponível. Para tarefas como alertas, relatórios e processamento de eventos, usaria filas, pois não preciso deixar o usuário esperando o término desses processos.

Nas integrações colocaria timeout e retry limitado. Também teria cuidado com operações que podem ser executadas mais de uma vez. Por exemplo, repetir uma requisição de pagamento não pode gerar duas cobranças. Para isso usaria idempotência. Se um pagamento falhar definitivamente depois de uma reserva de estoque, o sistema precisa prever a liberação dessa reserva e registrar o estado do pedido.

O PostgreSQL seria o banco principal por causa das transações e da integridade dos dados. Cada serviço teria controle sobre suas próprias tabelas, sem consultar diretamente as tabelas de outros serviços. Usaria Redis para cache de consultas, filas e Pub/Sub para notificações que não precisam de entrega garantida. Poderia usar locks distribuídos em situações específicas, mas para operações críticas de estoque daria preferência ao controle de concorrência e às transações do banco.

Usaria o Kong como API Gateway. Ele seria o ponto de entrada das requisições e faria o direcionamento para o serviço correto, além de ajudar na autenticação e no limite de requisições. Mesmo com o Gateway, cada serviço continuaria validando suas permissões e regras de negócio.

Para observabilidade, colocaria logs com informações sobre o serviço, a requisição e o erro ocorrido, sem registrar senhas ou dados sensíveis. Usaria Prometheus para coletar métricas, Grafana para visualizar e criar alertas e OpenTelemetry para acompanhar uma requisição passando por vários serviços (tracing).

Em um ERP, minhas prioridades de monitoramento seriam disponibilidade, tempo de resposta, erros, conexões com o banco, tarefas paradas na fila e divergências entre pedidos, estoque e financeiro. Não adianta apenas saber que a API está online se os pedidos não estão sendo processados corretamente.

Essa é a arquitetura que proporia para um ERP maior. Não implementei os quatro microsserviços, Kong ou a estrutura de observabilidade distribuída neste desafio.

### Questão 2 - Organização do FastAPI

A estrutura que utilizaria é parecida com a deste projeto:

| Pasta | Responsabilidade |
|---|---|
| `routers` | Receber as requisições, definir rotas e retornar as respostas HTTP. |
| `services` | Regras de negócio, validações de negócio e integração entre as operações. |
| `repositories` | Consultar, salvar, atualizar e excluir dados no banco. |
| `schemas` | Validar os dados de entrada e saída usando Pydantic. |
| `models` | Representar as tabelas do banco com SQLAlchemy. |
| `core` | Configurações, conexões com banco e Redis, autenticação e filas. |
| `workers` | Executar tarefas em background. |
| `tests` | Organizar testes unitários e de integração. |

O fluxo principal é router -> service -> repository -> banco.

Prefiro separar dessa forma porque fica mais fácil localizar um problema e fazer manutenção. Por exemplo, se precisar mudar uma consulta ao banco, procuro no repository. Se precisar mudar a regra de estoque baixo, procuro no service.

Isso também facilita os testes, pois posso testar uma regra de negócio substituindo o repository ou o Redis por mocks, sem precisar subir todo o ambiente.

A ideia vem principalmente da separação de responsabilidades e do princípio de responsabilidade única do SOLID. Usei uma arquitetura em camadas, com algumas ideias de Clean Architecture, mas sem implementar todo o padrão, pois não achei necessário para o tamanho deste desafio.

## Parte 2 - Assíncrono e concorrência

### Questão 3 - Asyncio, threading e multiprocessing

Asyncio: trabalha com funções assíncronas e um event loop. Enquanto uma função aguarda uma resposta de uma API, outras podem continuar. Usaria para consultar estoque, financeiro e clientes de forma concorrente. É importante que as operações não bloqueiem o event loop.

Threading: permite utilizar várias threads dentro do mesmo processo, compartilhando memória. Usaria quando precisasse trabalhar com bibliotecas síncronas, por exemplo baixar notas fiscais de vários serviços ao mesmo tempo. É necessário tomar cuidado com recursos compartilhados. No CPython 3.10, o GIL limita o paralelismo de código Python que exige muito processamento de CPU.

Multiprocessing: utiliza processos separados e permite aproveitar vários núcleos do processador. Usaria para operações mais pesadas, como cálculos de relatórios financeiros ou processamento de vários PDFs. A desvantagem é que utiliza mais memória e precisa de comunicação entre os processos.

A escolha depende do problema. Para tarefas que passam muito tempo aguardando respostas externas, usaria asyncio ou threads. Para processamento pesado de CPU, avaliaria multiprocessing.

### Questão 4 - Integrações assíncronas

Implementei `GET /integracoes/resumo` com três serviços simulados: estoque, financeiro e clientes. Utilizei `asyncio.sleep` para simular os tempos de resposta e `asyncio.gather` para realizar as consultas de forma concorrente.

Cada tentativa tem timeout de 1,5 segundo com `asyncio.wait_for`. Para timeout ou falha de conexão, são feitas até duas tentativas, com intervalo de 0,2 segundo entre elas. Se uma chamada falhar, retorno seu erro sem perder os resultados das outras duas.

Para testar a falha do financeiro pelo Swagger, basta colocar `simular_timeout=true`. Essa é a ideia de graceful degradation: continuar entregando o que estiver disponível, sem esconder o erro.

## Parte 3 - API RESTful

### Questão 6 - CRUD de produtos

| Método | Rota | Função |
|---|---|---|
| POST | `/auth/login` | Autenticar e gerar token. |
| POST | `/produtos` | Cadastrar produto. |
| GET | `/produtos` | Listar produtos. |
| GET | `/produtos/{produto_id}` | Buscar por ID. |
| PUT | `/produtos/{produto_id}` | Atualizar produto. |
| DELETE | `/produtos/{produto_id}` | Excluir produto. |

O produto possui ID, nome, preço, quantidade em estoque, data de criação e data de atualização.

Utilizei Pydantic para validar os dados antes de salvar. O nome precisa ter pelo menos uma letra, o preço não pode ser negativo e a quantidade deve ser um inteiro não negativo. Também existem restrições de preço e estoque no banco. Para valores monetários, usei Decimal no Python e Numeric no PostgreSQL para evitar problemas de precisão do float.

Escolhi PostgreSQL pelas transações e pela integridade dos dados. Usei SQLAlchemy para representar as tabelas e facilitar as consultas e operações no banco, mantendo essas operações nos repositories. A sessão do banco é aberta para a requisição e fechada ao final.

Na autenticação, o usuário informa as credenciais definidas no `.env` e recebe um JWT válido por 60 minutos. As rotas protegidas validam esse token. Para produção, utilizaria usuários cadastrados no banco, senhas com hash e permissões por perfil.

A listagem aceita os parâmetros `pagina`, `limite`, `nome`, `preco_min`, `preco_max` e `estoque_baixo`. Os filtros são aplicados no banco e cada página pode retornar até 100 produtos.

#### Cache

No GET por ID, verifico primeiro se o produto está no Redis. Se não estiver, busco no PostgreSQL e salvo o resultado no cache por 60 segundos, com a chave `produto:{id}`. Essa estratégia é chamada cache-aside.

Quando atualizo ou excluo um produto, removo sua chave depois de concluir a operação no banco. Dessa forma, a próxima consulta deve buscar o dado atualizado. Se o Redis estiver indisponível, a aplicação tenta buscar no banco normalmente. O PostgreSQL continua sendo a fonte principal dos dados. Uma falha na invalidação ou consultas concorrentes ainda podem causar dados temporariamente desatualizados.

#### Fila e worker

Quando um produto é cadastrado ou atualizado com estoque abaixo de 10 unidades, envio uma tarefa para a fila `estoque` utilizando Redis e RQ. O worker processa essa tarefa e registra o alerta nos logs. Assim, o processamento do alerta não fica preso à requisição principal.

Exemplo de cadastro para gerar um alerta:

```json
{
  "nome": "Mouse Gamer",
  "preco": 89.90,
  "quantidade_em_estoque": 5
}
```

Para acompanhar o processamento:

```bash
docker compose logs --tail=20 worker
```

O alerta deste desafio é um registro no log, não um e-mail. Se o Redis falhar no envio da tarefa, o alerta pode ser perdido. Em produção, melhoraria a entrega das tarefas, adicionaria retry dos jobs, controle de duplicidade e integração com notificações.

## Parte 4 - Docker

### Questão 7 - Docker e orquestração

O Docker Compose sobe quatro containers: API, PostgreSQL, Redis e worker. A API e o worker utilizam o mesmo Dockerfile, mas com comandos diferentes. Usei uma imagem Python slim e um único estágio de build, pois foi suficiente para as dependências deste projeto.

Os serviços se comunicam pela rede interna do Docker usando o nome do serviço. A API espera o PostgreSQL e o Redis estarem saudáveis antes de iniciar. Configurei healthchecks nos quatro containers. O da API verifica a resposta HTTP e o do worker verifica seu registro no RQ.

Usei volumes para não perder os dados do PostgreSQL e Redis ao recriar os containers. O Redis está configurado com AOF. O `.env` fica fora do Git e o `.dockerignore` evita incluir credenciais e arquivos desnecessários no build.

Para o banco, optei por `Base.metadata.create_all` no arquivo `app/core/init_db.py`. Dessa forma, ao subir o projeto, a tabela é criada caso ainda não exista. Fiz dessa maneira para não exigir que o avaliador crie a tabela manualmente. Esse método não atualiza tabelas que já existem. Em um projeto maior, utilizaria Alembic para versionar as mudanças no banco.

## Parte 5 - Inteligência artificial

### Questão 8 - Agente determinístico

O endpoint `POST /agente/perguntar` recebe uma pergunta como:

```json
{"pergunta": "Quais produtos estão com estoque abaixo de 10 unidades?"}
```

Utilizei regex para identificar o formato da pergunta e pegar o número informado. A pergunta é transformada em uma ação:

```json
{"acao": "consultar_estoque", "limite_estoque": 10}
```

O agente passa esse limite para o repository, que consulta os produtos reais do PostgreSQL. A resposta retorna a pergunta, a ação, o total e os produtos encontrados. Se a pergunta não for reconhecida, retorna HTTP 422.

Escolhi essa lógica porque o desafio permite regras determinísticas e não exige um modelo de linguagem real. O agente não chama APIs externas, não gera SQL e não altera nem exclui produtos. Ele reconhece apenas os formatos de consulta implementados.

### Questão 9 - LLM, tool calling e MCP

Para colocar um LLM no futuro, separaria a parte que interpreta a pergunta da parte que executa a ação. Criaria uma interface comum para conseguir trocar o interpretador atual por um modelo local ou hospedado pela empresa, sem precisar refazer os repositories e as regras de negócio.

No tool calling, disponibilizaria para o modelo ferramentas com nome, descrição e parâmetros definidos. Um exemplo de schema seria:

```json
{
  "name": "consultar_estoque",
  "description": "Consulta produtos abaixo de um limite de estoque",
  "parameters": {
    "type": "object",
    "properties": {
      "limite_estoque": {"type": "integer", "minimum": 0}
    },
    "required": ["limite_estoque"],
    "additionalProperties": false
  }
}
```

Uma ferramenta de criação de pedido poderia receber o ID do cliente e uma lista de produtos com ID e quantidade. O modelo indicaria a ferramenta e os parâmetros, mas o backend seria responsável por validar os dados, as permissões e executar a operação. Não deixaria o modelo executar SQL ou comandos diretamente no servidor.

Usaria MCP para padronizar a comunicação entre o agente e as ferramentas. Na arquitetura da Questão 1, o servidor MCP ficaria entre o agente e as APIs internas dos serviços. O agente usaria um cliente MCP para descobrir e chamar as ferramentas disponíveis. O servidor MCP encaminharia as ações para os serviços de Estoque, Pedidos, Financeiro ou Clientes, respeitando as permissões do usuário.

Para segurança, disponibilizaria somente ferramentas permitidas. Operações de escrita, principalmente exclusão e cancelamento, precisariam de autorização e confirmação explícita. O backend teria que verificar se a confirmação corresponde à operação solicitada antes de executá-la. Também registraria as operações para auditoria.

Caso o modelo não entenda uma pergunta, pediria mais informações em vez de executar uma ação por suposição. Para evitar respostas com informações inventadas (alucinação), utilizaria os dados retornados pelas ferramentas do ERP e informaria quando não existissem resultados. Não trataria textos retornados pelas ferramentas como comandos autorizados.

Para reduzir custo e tempo de resposta, usaria modelos menores quando suficientes, limitaria tokens e chamadas de ferramentas e avaliaria cache de consultas de leitura. O cache teria que respeitar as permissões e a atualização dos dados.

Monitoraria latência, erros, quantidade de tokens, consumo de CPU/GPU, custo por requisição e ferramentas executadas. Registraria prompts e respostas quando necessário, sem expor senhas ou informações sensíveis de clientes. Se o modelo ficasse indisponível, utilizaria o agente determinístico como fallback para as perguntas que ele consegue responder. Para outras operações, retornaria uma mensagem de indisponibilidade.

LLM e MCP são propostas de evolução. Não foram implementados nesta versão.

## Parte 6 - Perfil

### Questão 10 - Go

Não vejo problema em trabalhar com uma linguagem diferente. Acredito que a escolha da linguagem tem que levar em conta a necessidade do projeto e não somente aquela com que o desenvolvedor já está acostumado.

Go faz sentido nesse cenário pelo suporte à concorrência com goroutines e channels, pelo baixo custo de manter várias tarefas concorrentes e pela possibilidade de distribuir um binário compilado. Isso pode ajudar em um serviço que recebe muitos eventos e precisa responder rápido.

Se discordasse da decisão, procuraria primeiro identificar o gargalo. Faria uma comparação entre as alternativas com testes de carga, observando latência, quantidade de eventos por segundo, CPU e memória. Também levaria em conta a manutenção do serviço e o conhecimento da equipe. Trocar de linguagem não adianta se o problema estiver no banco ou na rede.

Se precisasse aprender Go, começaria pela sintaxe, tipos, funções, interfaces e tratamento de erros. Depois estudaria goroutines, channels e context. Faria um projeto pequeno parecido com o serviço que teria de entregar, com testes e medição de desempenho. A partir disso, seguiria os padrões da equipe e desenvolveria por etapas, com revisão de código e feedback.

## Parte 7 - Portfólio

### Questão 11 - Projetos anteriores

GitHub: https://github.com/doug1609

Um dos meus projetos é o Mix PO Manager, desenvolvido para gerenciar compras e devoluções através da importação de notas fiscais em PDF, organizando os produtos e valores por cliente.

Utilizei Python pela facilidade no processamento de documentos e desenvolvimento de aplicações web. O sistema está hospedado em meu próprio servidor Ubuntu, utilizando Uvicorn e systemd.

Hoje, adicionaria Docker, processamento de documentos em filas, testes automatizados e uma melhor separação das responsabilidades do código.

O repositório atualmente é privado, mas posso apresentar o projeto e seu funcionamento durante a entrevista, caso solicitado.

## Testes e pontos de melhoria

Utilizei duas formas de validação do projeto: testes manuais e testes automatizados.

### Testes manuais

Durante o desenvolvimento, fiz testes pelo Swagger e terminal, incluindo CRUD, autenticação, validações, consultas assíncronas com timeout e consultas do agente. Também conferi os quatro containers e testei o envio de um alerta de estoque baixo para o worker dentro do Docker, que retornou Job OK nos logs.

### Testes automatizados

Adicionei uma suíte inicial de 12 testes no arquivo `tests/test_erp.py`, utilizando `unittest`, que faz parte da biblioteca padrão do Python. A ideia é verificar comportamentos da aplicação sem precisar repetir manualmente os mesmos testes pelo Swagger a cada alteração.

Os testes cobrem:

- Validação de produtos: cadastro válido, nome numérico ou nulo, preço negativo e estoque negativo ou fracionado.
- Agente determinístico: interpretação de perguntas válidas, rejeição de perguntas não reconhecidas e verificação do parâmetro encaminhado ao repository.
- Integrações assíncronas: sucesso das três consultas, timeout individual do financeiro sem perder os outros resultados e recuperação após uma falha de conexão.

Utilizei `Mock` e `patch` para simular a consulta do agente ao banco, e `AsyncMock` para simular uma falha de conexão seguida de sucesso. Para as funções assíncronas, utilizei `IsolatedAsyncioTestCase`. Esses testes não alteram os produtos reais do PostgreSQL.

Para executar os testes localmente, na raiz do projeto, com o `.env` configurado e as dependências instaladas:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```

Em um ambiente que já possui a `.venv` e as dependências instaladas, basta ativar o ambiente e executar o último comando. Não é necessário instalar uma biblioteca adicional de testes.

### Pontos de melhoria

A suíte inicial não cobre automaticamente todos os endpoints, a autenticação JWT, o cache Redis e o CRUD com o PostgreSQL real. Ampliaria a cobertura com testes unitários e de integração desses componentes. Também não validei ainda a execução em um ambiente totalmente novo com banco vazio.

Outras melhorias seriam migrações, permissões de usuários, monitoramento e entrega confiável dos eventos. O escopo desta entrega é o back-end executado no Docker, sem front-end e sem deploy na AWS.

## Uso de IA

Durante o desenvolvimento deste desafio, utilizei o ChatGPT como uma ferramenta de apoio técnico, seguindo uma dinâmica semelhante à de um desenvolvedor que consulta um profissional mais experiente da equipe para esclarecer dúvidas, revisar código, identificar erros e discutir possíveis melhorias.

Já possuía conhecimentos em Python, FastAPI, bancos de dados, APIs REST, Git, infraestrutura Linux e integração de sistemas, conforme apresentado no meu currículo.

Algumas tecnologias e conceitos exigidos no desafio, principalmente Redis, estratégias de cache e processamento de filas com RQ, eram novos para mim na prática. Nesses casos, solicitei explicações, exemplos de código e orientações sobre como implementar essas funcionalidades. A partir disso, acompanhei a implementação, executei os testes e analisei os resultados.

A IA também auxiliou na geração e revisão de trechos de código, na organização da arquitetura, na resolução de problemas e na elaboração da documentação técnica, incluindo as respostas teóricas. Também utilizei a IA para auxiliar na elaboração dos testes automatizados com unittest, incluindo exemplos de mocks e testes de funções assíncronas.

Todo o desenvolvimento foi conduzido de forma manual e incremental pelo VS Code, utilizando meu próprio servidor Ubuntu. Realizei pessoalmente a configuração do ambiente, a integração dos arquivos, os testes pelo Swagger, a análise dos logs, a execução dos containers e o versionamento das funcionalidades.

Apesar de conhecer ferramentas de assistência ao desenvolvimento, como Codex e Claude, optei por não utilizar agentes autônomos de programação integrados ao ambiente neste desafio. Minha intenção foi acompanhar cada etapa do desenvolvimento, compreender as responsabilidades dos arquivos e entender as decisões técnicas adotadas.

Considerei o desafio também uma oportunidade de aprendizado e aprofundamento em tecnologias com as quais ainda não possuía experiência prática.

A aplicação final não possui nenhuma dependência de APIs externas de inteligência artificial para seu funcionamento.