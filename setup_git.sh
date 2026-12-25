#!/bin/bash
# Script para inicializar o repositório Git do G25 Converter
# Execute este script na pasta do projeto

echo "🔧 Inicializando repositório Git do G25 Converter..."
echo ""

# Verifica se estamos na pasta correta
if [ ! -f "app.py" ]; then
    echo "❌ Erro: Execute este script na pasta g25-converter"
    exit 1
fi

# Inicializa o git se ainda não foi inicializado
if [ ! -d ".git" ]; then
    echo "📦 Inicializando repositório Git..."
    git init
else
    echo "✅ Repositório Git já existe"
fi

# Adiciona todos os arquivos
echo "📝 Adicionando arquivos..."
git add .

# Faz o commit
echo "💾 Fazendo commit..."
git commit -m "G25 Converter - estrutura completa com todas as correções

- .gitignore corrigido (não esconde mais arquivos importantes)
- Imports corrigidos no app.py
- Parser e harmonização revisados
- Diretórios models/ e references/ com .gitkeep
- Documentação completa incluída

Co-Authored-By: Claude Code <noreply@anthropic.com>"

echo ""
echo "✅ Repositório Git configurado com sucesso!"
echo ""
echo "📋 Próximos passos:"
echo ""
echo "1. Crie um novo repositório no GitHub.com"
echo "2. Execute os comandos abaixo (substituindo SEU_USUARIO e NOME_REPO):"
echo ""
echo "   git remote add origin https://github.com/SEU_USUARIO/NOME_REPO.git"
echo "   git branch -M main"
echo "   git push -u origin main"
echo ""
echo "3. Verifique no GitHub se todos os arquivos aparecem corretamente"
echo ""