<div align="center">

<h1>Sistema de Gerenciamento de Academia</h1>

<p><strong>API REST para cadastro de alunos, controle de matrículas e indicadores da academia</strong></p>

<p>
  <img src="https://img.shields.io/badge/Python-3.13-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.13">
  <img src="https://img.shields.io/badge/Django-6.1-092E20?style=flat-square&logo=django&logoColor=white" alt="Django 6.1">
  <img src="https://img.shields.io/badge/Django%20REST%20Framework-3.18-A30000?style=flat-square&logo=django&logoColor=white" alt="Django REST Framework 3.18">
  <img src="https://img.shields.io/badge/SQLite-3-003B57?style=flat-square&logo=sqlite&logoColor=white" alt="SQLite">
  <img src="https://img.shields.io/badge/testes-102%20aprovados-2EA44F?style=flat-square" alt="102 testes aprovados">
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

A API centraliza o cadastro dos alunos de uma academia e valida os dados na entrada: CPF com dígitos verificadores, data de nascimento e valor da mensalidade. Ela também oferece filtros, busca, ordenação e paginação, controla a ativação e a desativação de matrículas por meio de regras de negócio e disponibiliza um resumo com o total de alunos, a distribuição por plano e a receita mensal dos alunos ativos.

O projeto foi construído com Django e Django REST Framework e combina dois estilos de view: `ModelViewSet` com `DefaultRouter` para o CRUD e `@api_view` para a rota de indicadores.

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

1. [Descrição do problema](#descrição-do-problema)
2. [Objetivo do sistema](#objetivo-do-sistema)
3. [Tecnologias](#tecnologias)
4. [Estrutura de pastas](#estrutura-de-pastas)
5. [Instalação e execução](#instalação-e-execução)
6. [Modelo de dados](#modelo-de-dados)
7. [Endpoints](#endpoints)
8. [Filtros, busca, ordenação e paginação](#filtros-busca-ordenação-e-paginação)
9. [Exemplos de requisição e resposta](#exemplos-de-requisição-e-resposta)
10. [Validações](#validações)
11. [Regras de negócio](#regras-de-negócio)
12. [Decisões de projeto](#decisões-de-projeto)
13. [Erros HTTP](#erros-http)
14. [Painel administrativo](#painel-administrativo)
15. [Coleção Postman](#coleção-postman)
16. [Testes automatizados](#testes-automatizados)
17. [Limitações e próximos passos](#limitações-e-próximos-passos)
18. [Segurança](#segurança)

---

## Descrição do problema

Academias costumam controlar matrículas em planilhas ou cadernos, o que gera cadastros duplicados, CPFs inválidos, valores de mensalidade inconsistentes e dificuldade para saber quantos alunos estão ativos. Sem uma fonte única de dados, também é difícil consultar rapidamente a distribuição dos alunos por plano e a receita mensal prevista.

## Objetivo do sistema

Oferecer uma API REST que centralize o cadastro de alunos. A API:

- valida os dados na entrada (CPF, data de nascimento e mensalidade);
- permite consultar, filtrar, buscar e ordenar os alunos;
- controla a ativação e a desativação de matrículas, seguindo regras de negócio;
- disponibiliza um resumo com os principais indicadores da academia.

## Tecnologias

| Tecnologia            | Versão  |
|-----------------------|---------|
| Python                | 3.13    |
| Django                | 6.1.3   |
| Django REST Framework | 3.18.3  |
| SQLite                | banco de desenvolvimento |

## Banco de dados e conexão

A conexão e a visualização das tabelas foram realizadas por meio do DBeaver, permitindo verificar a comunicação com o banco e a criação das tabelas utilizadas pelo Django.

![Conexão com MySQL pelo DBeaver](docs/conexao_dbeaver.png)

## Estrutura de pastas

```
projeto-academia-django/
├── config/                     # Projeto Django
│   ├── settings.py             # Configurações (apps, idioma, fuso, DRF, variáveis de ambiente)
│   ├── urls.py                 # Rotas principais: /, /admin/ e /api/
│   ├── asgi.py
│   └── wsgi.py
├── alunos/                     # App do recurso principal
│   ├── migrations/             # Migrations do model Aluno
│   ├── admin.py                # Configuração do painel administrativo
│   ├── models.py               # Model Aluno
│   ├── serializers.py          # AlunoSerializer e validações
│   ├── views.py                # AlunoViewSet (ModelViewSet) e resumo_alunos (@api_view)
│   ├── urls.py                 # DefaultRouter e rota auxiliar
│   └── tests.py                # Testes automatizados
├── colecao/
│   └── academia-api.postman_collection.json
├── .env.example                # Modelo das variáveis de ambiente
├── .gitignore
├── iniciar_projeto.ps1         # Inicialização automática no Windows
├── manage.py
├── requirements.txt
└── README.md
```

## Instalação e execução

### Pré-requisitos

- Python 3.13 (ou superior) com `pip`
- Git
- Opcional: Postman, Insomnia ou Node.js (para executar a coleção com o Newman)

### 1. Clonar o repositório

```bash
git clone https://github.com/myriamnasc/projeto-academia-django.git
cd projeto-academia-django
```

### 2. Criar e ativar o ambiente virtual

```powershell
# Windows (PowerShell)
python -m venv venv
venv\Scripts\Activate.ps1
```

```bash
# Linux / macOS
python3 -m venv venv
source venv/bin/activate
```

> No Windows, se a ativação for bloqueada pela política de execução, rode antes `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`.

### 3. Instalar as dependências

```bash
pip install -r requirements.txt
```

### 4. Configurar as variáveis de ambiente

No ambiente de desenvolvimento, **nenhuma configuração é obrigatória**. Sem variáveis definidas, o projeto usa `DEBUG=True`, aceita os hosts `127.0.0.1` e `localhost` e usa uma chave exclusiva de desenvolvimento.

Para outros ambientes, defina as variáveis descritas em [`.env.example`](.env.example):

| Variável               | Padrão                    | Descrição                                          |
|------------------------|---------------------------|----------------------------------------------------|
| `DJANGO_SECRET_KEY`    | chave de desenvolvimento  | Chave secreta do Django; obrigatória com `DJANGO_DEBUG=False` |
| `DJANGO_DEBUG`         | `True`                    | Use `False` fora do desenvolvimento                |
| `DJANGO_ALLOWED_HOSTS` | `127.0.0.1,localhost`     | Hosts aceitos, separados por vírgula               |

> **Atenção:** o projeto **não lê o arquivo `.env` automaticamente**. O `.env.example` serve apenas como modelo dos nomes e valores. Para as variáveis valerem, defina-as no ambiente do sistema (como nos exemplos abaixo) antes de iniciar o servidor.

```powershell
# Windows (PowerShell) — vale para o terminal atual
$env:DJANGO_SECRET_KEY = python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
$env:DJANGO_DEBUG = "False"
```

```bash
# Linux / macOS
export DJANGO_SECRET_KEY="$(python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())')"
export DJANGO_DEBUG=False
```

Com `DJANGO_DEBUG=False` e sem `DJANGO_SECRET_KEY`, o Django não inicia (`ImproperlyConfigured`). Isso impede que a chave de desenvolvimento seja usada fora do ambiente local.

### 5. Aplicar as migrações

```bash
python manage.py migrate
```

### 6. Criar o superusuário

```bash
python manage.py createsuperuser
```

### 7. Iniciar o servidor

```bash
python manage.py runserver
```

| Endereço                                   | Conteúdo                                       |
|--------------------------------------------|------------------------------------------------|
| http://127.0.0.1:8000/                     | Redireciona para a API navegável               |
| http://127.0.0.1:8000/api/                 | Raiz da API navegável do Django REST Framework |
| http://127.0.0.1:8000/api/alunos/          | Listagem e cadastro de alunos                  |
| http://127.0.0.1:8000/api/alunos/resumo/   | Resumo com indicadores                         |
| http://127.0.0.1:8000/admin/               | Painel administrativo                          |

### Inicialização automática no Windows

O script `iniciar_projeto.ps1` faz as etapas de execução em um único comando:

1. localiza o ambiente virtual (`venv\` ou `.venv\`) ou cria um novo;
2. instala as dependências, se necessário;
3. aplica as migrações;
4. inicia o servidor e abre a API navegável no navegador.

```powershell
powershell -ExecutionPolicy Bypass -File .\iniciar_projeto.ps1
```

Parâmetros opcionais: `-Porta 8080` e `-SemNavegador`. O superusuário continua sendo criado manualmente, com `python manage.py createsuperuser`.

### API navegável

Ao acessar as rotas pelo navegador, o Django REST Framework exibe uma interface HTML:

- `/api/alunos/` lista os alunos e exibe o formulário de cadastro (POST);
- `/api/alunos/{id}/` exibe o aluno, com os formulários de edição (PUT e PATCH) e o botão **DELETE**;
- filtros, busca, ordenação e paginação são aplicados pela própria URL.

## Modelo de dados

Model `Aluno` (`alunos/models.py`):

| Campo               | Tipo                         | Regras                                                  |
|---------------------|------------------------------|---------------------------------------------------------|
| `id`                | inteiro (automático)         | Somente leitura                                         |
| `nome`              | `CharField(100)`             | Obrigatório, mínimo de 3 caracteres                     |
| `cpf`               | `CharField(11)`, único       | Obrigatório e válido; armazenado apenas com dígitos     |
| `data_nascimento`   | `DateField`                  | Obrigatório, formato `AAAA-MM-DD`; idade mínima de 14 anos |
| `plano`             | `CharField` com choices      | `mensal` (padrão), `trimestral` ou `anual`              |
| `valor_mensalidade` | `DecimalField(8, 2)`, opcional | Pode ser omitido ou `null`; se informado, de `0.01` a `999999.99` |
| `ativo`             | `BooleanField`               | Padrão `true`                                           |
| `data_matricula`    | `DateTimeField` (`auto_now_add`) | Somente leitura, preenchido na criação              |

A resposta da API inclui também `plano_display` (somente leitura), com o nome do plano para exibição. A ordenação padrão é por `nome`.

## Endpoints

| Verbo  | Rota                            | Descrição                                   | Sucesso |
|--------|---------------------------------|---------------------------------------------|---------|
| GET    | `/api/alunos/`                  | Lista os alunos (paginado, com filtros)     | 200     |
| POST   | `/api/alunos/`                  | Cadastra um aluno                           | 201     |
| GET    | `/api/alunos/{id}/`             | Detalha um aluno                            | 200     |
| PUT    | `/api/alunos/{id}/`             | Substitui todos os dados do aluno           | 200     |
| PATCH  | `/api/alunos/{id}/`             | Altera parcialmente o aluno                 | 200     |
| DELETE | `/api/alunos/{id}/`             | Remove o aluno                              | 204     |
| POST   | `/api/alunos/{id}/cancelar_matricula/` | Cancela a matrícula (`ativo=false`); 409 se já inativo | 200 |
| POST   | `/api/alunos/{id}/desativar/`   | Mesmo efeito de `cancelar_matricula` (compatibilidade) | 200 |
| POST   | `/api/alunos/{id}/ativar/`      | Reativa a matrícula (ação extra)            | 200     |
| GET    | `/api/alunos/resumo/`           | Indicadores gerais (rota auxiliar)          | 200     |

Implementação:

- **CRUD e ações extras:** `AlunoViewSet` (`ModelViewSet`), registrado em um `DefaultRouter`. As ações `cancelar_matricula` (obrigatória), `desativar` e `ativar` usam `@action(detail=True, methods=["post"])`.
- **Rota auxiliar:** a função `resumo_alunos`, escrita com `@api_view(["GET"])`.

## Filtros, busca, ordenação e paginação

| Parâmetro      | Exemplo                                      | Efeito                                                   |
|----------------|----------------------------------------------|----------------------------------------------------------|
| `ativo`        | `/api/alunos/?ativo=true`                    | Filtra por situação (`true`/`false`, `1`/`0`, `sim`/`nao`) |
| `plano`        | `/api/alunos/?plano=mensal`                  | Filtra por plano (`mensal`, `trimestral` ou `anual`)     |
| `nome`         | `/api/alunos/?nome=ana`                      | Nome contém o texto (sem diferenciar maiúsculas)         |
| `search`       | `/api/alunos/?search=ana`                    | Busca em nome e CPF                                      |
| `ordering`     | `/api/alunos/?ordering=-valor_mensalidade`   | Ordena por `nome`, `data_nascimento`, `valor_mensalidade` ou `data_matricula`; o prefixo `-` inverte a ordem |
| `page`         | `/api/alunos/?page=2`                        | Paginação com 10 registros por página                    |

Os parâmetros podem ser combinados:

```
GET /api/alunos/?ativo=true&plano=mensal&search=ana&ordering=-valor_mensalidade&page=1
```

Valores inválidos de `ativo` ou `plano` retornam **400**. Uma página inexistente retorna **404**.

## Exemplos de requisição e resposta

### POST `/api/alunos/` — 201 Created

```json
{
  "nome": "Carla Mendes",
  "cpf": "390.533.447-05",
  "data_nascimento": "2000-03-15",
  "plano": "trimestral",
  "valor_mensalidade": "105.50"
}
```

```json
{
  "id": 1,
  "nome": "Carla Mendes",
  "cpf": "39053344705",
  "data_nascimento": "2000-03-15",
  "plano": "trimestral",
  "plano_display": "Trimestral",
  "valor_mensalidade": "105.50",
  "ativo": true,
  "data_matricula": "2026-12-02T00:42:33.966527-03:00"
}
```

O CPF pode ser enviado com ou sem pontuação e é armazenado apenas com os dígitos.

### POST `/api/alunos/` somente com os campos do enunciado — 201 Created

O campo `valor_mensalidade` é opcional, então o cadastro funciona apenas com os campos exigidos:

```json
{
  "nome": "Bruno Lima",
  "cpf": "11144477735",
  "data_nascimento": "2005-07-20",
  "plano": "mensal",
  "ativo": true
}
```

A resposta traz `"valor_mensalidade": null`. Alunos sem mensalidade informada não entram no cálculo de `receita_mensal_ativos`. Os campos `plano` e `ativo` também podem ser omitidos e assumem `mensal` e `true`.

### GET `/api/alunos/` — 200 OK

```json
{
  "count": 1,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 1,
      "nome": "Carla Mendes",
      "cpf": "39053344705",
      "data_nascimento": "2000-03-15",
      "plano": "trimestral",
      "plano_display": "Trimestral",
      "valor_mensalidade": "105.50",
      "ativo": true,
      "data_matricula": "2026-12-02T00:42:33.966527-03:00"
    }
  ]
}
```

### GET `/api/alunos/1/` — 200 OK

```json
{
  "id": 1,
  "nome": "Carla Mendes",
  "cpf": "39053344705",
  "data_nascimento": "2000-03-15",
  "plano": "trimestral",
  "plano_display": "Trimestral",
  "valor_mensalidade": "105.50",
  "ativo": true,
  "data_matricula": "2026-12-02T00:42:33.966527-03:00"
}
```

### PUT `/api/alunos/1/` — 200 OK

O PUT substitui o recurso e exige todos os campos obrigatórios.

```json
{
  "nome": "Carla Mendes Silva",
  "cpf": "39053344705",
  "data_nascimento": "2000-03-15",
  "plano": "anual",
  "valor_mensalidade": "89.90",
  "ativo": true
}
```

```json
{
  "id": 1,
  "nome": "Carla Mendes Silva",
  "cpf": "39053344705",
  "data_nascimento": "2000-03-15",
  "plano": "anual",
  "plano_display": "Anual",
  "valor_mensalidade": "89.90",
  "ativo": true,
  "data_matricula": "2026-12-02T00:42:33.966527-03:00"
}
```

### PATCH `/api/alunos/1/` — 200 OK

O PATCH altera apenas os campos enviados.

```json
{ "valor_mensalidade": "99.90" }
```

```json
{
  "id": 1,
  "nome": "Carla Mendes Silva",
  "cpf": "39053344705",
  "data_nascimento": "2000-03-15",
  "plano": "anual",
  "plano_display": "Anual",
  "valor_mensalidade": "99.90",
  "ativo": true,
  "data_matricula": "2026-12-02T00:42:33.966527-03:00"
}
```

### DELETE `/api/alunos/1/` — 204 No Content

Sem corpo na resposta.

### POST `/api/alunos/1/cancelar_matricula/` — 200 OK

Retorna o aluno com `"ativo": false`. Se o aluno já estiver inativo, retorna `409 Conflict`. A ação `desativar` tem o mesmo efeito; a ação `ativar` faz o inverso e retorna o aluno com `"ativo": true`.

### GET `/api/alunos/resumo/` — 200 OK

```json
{
  "total_alunos": 10,
  "alunos_ativos": 8,
  "alunos_inativos": 2,
  "alunos_por_plano": { "mensal": 5, "trimestral": 3, "anual": 2 },
  "receita_mensal_ativos": "839.20"
}
```

`receita_mensal_ativos` é a soma de `valor_mensalidade` dos alunos ativos.

## Validações

As validações ficam em `alunos/serializers.py`. Os erros retornam **400**, com mensagens em português associadas a cada campo.

| Situação                                  | Mensagem                                                               |
|-------------------------------------------|------------------------------------------------------------------------|
| CPF com letras ou formato incorreto       | "CPF em formato inválido. Use 11 dígitos ou o formato 000.000.000-00." |
| CPF com dígitos verificadores incorretos  | "CPF inválido. Verifique os dígitos informados."                       |
| CPF já cadastrado                         | "Já existe um aluno cadastrado com este CPF."                          |
| Data de nascimento futura                 | "A data de nascimento não pode estar no futuro."                       |
| Aluno com menos de 14 anos                | "O aluno deve ter pelo menos 14 anos."                                 |
| Data em formato inválido                  | "Data de nascimento inválida. Use o formato AAAA-MM-DD."               |
| Mensalidade zero ou negativa              | "O valor da mensalidade deve ser maior que zero."                      |
| Mensalidade não numérica                  | "Informe um número válido para o valor da mensalidade."                |
| Mensalidade com mais de 2 casas decimais  | "O valor da mensalidade deve ter no máximo 2 casas decimais."          |
| Mensalidade acima de 999999.99            | "O valor da mensalidade deve ter no máximo 8 dígitos."                 |
| Nome com menos de 3 caracteres            | "O nome deve ter pelo menos 3 caracteres."                             |
| Plano inexistente                         | "Plano inválido. Opções: mensal, trimestral ou anual."                 |
| Campo obrigatório ausente                 | "O nome é obrigatório.", "O CPF é obrigatório." etc.                   |

A validação do CPF confere os dois dígitos verificadores e rejeita sequências repetidas (ex.: `111.111.111-11`). Na edição, o próprio aluno é desconsiderado na verificação de duplicidade.

## Regras de negócio

| Regra                                                      | Resposta          |
|------------------------------------------------------------|-------------------|
| Não é possível cancelar a matrícula de um aluno já inativo | `409 Conflict`    |
| Um aluno inativo não pode ser desativado novamente         | `409 Conflict`    |
| Um aluno ativo não pode ser ativado novamente              | `409 Conflict`    |
| Não pode haver dois alunos com o mesmo CPF                 | `400 Bad Request` |
| O aluno deve ter pelo menos 14 anos                        | `400 Bad Request` |

```json
{ "detail": "A matrícula deste aluno já está cancelada (aluno inativo)." }
```

```json
{ "detail": "Este aluno já está inativo e não pode ser desativado novamente." }
```

```json
{ "detail": "Este aluno já está ativo." }
```

O ciclo de vida da matrícula segue este fluxo:

```mermaid
stateDiagram-v2
    [*] --> Ativo: cadastro (ativo=true)
    Ativo --> Inativo: cancelar_matricula / desativar
    Inativo --> Ativo: ativar
    Ativo --> Ativo: ativar → 409
    Inativo --> Inativo: cancelar_matricula / desativar → 409
```

> Cancelar a matrícula **não apaga** o aluno: apenas define `ativo=false`, e o histórico é mantido. Já o `DELETE /api/alunos/{id}/` **remove o registro** definitivamente.

## Decisões de projeto

| Decisão | Motivo |
|---------|--------|
| `valor_mensalidade` é opcional (`null=True`) | O campo não faz parte dos requisitos do enunciado. Alunos sem valor informado ficam fora do cálculo de `receita_mensal_ativos`. |
| CPF validado em `validate_cpf`, e não pelo validador de unicidade padrão do DRF | Permite mensagens próprias em português e aceitar CPF com ou sem pontuação, armazenando só os dígitos. |
| `transaction.atomic()` com tratamento de `IntegrityError` ao salvar | Se dois cadastros com o mesmo CPF chegarem ao mesmo tempo, a restrição `unique` do banco devolve `400` com mensagem clara, e não um `500`. |
| `get_object` sobrescrito para devolver `"Aluno não encontrado."` | Padroniza a mensagem do `404` em português. |
| Rota `alunos/resumo/` declarada antes do `DefaultRouter` | Evita que `resumo` seja interpretado como o `{id}` de `/alunos/{id}/`. |
| Filtros implementados em `get_queryset`, com validação própria | Valores inválidos de `ativo` e `plano` retornam `400` em vez de serem ignorados em silêncio. |
| Ação `desativar` mantida junto com `cancelar_matricula` | Compatibilidade: as duas têm o mesmo efeito, e `cancelar_matricula` é a ação exigida pelo enunciado. |
| `ModelViewSet` para o CRUD e `@api_view` para o resumo | Demonstra os dois estilos de view do Django REST Framework no mesmo projeto. |

## Erros HTTP

| Status | Situação                                                         | Exemplo                                  |
|--------|------------------------------------------------------------------|------------------------------------------|
| 400    | Dados inválidos ou filtro inválido                               | `POST /api/alunos/` com CPF inválido     |
| 404    | Aluno ou página inexistente                                      | `GET /api/alunos/999999/`                |
| 405    | Método não permitido na rota                                     | `DELETE /api/alunos/`, `POST /api/alunos/resumo/` |
| 409    | Regra de negócio violada                                         | Cancelar a matrícula de um aluno já inativo |

**400 Bad Request:**

```json
{
  "cpf": ["CPF inválido. Verifique os dígitos informados."],
  "data_nascimento": ["A data de nascimento não pode estar no futuro."],
  "valor_mensalidade": ["O valor da mensalidade deve ser maior que zero."]
}
```

**404 Not Found:**

```json
{ "detail": "Aluno não encontrado." }
```

**405 Method Not Allowed:**

```json
{ "detail": "Método \"DELETE\" não é permitido." }
```

**409 Conflict:**

```json
{ "detail": "A matrícula deste aluno já está cancelada (aluno inativo)." }
```

**409 Conflict** (ativar um aluno que já está ativo, `POST /api/alunos/{id}/ativar/`):

```json
{ "detail": "Este aluno já está ativo." }
```

## Painel administrativo

O model `Aluno` está registrado em `/admin/` com:

- `list_display`: id, nome, CPF, plano, mensalidade, situação e data da matrícula;
- `list_filter`: plano e situação (ativo);
- `search_fields`: nome e CPF.

O acesso exige um superusuário, criado com `python manage.py createsuperuser`.

## Coleção Postman

O arquivo [`colecao/academia-api.postman_collection.json`](colecao/academia-api.postman_collection.json) reúne 31 requisições com 55 asserções:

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

**Resultado da execução (Newman 6.2.1, servidor local):** 31 requisições, 55 asserções, **0 falhas**.

## Testes automatizados

```bash
python manage.py test -v 2
```

Os testes ficam em `alunos/tests.py` e rodam em um banco temporário, criado e descartado automaticamente. Eles cobrem:

- o CRUD com os 6 verbos e os status 200, 201 e 204;
- todas as validações, incluindo zero, valores negativos e os limites da mensalidade;
- o cadastro sem `valor_mensalidade` (omitido, `null` ou vazio no formulário HTML) e a validação do campo quando informado;
- os erros 400 e 404, e o 405 em cada rota;
- filtros, filtros combinados, busca, ordenação e paginação;
- a rota de resumo e o cálculo da receita mensal dos alunos ativos;
- a ação obrigatória `cancelar_matricula`, as ações `desativar` e `ativar` e as regras de negócio (409);
- a idade mínima de 14 anos, incluindo o limite exato e nascidos em 29 de fevereiro;
- a API navegável, o painel administrativo, o redirecionamento da raiz e as configurações do projeto.

**Resultado da execução:** 102 testes executados, **102 aprovados, 0 falhas**.

## Limitações e próximos passos

**Limitações atuais**

- A API **não exige autenticação**, pois os requisitos do projeto não a preveem. Apenas o painel administrativo exige login.
- O banco é **SQLite**, adequado ao desenvolvimento. Para produção, o recomendado é migrar para PostgreSQL ou similar.
- O `DELETE` é definitivo (não há exclusão lógica). Para preservar histórico, use `cancelar_matricula`.
- `receita_mensal_ativos` é a soma simples de `valor_mensalidade` dos alunos ativos, sem cálculos de desconto por plano.
- O projeto não possui configuração de CORS nem limite de requisições (rate limiting).

**Possíveis evoluções**

- [ ] Autenticação e permissões (token ou JWT).
- [ ] Documentação interativa da API (OpenAPI/Swagger, por exemplo com `drf-spectacular`).
- [ ] Novos recursos: pagamentos, frequência (check-in), instrutores e treinos.
- [ ] Filtro de alunos por faixa de data de matrícula.
- [ ] Migração para PostgreSQL e execução com Docker.
- [ ] Integração contínua (GitHub Actions) para rodar os testes a cada push.

## Segurança

- `SECRET_KEY`, `DEBUG` e `ALLOWED_HOSTS` são lidos de variáveis de ambiente.
- O repositório não contém senhas, tokens nem credenciais. Cada ambiente cria o próprio superusuário.
- O `.gitignore` exclui `venv/`, `.venv/`, `db.sqlite3`, `__pycache__/`, `.env` e arquivos temporários.
- A API não exige autenticação, pois os requisitos do projeto não a preveem. O painel administrativo exige login de superusuário.
