<div align="center">

<h1>Sistema de Gerenciamento de Academia</h1>

<p><strong>API REST para gerenciamento de alunos, planos, instrutores, treinos e matrículas</strong></p>

<p>
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.10 ou superior">
  <img src="https://img.shields.io/badge/Django-5.2%2B-092E20?style=flat-square&logo=django&logoColor=white" alt="Django 5.2 ou superior, inferior a 6.0">
  <img src="https://img.shields.io/badge/Django%20REST%20Framework-3.18-A30000?style=flat-square&logo=django&logoColor=white" alt="Django REST Framework 3.18">
  <img src="https://img.shields.io/badge/MySQL-8.0-4479A1?style=flat-square&logo=mysql&logoColor=white" alt="MySQL 8.0">
  <img src="https://img.shields.io/badge/testes-102%20m%C3%A9todos%20identificados-informational?style=flat-square" alt="102 métodos de teste identificados; execução pendente de validação neste ambiente">
</p>

<p>
  <a href="#instalação-e-execução">Instalação</a> ·
  <a href="#endpoints">Endpoints</a> ·
  <a href="#exemplos-de-requisição-e-resposta">Exemplos</a> ·
  <a href="#coleção-postman">Coleção Postman</a> ·
  <a href="#testes-automatizados">Testes</a>
</p>

</div>

<br>

A API gerencia alunos, planos, instrutores e treinos de uma academia. Ela valida os dados recebidos, mantém os relacionamentos entre os recursos, oferece operações CRUD, filtros, busca, ordenação e paginação. Também controla a ativação e a desativação de matrículas e disponibiliza um resumo com a quantidade de alunos, a distribuição por plano e a receita mensal dos alunos ativos.

O projeto utiliza Django e Django REST Framework. Os CRUDs são implementados com `ModelViewSet` e `DefaultRouter`; a rota de indicadores utiliza `@api_view`. O banco configurado em `config/settings.py` é MySQL, executado localmente por meio do Docker Compose.

<div align="center">

<h3>Projeto Final de Back-end · Grupo 04</h3>

<table>
  <tr>
    <td align="center" width="120"><strong>Alana</strong></td>
    <td align="center" width="120"><strong>Myriam</strong></td>
    <td align="center" width="120"><strong>Ian</strong></td>
    <td align="center" width="120"><strong>Jonathan</strong></td>
    <td align="center" width="120"><strong>Isabel</strong></td>
  </tr>
</table>

</div>

---

## Sumário

1. [Descrição do problema](#descrição-do-problema);
2. [Objetivo do sistema](#objetivo-do-sistema);
3. [Tecnologias](#tecnologias);
4. [Banco de dados e conexão](#banco-de-dados-e-conexão);
5. [Estrutura de pastas](#estrutura-de-pastas);
6. [Instalação e execução](#instalação-e-execução);
7. [Modelo de dados e diagrama ER](#modelo-de-dados);
8. [Endpoints](#endpoints);
9. [Filtros, busca, ordenação e paginação](#filtros-busca-ordenação-e-paginação);
10. [Exemplos de requisição e resposta](#exemplos-de-requisição-e-resposta);
11. [Validações](#validações);
12. [Regras de negócio](#regras-de-negócio);
13. [Decisões de projeto](#decisões-de-projeto);
14. [Erros HTTP](#erros-http);
15. [Painel administrativo](#painel-administrativo);
16. [Coleção Postman](#coleção-postman);
17. [Testes automatizados](#testes-automatizados);
18. [Limitações e próximos passos](#limitações-e-próximos-passos);
19. [Segurança](#segurança).

---

## Descrição do problema

Academias costumam controlar matrículas em planilhas ou cadernos, o que gera cadastros duplicados, CPFs inválidos, valores de mensalidade inconsistentes e dificuldade para saber quantos alunos estão ativos. Sem uma fonte única de dados, também é difícil consultar rapidamente a distribuição dos alunos por plano e a receita mensal prevista.

## Objetivo do sistema

Oferecer uma API REST que centralize o gerenciamento dos principais registros da academia. A API:

- cadastra e gerencia alunos, planos, instrutores e treinos;
- valida os dados na entrada, incluindo CPF, idade, valores e relacionamentos;
- permite consultar, filtrar, buscar, ordenar e paginar os recursos;
- controla a ativação e a desativação de matrículas, seguindo regras de negócio;
- disponibiliza um resumo com os principais indicadores da academia.

## Tecnologias

| Tecnologia | Versão / configuração |
|---|---|
| Python | 3.10 ou superior (recomenda-se manter a mesma versão em toda a equipe) |
| Django | `>=5.2,<6.0` conforme `requirements.txt` |
| Django REST Framework | `3.18.3` |
| MySQL | `8.0` (imagem utilizada pelo Docker Compose) |
| Docker Compose | Para iniciar o serviço MySQL |
| DBeaver | Cliente opcional para visualizar o banco e as relações |

> A versão exata do Python utilizada pelo grupo deve ser confirmada e padronizada. O projeto não fixa a versão do Python em `requirements.txt`.

## Banco de dados e conexão

O projeto utiliza MySQL 8.0. O serviço é iniciado pelo Docker Compose e pode ser visualizado por um cliente como o DBeaver. A imagem abaixo é a evidência atualmente disponibilizada no repositório. **Atenção:** ela mostra a estrutura antiga da tabela `alunos_aluno`, na qual `plano` aparece como `varchar(10)`, e não comprova a estrutura atual com as tabelas `alunos_plano`, `alunos_instrutor` e `alunos_treino`. Após executar as migrações atuais, a equipe deve atualizar essa evidência e capturar o diagrama ER no DBeaver:

![Conexão com MySQL pelo DBeaver](docs/conexao_dbeaver2.jpeg)

Para os comandos de inicialização, acesso ao cliente MySQL e configuração do DBeaver, consulte [Instalação e execução](#instalação-e-execução).

## Estrutura de pastas

```text
projeto-academia-django/
├── alunos/
│   ├── migrations/             # Migrações do banco de dados
│   ├── admin.py                # Configuração do painel administrativo
│   ├── models.py               # Plano, Instrutor, Aluno e Treino
│   ├── serializers.py          # Serialização e validação dos dados
│   ├── views.py                # ViewSets, filtros, ações e resumo
│   ├── urls.py                 # Rotas da API
│   └── tests.py                # Testes automatizados existentes
├── colecao/
│   └── academia-api.postman_collection.json
├── config/
│   ├── settings.py             # Configurações Django e conexão MySQL
│   └── urls.py                 # Rotas principais
├── docs/
│   └── conexao_dbeaver.png     # Evidência da conexão pelo DBeaver
├── .env.example                # Modelo de variáveis de ambiente
├── docker-compose.yml          # Serviço MySQL 8.0
├── iniciar_projeto.ps1         # Inicialização auxiliar no Windows
├── manage.py
├── requirements.txt
└── README.md
```

## Instalação e execução

### Pré-requisitos

- Git;
- Python 3.10 ou superior e `pip`;
- Docker Desktop com Docker Compose;
- DBeaver, Postman ou Insomnia (opcionais).

### 1. Clonar o repositório

```bash
git clone https://github.com/myriamnasc/projeto-academia-django.git
cd projeto-academia-django
```

### 2. Criar e ativar o ambiente virtual

**Windows (PowerShell):**

```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
```

Se a ativação for bloqueada pela política de execução:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

**Linux/macOS:**

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Instalar as dependências

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

O pacote `mysqlclient` é necessário para a conexão com MySQL. Em alguns sistemas, sua instalação pode exigir bibliotecas de desenvolvimento do MySQL e ferramentas de compilação.

### 4. Configurar as variáveis de ambiente

Crie o arquivo `.env` a partir do modelo:

**Windows:**

```powershell
Copy-Item .env.example .env
```

**Linux/macOS:**

```bash
cp .env.example .env
```

Edite o `.env` e configure valores locais. Exemplo:

```dotenv
DJANGO_SECRET_KEY=gere-uma-chave-secreta
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=127.0.0.1,localhost

MYSQL_ROOT_PASSWORD=senha_root_local
MYSQL_DATABASE=desafio_db
MYSQL_USER=desafio_user
MYSQL_PASSWORD=senha_usuario_local
MYSQL_PORT=3306

DB_NAME=desafio_db
DB_USER=desafio_user
DB_PASSWORD=senha_usuario_local
DB_HOST=127.0.0.1
DB_PORT=3306
```

`MYSQL_*` é utilizado pelo Docker Compose para criar o banco e o usuário. `DB_*` é utilizado pelo Django para se conectar ao banco. O nome, usuário e senha devem corresponder entre os dois grupos. `DB_HOST=127.0.0.1` é adequado quando Django roda no computador e o MySQL está publicado pelo Docker.

O arquivo `config/settings.py` chama `load_dotenv(BASE_DIR / ".env")`, portanto o Django carrega o `.env` automaticamente. O comentário existente em `.env.example` que afirma o contrário está desatualizado.

Gere uma chave secreta com:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Copie o resultado para `DJANGO_SECRET_KEY`. Não compartilhe o `.env` nem envie senhas ou chaves reais ao GitHub. Em produção, defina `DJANGO_DEBUG=False` e uma chave secreta própria.

### 5. Iniciar o MySQL pelo Docker

O `docker-compose.yml` define somente o serviço `db`, baseado em `mysql:8.0`:

```bash
docker compose up -d db
docker compose ps
docker compose logs -f db
```

Aguarde o serviço ficar saudável antes de executar as migrações. O Compose utiliza o volume nomeado `mysql_data` para persistir os dados.

Comandos úteis:

```bash
docker compose stop db       # Para o banco

docker compose start db      # Inicia novamente

docker compose down          # Remove contêiner e rede, preservando o volume

docker compose down -v       # Remove também o volume e APAGA os dados
```

**Atenção:** `docker compose down -v` apaga os dados persistidos do MySQL. Use somente quando desejar recriar o banco do zero.

Para acessar o cliente MySQL dentro do contêiner:

```bash
docker compose exec db mysql -u root -p
```

Após informar a senha root, consulte o banco:

```sql
USE desafio_db;
SHOW TABLES;
DESCRIBE alunos_aluno;
```

### 6. Conectar ao MySQL pelo DBeaver (opcional)

Crie uma conexão MySQL com os valores configurados no `.env`:

| Campo | Valor de exemplo |
|---|---|
| Host | `127.0.0.1` |
| Porta | `3306` ou o valor de `MYSQL_PORT` |
| Database | `desafio_db` |
| Usuário | `desafio_user` |
| Senha | valor de `MYSQL_PASSWORD` |

Se a porta 3306 estiver ocupada, altere `MYSQL_PORT` e `DB_PORT` para a mesma porta disponível.

### 7. Aplicar as migrações e iniciar a API

Com o ambiente virtual ativo e o MySQL em execução:

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

`createsuperuser` é opcional e cria o usuário de acesso ao painel administrativo.

| Endereço | Conteúdo |
|---|---|
| `http://127.0.0.1:8000/` | Redireciona para a API navegável |
| `http://127.0.0.1:8000/api/` | Raiz da API navegável |
| `http://127.0.0.1:8000/api/alunos/` | Alunos |
| `http://127.0.0.1:8000/api/planos/` | Planos |
| `http://127.0.0.1:8000/api/instrutores/` | Instrutores |
| `http://127.0.0.1:8000/api/treinos/` | Treinos |
| `http://127.0.0.1:8000/api/alunos/resumo/` | Indicadores da academia |
| `http://127.0.0.1:8000/admin/` | Painel administrativo |

### Inicialização automática no Windows

O script `iniciar_projeto.ps1` automatiza a preparação do ambiente Python, a instalação das dependências, as migrações e a inicialização do servidor. O MySQL ainda precisa estar disponível antes da execução.

```powershell
powershell -ExecutionPolicy Bypass -File .\iniciar_projeto.ps1
```

Parâmetros opcionais documentados no script: `-Porta 8080` e `-SemNavegador`. O superusuário é criado separadamente com `python manage.py createsuperuser`.

### API navegável

O Django REST Framework disponibiliza uma interface HTML para consultar e testar os endpoints pelo navegador. Os formulários apresentados dependem do método HTTP permitido para cada rota.

## Modelo de dados

O banco possui quatro entidades principais: `Plano`, `Instrutor`, `Aluno` e `Treino`.

### Diagrama entidade-relacionamento (ER)

```mermaid
erDiagram
    PLANO ||--o{ ALUNO : "possui"
    ALUNO ||--o{ TREINO : "realiza"
    INSTRUTOR ||--o{ TREINO : "orienta"

    PLANO {
        bigint id PK
        varchar nome UK
        smallint duracao_meses
        decimal valor_mensal
        boolean ativo
    }
    ALUNO {
        bigint id PK
        varchar nome
        varchar cpf UK
        date data_nascimento
        int plano_id FK
        decimal valor_mensalidade
        boolean ativo
        datetime data_matricula
    }
    INSTRUTOR {
        bigint id PK
        varchar nome
        varchar cref UK
        varchar especialidade
        boolean ativo
    }
    TREINO {
        bigint id PK
        int aluno_id FK
        int instrutor_id FK
        varchar nome
        varchar objetivo
        varchar dias_semana
        datetime criado_em
    }
```

### Tabela `Plano` (`alunos_plano`)

| Campo | Tipo Django | Obrigatório | Regra / descrição |
|---|---|---:|---|
| `id` | BigAutoField | Automático | Chave primária. |
| `nome` | CharField(50) | Sim | Único; mínimo de 3 caracteres pela API. |
| `duracao_meses` | PositiveSmallIntegerField | Sim | Mínimo de 1 mês. |
| `valor_mensal` | DecimalField(8,2) | Sim | Maior que zero. |
| `ativo` | BooleanField | Não | Padrão `true`. |

### Tabela `Instrutor` (`alunos_instrutor`)

| Campo | Tipo Django | Obrigatório | Regra / descrição |
|---|---|---:|---|
| `id` | BigAutoField | Automático | Chave primária. |
| `nome` | CharField(100) | Sim | Mínimo de 3 caracteres pela API. |
| `cref` | CharField(20) | Sim | Único; normalizado para maiúsculas. |
| `especialidade` | CharField(100) | Sim | Especialidade do instrutor. |
| `ativo` | BooleanField | Não | Padrão `true`. |

### Tabela `Aluno` (`alunos_aluno`)

| Campo | Tipo Django | Obrigatório | Regra / descrição |
|---|---|---:|---|
| `id` | BigAutoField | Automático | Chave primária. |
| `nome` | CharField(100) | Sim | Mínimo de 3 caracteres pela API. |
| `cpf` | CharField(11) | Sim | Único; API aceita 11 dígitos ou `000.000.000-00`, armazenando apenas dígitos. |
| `data_nascimento` | DateField | Sim | Formato `AAAA-MM-DD`; idade mínima de 14 anos. |
| `plano` | ForeignKey para Plano | Sim | Chave estrangeira obrigatória; `on_delete=PROTECT`. Na API recebe o ID no campo `plano`. |
| `valor_mensalidade` | DecimalField(8,2) | Não | Aceita `null`; se informado, deve ser maior que zero. |
| `ativo` | BooleanField | Não | Padrão `true`. |
| `data_matricula` | DateTimeField | Automático | Preenchido na criação (`auto_now_add`). |

### Tabela `Treino` (`alunos_treino`)

| Campo | Tipo Django | Obrigatório | Regra / descrição |
|---|---|---:|---|
| `id` | BigAutoField | Automático | Chave primária. |
| `aluno` | ForeignKey para Aluno | Sim | Chave estrangeira; `on_delete=CASCADE`. |
| `instrutor` | ForeignKey para Instrutor | Sim | Chave estrangeira; `on_delete=PROTECT`. |
| `nome` | CharField(100) | Sim | Mínimo de 3 caracteres pela API. |
| `objetivo` | CharField(200) | Sim | Objetivo do treino. |
| `dias_semana` | CharField(100) | Sim | Texto não vazio, por exemplo `segunda, quarta e sexta`. |
| `criado_em` | DateTimeField | Automático | Preenchido na criação (`auto_now_add`). |

### Resumo dos relacionamentos

| Origem | Campo | Destino | Cardinalidade | Exclusão |
|---|---|---|---|---|
| Aluno | `plano` | Plano | Muitos alunos para um plano | `PROTECT` |
| Treino | `aluno` | Aluno | Muitos treinos para um aluno | `CASCADE` |
| Treino | `instrutor` | Instrutor | Muitos treinos para um instrutor | `PROTECT` |

### Justificativa de `CASCADE` e `PROTECT`

- **`CASCADE` em `Treino.aluno`:** quando um aluno é excluído, seus treinos também são excluídos. Isso evita treinos sem o aluno ao qual pertencem.
- **`PROTECT` em `Aluno.plano`:** um plano não pode ser excluído enquanto houver alunos vinculados. Isso preserva a referência ao plano utilizado nas matrículas.
- **`PROTECT` em `Treino.instrutor`:** um instrutor não pode ser excluído enquanto houver treinos vinculados, preservando a informação de quem é responsável por eles.

Quando uma exclusão é bloqueada por `PROTECT`, o `BaseViewSet` captura `ProtectedError` e retorna `409 Conflict`, com uma mensagem e a quantidade de vínculos protegidos. Como alternativa à exclusão, planos e instrutores podem ser desativados. O serializer impede que planos inativos recebam novos alunos e que instrutores inativos recebam novos treinos.

## Endpoints

A URL base local é `http://127.0.0.1:8000`. Os quatro recursos utilizam `ModelViewSet` e são registrados no `DefaultRouter`.

### Planos — `/api/planos/`

| Método | Rota | Descrição | Sucesso |
|---|---|---|---|
| GET | `/api/planos/` | Lista planos (paginado). | 200 |
| POST | `/api/planos/` | Cadastra plano. | 201 |
| GET | `/api/planos/{id}/` | Consulta plano. | 200 |
| PUT | `/api/planos/{id}/` | Substitui os dados. | 200 |
| PATCH | `/api/planos/{id}/` | Atualiza parcialmente. | 200 |
| DELETE | `/api/planos/{id}/` | Exclui se não houver alunos vinculados. | 204 ou 409 |

### Instrutores — `/api/instrutores/`

| Método | Rota | Descrição | Sucesso |
|---|---|---|---|
| GET | `/api/instrutores/` | Lista instrutores (paginado). | 200 |
| POST | `/api/instrutores/` | Cadastra instrutor. | 201 |
| GET | `/api/instrutores/{id}/` | Consulta instrutor. | 200 |
| PUT | `/api/instrutores/{id}/` | Substitui os dados. | 200 |
| PATCH | `/api/instrutores/{id}/` | Atualiza parcialmente. | 200 |
| DELETE | `/api/instrutores/{id}/` | Exclui se não houver treinos vinculados. | 204 ou 409 |

### Treinos — `/api/treinos/`

| Método | Rota | Descrição | Sucesso |
|---|---|---|---|
| GET | `/api/treinos/` | Lista treinos (paginado). | 200 |
| POST | `/api/treinos/` | Cadastra treino com aluno e instrutor existentes. | 201 |
| GET | `/api/treinos/{id}/` | Consulta treino. | 200 |
| PUT | `/api/treinos/{id}/` | Substitui os dados. | 200 |
| PATCH | `/api/treinos/{id}/` | Atualiza parcialmente. | 200 |
| DELETE | `/api/treinos/{id}/` | Exclui treino. | 204 |

### Alunos — `/api/alunos/`

| Método | Rota | Descrição | Sucesso |
|---|---|---|---|
| GET | `/api/alunos/` | Lista alunos (paginado). | 200 |
| POST | `/api/alunos/` | Cadastra aluno. | 201 |
| GET | `/api/alunos/{id}/` | Consulta aluno. | 200 |
| PUT | `/api/alunos/{id}/` | Substitui os dados. | 200 |
| PATCH | `/api/alunos/{id}/` | Atualiza parcialmente. | 200 |
| DELETE | `/api/alunos/{id}/` | Exclui aluno e seus treinos (CASCADE). | 204 |
| POST | `/api/alunos/{id}/cancelar_matricula/` | Cancela matrícula (`ativo=false`). | 200 ou 409 |
| POST | `/api/alunos/{id}/desativar/` | Desativa matrícula (compatibilidade). | 200 ou 409 |
| POST | `/api/alunos/{id}/ativar/` | Reativa matrícula. | 200 ou 409 |
| GET | `/api/alunos/resumo/` | Retorna indicadores da academia. | 200 |

O endpoint de resumo é declarado antes do roteador para que `resumo` não seja interpretado como um identificador de aluno.

### Resumo — `GET /api/alunos/resumo/`

Retorna `total_alunos`, `alunos_ativos`, `alunos_inativos`, `alunos_por_plano` e `receita_mensal_ativos`. A receita corresponde à soma de `valor_mensalidade` dos alunos ativos; valores nulos não contribuem para a soma.

## Filtros, busca, ordenação e paginação

A paginação global do Django REST Framework utiliza 10 registros por página (`PAGE_SIZE=10`). Os filtros abaixo são implementados em `alunos/views.py`.

| Recurso | Parâmetro | Exemplo | Efeito |
|---|---|---|---|
| Alunos | `ativo` | `/api/alunos/?ativo=true` | Filtra por situação (`true`, `false`, `1`, `0`, `sim`, `nao` ou `não`). |
| Alunos | `plano` | `/api/alunos/?plano=1` | Filtra pelo ID numérico do plano. |
| Alunos | `nome` | `/api/alunos/?nome=ana` | Nome contém o texto informado. |
| Alunos | `search` | `/api/alunos/?search=ana` | Busca em nome e CPF. |
| Alunos | `ordering` | `/api/alunos/?ordering=-valor_mensalidade` | Ordena por nome, data de nascimento, mensalidade ou data de matrícula. |
| Planos | `ativo` | `/api/planos/?ativo=true` | Filtra planos ativos/inativos. |
| Planos | `search` | `/api/planos/?search=mensal` | Busca pelo nome. |
| Planos | `ordering` | `/api/planos/?ordering=valor_mensal` | Ordena por nome, duração ou valor mensal. |
| Instrutores | `ativo` | `/api/instrutores/?ativo=true` | Filtra instrutores ativos/inativos. |
| Instrutores | `search` | `/api/instrutores/?search=musculacao` | Busca em nome, CREF e especialidade. |
| Instrutores | `ordering` | `/api/instrutores/?ordering=especialidade` | Ordena por nome ou especialidade. |
| Treinos | `aluno` | `/api/treinos/?aluno=1` | Filtra pelo ID do aluno. |
| Treinos | `instrutor` | `/api/treinos/?instrutor=1` | Filtra pelo ID do instrutor. |
| Treinos | `search` | `/api/treinos/?search=forca` | Busca em nome e objetivo. |
| Treinos | `ordering` | `/api/treinos/?ordering=-criado_em` | Ordena por nome ou data de criação. |

O prefixo `-` em `ordering` indica ordem decrescente. Para listas, use `?page=2` para acessar a segunda página. Os parâmetros podem ser combinados quando aplicáveis.

Exemplo de filtro de alunos por plano:

```http
GET /api/alunos/?plano=1
```

O parâmetro `plano` recebe o ID numérico, pois agora é uma chave estrangeira, e não mais um texto como `mensal` ou `anual`. IDs não numéricos ou inexistentes retornam `400 Bad Request` na implementação atual. Valores inválidos do filtro `ativo` também retornam 400. Uma página inexistente retorna 404.

## Exemplos de requisição e resposta

Os exemplos abaixo são corpos de requisição para `POST`. Os IDs são ilustrativos e devem corresponder a registros existentes. Cadastre primeiro o plano; depois o aluno e o instrutor; por último, o treino.

### Cadastrar Plano — `POST /api/planos/`

```json
{
  "nome": "Plano Mensal",
  "duracao_meses": 1,
  "valor_mensal": "99.90",
  "ativo": true
}
```

A resposta também inclui `id` e `total_alunos` (calculado pelo sistema).

### Cadastrar Instrutor — `POST /api/instrutores/`

```json
{
  "nome": "Carlos Souza",
  "cref": "012345-G/MA",
  "especialidade": "Musculação",
  "ativo": true
}
```

A resposta também inclui `id` e `total_treinos`.

### Cadastrar Aluno — `POST /api/alunos/`

```json
{
  "nome": "João da Silva",
  "cpf": "52998224725",
  "data_nascimento": "2000-05-15",
  "plano": 1,
  "valor_mensalidade": "99.90",
  "ativo": true
}
```

O campo `plano` recebe o ID de um plano existente e ativo. `valor_mensalidade` é opcional e aceita `null`. A resposta inclui `plano_nome` e `data_matricula`.

### Cadastrar Aluno sem mensalidade — `POST /api/alunos/`

```json
{
  "nome": "Bruno Lima",
  "cpf": "11144477735",
  "data_nascimento": "2005-07-20",
  "plano": 1,
  "ativo": true
}
```

A resposta apresenta `"valor_mensalidade": null`. Alunos sem mensalidade informada não contribuem para a soma de `receita_mensal_ativos`.

### Cadastrar Treino — `POST /api/treinos/`

```json
{
  "aluno": 1,
  "instrutor": 1,
  "nome": "Treino de força A",
  "objetivo": "Fortalecimento e ganho de massa muscular",
  "dias_semana": "segunda, quarta e sexta"
}
```

Os campos `aluno` e `instrutor` recebem IDs existentes. A resposta inclui `aluno_nome`, `instrutor_nome` e `criado_em`.

### Exemplo de listagem paginada — `GET /api/alunos/`

```json
{
  "count": 1,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 1,
      "nome": "João da Silva",
      "cpf": "52998224725",
      "data_nascimento": "2000-05-15",
      "plano": 1,
      "plano_nome": "Plano Mensal",
      "valor_mensalidade": "99.90",
      "ativo": true,
      "data_matricula": "2026-12-02T00:42:33-03:00"
    }
  ]
}
```

### Exemplo de resumo — `GET /api/alunos/resumo/`

```json
{
  "total_alunos": 10,
  "alunos_ativos": 8,
  "alunos_inativos": 2,
  "alunos_por_plano": {
    "Plano Mensal": 5,
    "Plano Anual": 5
  },
  "receita_mensal_ativos": "839.20"
}
```

Os valores são ilustrativos; a resposta real depende dos registros existentes.

## Validações

As validações da API estão principalmente em `alunos/serializers.py`. Dados inválidos normalmente retornam `400 Bad Request`, com mensagens associadas aos campos.

| Recurso / campo | Validação |
|---|---|
| Plano — `nome` | Obrigatório, mínimo de 3 caracteres e único (sem diferenciar maiúsculas/minúsculas). |
| Plano — `duracao_meses` | Obrigatória e maior ou igual a 1. |
| Plano — `valor_mensal` | Obrigatório e maior que zero. |
| Instrutor — `nome` | Obrigatório e mínimo de 3 caracteres. |
| Instrutor — `cref` | Obrigatório, único e normalizado para maiúsculas. |
| Aluno — `nome` | Obrigatório e mínimo de 3 caracteres. |
| Aluno — `cpf` | Aceita 11 dígitos ou `000.000.000-00`; valida dígitos verificadores, rejeita sequências repetidas e exige unicidade. |
| Aluno — `data_nascimento` | Obrigatória, não pode estar no futuro e exige idade mínima de 14 anos. |
| Aluno — `plano` | Deve referenciar um plano existente e ativo quando for uma nova associação ou troca. |
| Aluno — `valor_mensalidade` | Opcional; aceita `null`; se informado, deve ser maior que zero e ter no máximo duas casas decimais. |
| Treino — `aluno` e `instrutor` | Devem referenciar registros existentes. |
| Treino — `instrutor` | Um instrutor inativo não pode receber novos treinos ou ser atribuído em uma troca. |
| Treino — `nome` | Obrigatório e mínimo de 3 caracteres. |
| Treino — `dias_semana` | Não pode ficar vazio. |

As chaves estrangeiras recebem IDs numéricos na API. Um ID inválido ou inexistente é tratado pelo serializer ou pelo filtro correspondente.

## Regras de negócio

- Não é possível cadastrar aluno com CPF inválido ou duplicado.
- O aluno deve ter pelo menos 14 anos.
- Um aluno precisa estar associado a um plano existente e ativo no cadastro ou na troca de plano.
- Um plano pode ser desativado, mas não excluído enquanto houver alunos vinculados.
- Um instrutor inativo não pode receber novos treinos ou ser atribuído em uma alteração.
- Um instrutor não pode ser excluído enquanto houver treinos vinculados.
- A ação `cancelar_matricula` define `ativo=false`; ela não exclui o registro.
- Não é possível cancelar ou desativar novamente um aluno que já está inativo; a API responde `409 Conflict`.
- Não é possível ativar novamente um aluno que já está ativo; a API responde `409 Conflict`.
- A exclusão de um aluno remove também os treinos associados por causa de `CASCADE`.

Exemplos de respostas de conflito das ações de matrícula:

```json
{ "detail": "A matrícula deste aluno já está cancelada (aluno inativo)." }
```

```json
{ "detail": "Este aluno já está ativo." }
```

O ciclo de vida da matrícula é:

```mermaid
stateDiagram-v2
    [*] --> Ativo: cadastro
    Ativo --> Inativo: cancelar_matricula / desativar
    Inativo --> Ativo: ativar
    Ativo --> Ativo: ativar -> 409
    Inativo --> Inativo: cancelar_matricula / desativar -> 409
```

`DELETE /api/alunos/{id}/` remove o aluno; `POST /api/alunos/{id}/cancelar_matricula/` apenas altera sua situação.

## Decisões de projeto

| Decisão | Motivo |
|---|---|
| `ModelViewSet` e `DefaultRouter` | Reutilizam operações CRUD e geram rotas padronizadas para os quatro recursos. |
| `@api_view` para `/alunos/resumo/` | Separa a consulta de indicadores das operações CRUD. |
| `ForeignKey` para Plano, Aluno e Instrutor | Garante integridade referencial entre os recursos. |
| `PROTECT` em Aluno→Plano e Treino→Instrutor | Evita apagar registros que ainda são referenciados. |
| `CASCADE` em Treino→Aluno | Remove treinos dependentes quando o aluno é excluído. |
| `valor_mensalidade` opcional | Permite cadastrar aluno mesmo quando o valor individual não foi informado. |
| CPF validado em método próprio | Permite aceitar CPF formatado ou sem pontuação e retornar mensagens em português. |
| `transaction.atomic()` no salvamento de Aluno | Trata concorrência na unicidade do CPF e evita erro interno quando há duplicidade simultânea. |
| `select_related` nas consultas relacionadas | Reduz consultas adicionais ao recuperar plano, aluno e instrutor. |
| Filtros com validação própria | Valores inválidos de filtros booleanos ou de chaves estrangeiras retornam 400 em vez de serem ignorados. |
| `BaseViewSet` | Padroniza mensagens 404 e o tratamento de exclusões bloqueadas por `PROTECT` (409). |

## Erros HTTP

| Status | Significado | Exemplo no projeto |
|---|---|---|
| `200 OK` | Requisição concluída. | Consulta, atualização ou ação de matrícula. |
| `201 Created` | Registro criado. | `POST /api/planos/`. |
| `204 No Content` | Exclusão concluída sem corpo. | `DELETE /api/treinos/{id}/`. |
| `400 Bad Request` | Dados ou parâmetros inválidos. | CPF inválido, ID de filtro não numérico ou chave estrangeira inexistente no filtro. |
| `404 Not Found` | Recurso ou página não encontrada. | `GET /api/alunos/999999/`. |
| `405 Method Not Allowed` | Método HTTP não permitido na rota. | Enviar método não suportado para um endpoint. |
| `409 Conflict` | Regra de negócio ou integridade impede a operação. | Excluir plano com alunos vinculados ou repetir uma transição de matrícula. |

Exemplo de erro de validação (`400`):

```json
{
  "cpf": ["CPF inválido. Verifique os dígitos informados."]
}
```

Exemplo de recurso inexistente (`404`):

```json
{ "detail": "Aluno não encontrado." }
```

Exemplo de exclusão protegida (`409`):

```json
{
  "detail": "Este plano possui alunos vinculados e não pode ser excluído. Transfira os alunos para outro plano ou desative o plano.",
  "vinculos": 2
}
```

Exemplo de conflito na matrícula (`409`):

```json
{ "detail": "Este aluno já está ativo." }
```

A resposta exata depende do recurso e da regra que impediu a operação.

## Painel administrativo

Os modelos do aplicativo podem ser administrados em `/admin/`. O acesso exige um superusuário, criado com `python manage.py createsuperuser`.

- As configurações de exibição, filtros e busca são definidas em `alunos/admin.py`.

## Coleção Postman

O arquivo [`colecao/academia-api.postman_collection.json`](colecao/academia-api.postman_collection.json) reúne 31 requisições. A coleção atualmente está concentrada nos endpoints de Aluno e no resumo; ela não substitui testes dos CRUDs de Plano, Instrutor e Treino.

- o CRUD com os 6 verbos HTTP;
- o cadastro apenas com os campos do enunciado, sem `valor_mensalidade`;
- filtros, filtros combinados, busca, ordenação e paginação;
- a rota de resumo e as ações `cancelar_matricula`, `desativar` e `ativar`;
- exemplos dos erros 400, 404, 405 e 409.

**Importação:**

- Postman: *Import* → selecionar o arquivo;
- Insomnia: *Import/Export* → *Import Data*;
- Thunder Client: *Collections* → *Import*.

**Variáveis da coleção:**

| Variável    | Valor inicial            | Uso                                               |
|-------------|--------------------------|---------------------------------------------------|
| `base_url`  | `http://127.0.0.1:8000`  | Endereço do servidor                              |
| `aluno_id`  | `nao-criado`             | Preenchida automaticamente com o id criado no POST |
| `cpf_teste` | gerado automaticamente   | CPF válido aleatório usado no cadastro            |
| `aluno_minimo_id` | `nao-criado`       | Id do aluno criado só com os campos do enunciado  |
| `cpf_minimo` | gerado automaticamente  | CPF válido aleatório do cadastro mínimo           |

**Execução:** com o servidor em execução, use *Run collection* no Postman ou execute pela linha de comando com o Newman:

```bash
npx newman run colecao/academia-api.postman_collection.json
```

A coleção cria dois alunos fictícios e executa todas as operações **somente sobre eles**, removendo-os ao final. Se um cadastro falhar, o id correspondente permanece `nao-criado` e nenhum registro existente é alterado ou excluído.

**Histórico informado no README anterior:** havia um registro de execução com Newman 6.2.1, 31 requisições e 55 asserções sem falhas. Esse resultado histórico não foi reproduzido nesta análise e deve ser confirmado pela equipe antes de ser tratado como resultado atual.

## Testes automatizados

Para executar a suíte automatizada com o ambiente configurado:

```bash
python manage.py test -v 2
```

Os testes estão em `alunos/tests.py`. A inspeção estática identificou 102 métodos de teste distribuídos entre testes de funções auxiliares, API de alunos, interface navegável, painel administrativo e configurações.

**Atenção:** a suíte existente ainda contém referências à estrutura antiga de `Aluno.plano`, que anteriormente era uma escolha textual (`mensal`, `trimestral`, `anual`). Na estrutura atual, `Aluno.plano` é uma chave estrangeira para o modelo `Plano`, e os testes precisam criar planos e utilizar seus IDs. Também não foram encontrados testes dedicados ao CRUD completo de Plano, Instrutor e Treino nem às regras `PROTECT` desses relacionamentos.

Na análise realizada a partir do ZIP do projeto:

- `python -m compileall -q .` foi concluído sem erros, indicando que os arquivos Python passaram pela compilação sintática;
- `python manage.py test -v 2` não pôde ser executado porque o ambiente de análise não tinha Django instalado;
- a instalação das dependências não foi possível por indisponibilidade de conexão com a internet/DNS;
- portanto, não foi possível confirmar quantos testes passam ou falham na execução real.

A quantidade de 102 representa métodos de teste identificados no código, e **não** 102 testes aprovados. Atualize esta seção após executar a suíte em um ambiente com MySQL e dependências instaladas.

## Limitações e próximos passos

### Limitações identificadas

- A API não exige autenticação; o painel administrativo exige login.
- O banco configurado atualmente é MySQL 8.0, não SQLite.
- O Docker Compose inicia somente o serviço do banco; a aplicação Django é executada separadamente com `python manage.py runserver`.
- Os testes existentes ainda não acompanham integralmente a mudança de `Aluno.plano` para chave estrangeira.
- Não foram identificados testes específicos para o CRUD de Plano, Instrutor e Treino nem para todas as exclusões protegidas.
- A coleção Postman incluída está concentrada em Alunos e no resumo.
- A pasta `docker/init` é referenciada pelo Compose, mas não aparece no ZIP analisado. Não há evidência no pacote de scripts de inicialização automática do banco nessa pasta.
- A imagem `docs/conexao_dbeaver.png` mostra uma estrutura antiga: a coluna `alunos_aluno.plano` aparece como `varchar(10)`. Ela deve ser substituída por uma captura feita após as migrações atuais, que devem apresentar a chave estrangeira para `alunos_plano` e as tabelas de Instrutor e Treino.
- O comentário em `.env.example` sobre não carregar `.env` automaticamente diverge de `config/settings.py`, que chama `load_dotenv()`.

### Próximas melhorias

- [ ] Atualizar os testes para a estrutura atual com chave estrangeira de Plano.
- [ ] Criar testes de CRUD para Plano, Instrutor e Treino.
- [ ] Testar filtros por plano, aluno e instrutor.
- [ ] Testar as respostas 400, 404, 405 e 409 nos quatro recursos.
- [ ] Testar exclusão protegida de Plano e Instrutor e exclusão em cascata de Aluno/Treino.
- [ ] Ampliar a coleção Postman para incluir Planos, Instrutores e Treinos.
- [ ] Padronizar a versão de Python utilizada pelo grupo.
- [ ] Avaliar autenticação e permissões para uma versão futura.
- [ ] Configurar integração contínua para executar os testes a cada atualização.

### Registro da análise técnica

A análise foi realizada por inspeção dos arquivos do projeto enviado em ZIP. Nenhum arquivo de código foi alterado durante essa análise.

| Verificação | Resultado |
|---|---|
| Estrutura dos quatro modelos e relacionamentos | Identificada em `alunos/models.py`. |
| ViewSets e rotas CRUD | Identificados para Aluno, Plano, Instrutor e Treino. |
| Filtro de aluno por plano | Implementado por ID numérico, por exemplo `GET /api/alunos/?plano=1`. |
| Tratamento de `PROTECT` | `BaseViewSet` captura `ProtectedError` e retorna HTTP 409. |
| Compilação sintática | `python -m compileall -q .` concluído sem erros. |
| Execução dos testes Django | Não realizada: Django não estava instalado no ambiente e a instalação foi bloqueada pela falta de conexão. |
| Compatibilidade da suíte com o modelo atual | Há referências antigas a `Aluno.Plano` e a valores textuais de plano; atualização necessária. |
| Evidência DBeaver existente | Mostra a tabela `alunos_aluno` da estrutura anterior, com `plano` textual; precisa ser atualizada após as migrações atuais. |
| Clone limpo e conexão real com MySQL | Não validados nesta análise. |

**Inconsistências de documentação corrigidas nesta versão do README:** a tecnologia de banco foi atualizada de SQLite para MySQL; a faixa do Django foi alinhada ao `requirements.txt` (`>=5.2,<6.0`); a leitura automática do `.env` foi documentada conforme `settings.py`; a afirmação de “102 testes aprovados” foi substituída pela descrição correta de 102 métodos identificados, sem afirmar aprovação não verificada.

## Segurança

- `SECRET_KEY`, `DEBUG` e `ALLOWED_HOSTS` são lidos de variáveis de ambiente. O Django carrega o arquivo `.env` por meio de `python-dotenv`.
- As credenciais do MySQL também devem ser mantidas no `.env`; não publique senhas, tokens ou chaves reais.
- O `.gitignore` exclui o `.env`, ambientes virtuais, caches e arquivos locais de banco.
- A API não exige autenticação na configuração atual. O painel administrativo exige login de superusuário.
