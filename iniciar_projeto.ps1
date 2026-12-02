<#
.SYNOPSIS
    Inicia a API do Sistema de Gerenciamento de Academia e abre a API navegavel no navegador.

.DESCRIPTION
    1. Localiza o ambiente virtual (venv\ ou .venv\ na pasta do projeto, ou venv\ na pasta acima).
       Se nenhum existir, cria venv\ e instala as dependencias do requirements.txt.
    2. Instala as dependencias caso o Django nao esteja disponivel no ambiente.
    3. Aplica as migracoes pendentes.
    4. Inicia o servidor e abre http://127.0.0.1:<porta>/api/ quando ele estiver pronto.

    Nao depende de caminhos absolutos: funciona a partir da pasta onde o script esta.
    A forma tradicional continua valendo: python manage.py runserver

.PARAMETER Porta
    Porta do servidor (padrao: 8000).

.PARAMETER SemNavegador
    Inicia o servidor sem abrir o navegador.

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File .\iniciar_projeto.ps1

.EXAMPLE
    .\iniciar_projeto.ps1 -Porta 8080 -SemNavegador
#>
param(
    [int]$Porta = 8000,
    [switch]$SemNavegador
)

# 'Continue': no Windows PowerShell 5.1, 'Stop' transforma qualquer saida em stderr de
# programas externos (python, pip) em erro fatal. Os erros reais sao tratados por $LASTEXITCODE.
$ErrorActionPreference = 'Continue'
$raiz = $PSScriptRoot
Set-Location $raiz

function Escrever-Etapa([string]$texto) {
    Write-Host "==> $texto" -ForegroundColor Cyan
}

function Obter-PythonDoSistema {
    # Retorna um objeto { Exe; Args } do primeiro Python 3.10+ que realmente executa
    # (o atalho "python" da Microsoft Store existe no PATH mesmo sem Python instalado).
    $opcoes = @(
        @{ Comando = 'py';      Args = @('-3') },
        @{ Comando = 'python';  Args = @() },
        @{ Comando = 'python3'; Args = @() }
    )
    foreach ($opcao in $opcoes) {
        foreach ($encontrado in @(Get-Command $opcao.Comando -All -ErrorAction SilentlyContinue)) {
            $argsTeste = $opcao.Args + @('-c', 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)')
            & $encontrado.Source @argsTeste *> $null
            if ($LASTEXITCODE -eq 0) {
                return [pscustomobject]@{ Exe = $encontrado.Source; Args = $opcao.Args }
            }
        }
    }
    throw 'Python 3.10 ou superior nao encontrado. Instale em https://www.python.org/downloads/ e tente novamente.'
}

if (-not (Test-Path (Join-Path $raiz 'manage.py'))) {
    throw "manage.py nao encontrado em $raiz. Execute o script a partir da pasta do projeto."
}

# 1. Ambiente virtual
$candidatos = @(
    (Join-Path $raiz 'venv\Scripts\python.exe'),
    (Join-Path $raiz '.venv\Scripts\python.exe'),
    (Join-Path (Split-Path $raiz -Parent) 'venv\Scripts\python.exe')
)
$python = $candidatos | Where-Object { Test-Path $_ } | Select-Object -First 1

if (-not $python) {
    Escrever-Etapa 'Ambiente virtual nao encontrado. Criando venv\ ...'
    $pythonSistema = Obter-PythonDoSistema
    Escrever-Etapa "Usando $($pythonSistema.Exe)"
    $argumentos = $pythonSistema.Args + @('-m', 'venv', (Join-Path $raiz 'venv'))
    & $pythonSistema.Exe @argumentos
    if ($LASTEXITCODE -ne 0) { throw 'Falha ao criar o ambiente virtual.' }
    $python = Join-Path $raiz 'venv\Scripts\python.exe'
}
Escrever-Etapa "Python do ambiente virtual: $python"

# 2. Dependencias
& $python -c "import django, rest_framework" *> $null
if ($LASTEXITCODE -ne 0) {
    Escrever-Etapa 'Instalando dependencias (requirements.txt) ...'
    & $python -m pip install -r (Join-Path $raiz 'requirements.txt')
    if ($LASTEXITCODE -ne 0) { throw 'Falha ao instalar as dependencias.' }
}

# 3. Migracoes
Escrever-Etapa 'Aplicando migracoes ...'
& $python manage.py migrate --noinput
if ($LASTEXITCODE -ne 0) { throw 'Falha ao aplicar as migracoes.' }

# 4. Servidor + navegador
$base = "http://127.0.0.1:$Porta"
$urlApi = "$base/api/"

if (-not $SemNavegador) {
    # Espera o servidor responder (ate ~30 s) e abre a API navegavel no navegador padrao.
    Start-Job -ArgumentList $urlApi -ScriptBlock {
        param($url)
        for ($i = 0; $i -lt 60; $i++) {
            try {
                Invoke-WebRequest -UseBasicParsing -Uri $url -TimeoutSec 2 | Out-Null
                Start-Process $url
                return
            } catch {
                Start-Sleep -Milliseconds 500
            }
        }
    } | Out-Null
}

Write-Host ''
Write-Host 'Rotas disponiveis:' -ForegroundColor Green
Write-Host "  $base/                 (redireciona para a API)"
Write-Host "  $base/api/             (API navegavel)"
Write-Host "  $base/api/alunos/"
Write-Host "  $base/api/alunos/resumo/"
Write-Host "  $base/admin/           (painel administrativo)"
Write-Host ''
Write-Host 'Pressione CTRL+C para encerrar o servidor.' -ForegroundColor Yellow
Write-Host ''

& $python manage.py runserver "127.0.0.1:$Porta"
