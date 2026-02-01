# -*- coding: utf-8 -*-
"""
Script para renomear arquivos HTML de conversas WhatsApp baseado no cabeçalho.
Extrai: nome (sem pontos) + número de telefone quando houver (@c.us)
Padroniza o conteúdo nas divs do header.
"""

import os
import re
import sys
from pathlib import Path
from collections import defaultdict

# Garantir UTF-8 no Windows para evitar erro charmap com emojis
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

# Pasta base
BASE_DIR = Path(__file__).parent

# Caracteres inválidos em nomes de arquivo no Windows
INVALID_CHARS = r'[\\/:*?"<>|]'


def sanitize_filename(name):
    """Remove caracteres inválidos do nome do arquivo."""
    return re.sub(INVALID_CHARS, '_', name).strip()


def processar_nome(nome):
    """Remove pontos do nome (S.A -> SA, etc.)."""
    return nome.replace('.', '').strip()


def extrair_telefone(id_valor):
    """Extrai número de telefone quando for @c.us."""
    if id_valor and id_valor.endswith('@c.us'):
        return id_valor.replace('@c.us', '').strip()
    return None


def extrair_header(conteudo):
    """Extrai nome e ID do header: <em>NOME</em> - <i>ID</i>"""
    match = re.search(r'<em>([^<]*)</em>\s*-\s*<i>([^<]*)</i>', conteudo)
    if match:
        return match.group(1).strip(), match.group(2).strip()
    return None, None


def gerar_nome_arquivo(nome, telefone):
    """Gera o nome do arquivo padronizado."""
    nome_limpo = processar_nome(nome)
    nome_safe = sanitize_filename(nome_limpo)
    
    if telefone:
        return f"{nome_safe} - {telefone}.html"
    return f"{nome_safe}.html"


def padronizar_header_html(conteudo, nome_padrao, id_original):
    """Atualiza o header no HTML com nome padronizado (sem pontos)."""
    # Padrão antigo: <em>Qualquer Nome</em> - <i>id</i>
    # Escapar \ no nome para evitar problemas na substituição regex
    nome_safe = nome_padrao.replace('\\', '\\\\')
    padrao = r'(<em>)[^<]*(</em>\s*-\s*<i>)'
    substituicao = rf'\g<1>{nome_safe}\g<2>'
    return re.sub(padrao, substituicao, conteudo, count=1)


def main():
    html_files = list(BASE_DIR.rglob('*.html'))
    # Excluir o próprio script se estiver na mesma pasta
    html_files = [f for f in html_files if f.name != 'renomear_conversas.py' 
                  and not f.name.startswith('renomear')]
    
    # Mapeamento: novo_nome -> [(arquivo_origem, indice_duplicata)]
    nomes_usados = defaultdict(list)
    processamentos = []
    
    print(f"Analisando {len(html_files)} arquivos HTML...\n")
    
    for html_path in html_files:
        try:
            with open(html_path, 'r', encoding='utf-8') as f:
                # Ler início (header pode estar ~130k caracteres devido a estilos/CSS)
                conteudo = f.read(200000)
            
            nome, id_valor = extrair_header(conteudo)
            
            if not nome:
                print(f"  AVISO: Header não encontrado em {html_path.name}")
                continue
            
            telefone = extrair_telefone(id_valor)
            nome_padrao = processar_nome(nome)
            novo_nome_arquivo = gerar_nome_arquivo(nome, telefone)
            
            processamentos.append({
                'path': html_path,
                'nome_original': nome,
                'nome_padrao': nome_padrao,
                'id_original': id_valor,
                'telefone': telefone,
                'novo_nome_arquivo': novo_nome_arquivo,
                'conteudo': None  # Será preenchido ao aplicar
            })
            nomes_usados[novo_nome_arquivo].append(html_path)
            
        except Exception as e:
            print(f"  ERRO ao processar {html_path}: {e}")
    
    # Resolver duplicatas - adicionar (1), (2) etc
    for item in processamentos:
        nome_base = item['novo_nome_arquivo']
        duplicatas = nomes_usados[nome_base]
        if len(duplicatas) > 1:
            idx = duplicatas.index(item['path']) + 1
            base, ext = os.path.splitext(nome_base)
            item['novo_nome_arquivo'] = f"{base} ({idx}){ext}"
    
    # Aplicar renomeação e atualização do conteúdo
    renomeados = 0
    atualizados = 0
    
    for item in processamentos:
        path = item['path']
        novo_path = path.parent / item['novo_nome_arquivo']
        
        # Padronizar conteúdo do header
        try:
            with open(path, 'r', encoding='utf-8') as f:
                conteudo_full = f.read()
            
            conteudo_novo = padronizar_header_html(
                conteudo_full, 
                item['nome_padrao'], 
                item['id_original']
            )
            
            if conteudo_novo != conteudo_full:
                with open(path, 'w', encoding='utf-8') as f:
                    f.write(conteudo_novo)
                atualizados += 1
            
            # Renomear arquivo
            if path.name != item['novo_nome_arquivo']:
                if novo_path.exists() and novo_path != path:
                    # Se destino existe e é outro arquivo, adicionar sufixo
                    counter = 1
                    while novo_path.exists():
                        base, ext = os.path.splitext(item['novo_nome_arquivo'])
                        novo_path = path.parent / f"{base} ({counter}){ext}"
                        counter += 1
                path.rename(novo_path)
                renomeados += 1
                print(f"  Renomeado: {path.name}")
                print(f"       -> {novo_path.name}")
                
        except Exception as e:
            # Evitar erro de encoding ao exibir mensagem com emojis no Windows
            err_msg = str(e).encode('ascii', 'replace').decode('ascii')
            print(f"  ERRO ao aplicar em {path.name}: {err_msg}")
    
    print(f"\nConcluído!")
    print(f"  - Arquivos renomeados: {renomeados}")
    print(f"  - Headers padronizados: {atualizados}")


if __name__ == '__main__':
    main()
