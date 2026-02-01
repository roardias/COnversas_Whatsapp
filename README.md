# Busca em Conversas WhatsApp

Sistema de busca por palavras-chave nas conversas exportadas do WhatsApp. Funciona como a busca nativa do app: digite o termo, veja onde apareceu e clique para ir direto ao ponto na conversa.

**Não precisa de Python no seu computador** – o GitHub executa tudo automaticamente quando você faz push.

## Como publicar no GitHub Pages

1. Crie um repositório no GitHub
2. Faça push dos arquivos (suas conversas .html, `preparar_busca.py`, esta pasta `.github`)
3. No repositório: **Settings** → **Pages** → **Source**: **"GitHub Actions"**
4. Faça um push (ou aguarde o primeiro) – o deploy será feito automaticamente

O script `preparar_busca.py` roda no GitHub (que tem Python). Você só precisa subir os arquivos.

## Como usar (online)

1. Acesse a URL do seu GitHub Pages (ex: `https://seuusuario.github.io/seu-repo/`)
2. Digite a palavra ou frase na caixa de busca
3. Clique em um resultado para abrir a conversa na mensagem exata

## Estrutura do projeto

```
├── .github/workflows/      # Executa o script no GitHub
├── index.html              # Página de busca (gerado automaticamente)
├── conversas_index.json    # Índice (gerado automaticamente)
├── *.html                  # Suas conversas
├── preparar_busca.py       # Script (roda no GitHub)
└── README.md
```

## Rodar o script localmente (opcional)

Se quiser testar antes de publicar:

```bash
python preparar_busca.py
python -m http.server 8000
```

Acesse: http://localhost:8000
