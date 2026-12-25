@echo off
REM Script para inicializar o repositório Git do G25 Converter (Windows)
REM Execute este script na pasta do projeto

echo.
echo 🔧 Inicializando repositório Git do G25 Converter...
echo.

REM Verifica se estamos na pasta correta
if not exist "app.py" (
    echo ❌ Erro: Execute este script na pasta g25-converter
    pause
    exit /b 1
)

REM Inicializa o git se ainda não foi inicializado
if not exist ".git" (
    echo 📦 Inicializando repositório Git...
    git init
) else (
    echo ✅ Repositório Git já existe
)

REM Adiciona todos os arquivos
echo 📝 Adicionando arquivos...
git add .

REM Faz o commit
echo 💾 Fazendo commit...
git commit -m "G25 Converter - estrutura completa com todas as correções"

echo.
echo ✅ Repositório Git configurado com sucesso!
echo.
echo 📋 Próximos passos:
echo.
echo 1. Crie um novo repositório no GitHub.com
echo 2. Execute os comandos abaixo (substituindo SEU_USUARIO e NOME_REPO):
echo.
echo    git remote add origin https://github.com/SEU_USUARIO/NOME_REPO.git
echo    git branch -M main
echo    git push -u origin main
echo.
echo 3. Verifique no GitHub se todos os arquivos aparecem corretamente
echo.
pause