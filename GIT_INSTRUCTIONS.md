# Instruções para Upload no GitHub

## Problemas resolvidos

1. ✅ `.gitignore` corrigido - não esconde mais arquivos importantes
2. ✅ Imports corrigidos no `app.py`
3. ✅ Diretórios `models/` e `references/` agora têm `.gitkeep`
4. ✅ Parser e harmonização revisados

## Como fazer o upload

### Se você já tem um repositório no GitHub:

```bash
cd C:\Users\marce\ProjetosIA\Trabalhos\G25\g25-converter

# Adicione todos os arquivos
git add .

# Faça o commit
git commit -m "G25 Converter - estrutura completa corrigida"

# Envie para o GitHub
git push origin main
```

### Se você ainda não tem um repositório:

1. Crie um novo repositório no GitHub.com
2. Copie a URL do repositório
3. Execute:

```bash
cd C:\Users\marce\ProjetosIA\Trabalhos\G25\g25-converter

# Inicialize o git (se ainda não fez)
git init

# Adicione o remote
git remote add origin https://github.com/SEU_USUARIO/NOME_DO_REPO.git

# Adicione os arquivos
git add .

# Faça o commit
git commit -m "G25 Converter - estrutura completa"

# Envie para o GitHub
git branch -M main
git push -u origin main
```

## Verificação

Após o upload, verifique no GitHub se todos os arquivos aparecem:

- ✅ `app.py`
- ✅ `requirements.txt`
- ✅ `.gitignore`
- ✅ `.streamlit/config.toml`
- ✅ `src/` (todos os módulos)
- ✅ `scripts/` (todos os scripts)
- ✅ `docs/` (documentação)
- ✅ `tests/` (testes)
- ✅ `models/.gitkeep`
- ✅ `references/.gitkeep`

## Arquivos que NÃO devem ser enviados

O `.gitignore` já está configurado para não enviar:

- Arquivos RAW DNA pessoais (`*23andme*.txt`, `*ancestry*.txt`, etc.)
- Arquivos VCF
- Dados genéticos sensíveis
- Cache do Python
- Ambientes virtuais

**NUNCA** faça upload de dados genéticos pessoais para o GitHub!