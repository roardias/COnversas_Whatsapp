# -*- coding: utf-8 -*-
"""
Remove arquivos duplicados mantendo apenas um por conversa.
Arquivos com (1), (2), (3)... são a mesma conversa - mantém apenas (1) e exclui os demais.
O arquivo mantido é renomeado para remover o sufixo (1).
"""

import re
import sys
from pathlib import Path
from collections import defaultdict

# UTF-8 no Windows para nomes com emojis
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

def safe_print(msg):
    """Imprime evitando erro de encoding com emojis."""
    try:
        print(msg)
    except UnicodeEncodeError:
        print(msg.encode('ascii', 'replace').decode('ascii'))

BASE_DIR = Path(__file__).parent

def main():
    # Padrão: Nome (N).html onde N é número
    padrao = re.compile(r'^(.+)\s+\((\d+)\)\.html$')
    
    # Agrupar por nome base (sem o (N))
    grupos = defaultdict(list)  # base_name -> [(path, num), ...]
    
    for html_path in BASE_DIR.rglob('*.html'):
        if html_path.name.startswith('remover_') or html_path.name.startswith('renomear_'):
            continue
        match = padrao.match(html_path.name)
        if match:
            base_name = match.group(1).strip()
            num = int(match.group(2))
            grupos[base_name].append((html_path, num))
    
    removidos = 0
    renomeados = 0
    
    for base_name, arquivos in grupos.items():
        if len(arquivos) < 2:
            continue  # Só um arquivo, não é duplicata
        
        # Ordenar por número
        arquivos.sort(key=lambda x: x[1])
        
        # Manter o (1) ou o de menor número
        manter_path, manter_num = arquivos[0]
        excluir = arquivos[1:]
        
        # Excluir duplicatas
        for path, num in excluir:
            try:
                path.unlink()
                removidos += 1
                safe_print(f"  Removido: {path.name}")
            except Exception as e:
                safe_print(f"  ERRO ao remover {path.name}: {e}")
        
        # Renomear o mantido para remover (1)
        novo_nome = f"{base_name}.html"
        novo_path = manter_path.parent / novo_nome
        if novo_path != manter_path and not novo_path.exists():
            try:
                manter_path.rename(novo_path)
                renomeados += 1
                safe_print(f"  Renomeado: {manter_path.name} -> {novo_nome}")
            except Exception as e:
                safe_print(f"  ERRO ao renomear {manter_path.name}: {e}")
    
    print(f"\nConcluído!")
    print(f"  - Arquivos duplicados removidos: {removidos}")
    print(f"  - Arquivos renomeados (removido sufixo): {renomeados}")


if __name__ == '__main__':
    main()
