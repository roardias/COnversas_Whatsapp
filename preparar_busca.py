# -*- coding: utf-8 -*-
"""
Prepara o sistema de busca:
1. Adiciona IDs às mensagens nos arquivos HTML (para deep linking)
2. Cria o índice de busca (conversas_index.json)
3. Gera a página de busca (busca_conversas.html)

Execute antes de usar a busca.
"""

import re
import json
import sys
from pathlib import Path

BASE_DIR = Path(__file__).parent

def extrair_header(conteudo):
    """Extrai nome da conversa do header."""
    match = re.search(r'<em>([^<]*)</em>', conteudo)
    return match.group(1).strip() if match else "Conversa"

def adicionar_ids_mensagens(conteudo):
    """
    Adiciona id="m0", id="m1", etc. a cada mensagem (li) no HTML.
    Processa os li dentro do ul principal (após header).
    """
    mensagens = []
    msg_idx = [0]
    
    def processar_li(match):
        li_completo = match.group(0)
        body_match = re.search(r'<div class="message-body">(.*?)</div>', li_completo, re.DOTALL)
        texto = body_match.group(1).strip() if body_match else ""
        texto_limpo = re.sub(r'<[^>]+>', '', texto).replace('&nbsp;', ' ')
        date_match = re.search(r'<div class="date">([^<]*)</div>', li_completo)
        data = date_match.group(1).strip() if date_match else ""
        
        # Se já tem id (arquivo já processado), manter e extrair índice
        id_exist = re.search(r'\bid="(m\d+)"', li_completo)
        if id_exist:
            idx = int(id_exist.group(1)[1:])
            mensagens.append({"i": idx, "t": texto_limpo[:500], "d": data})
            return li_completo
        
        idx = msg_idx[0]
        msg_idx[0] += 1
        li_com_id = re.sub(r'^<li\s+', f'<li id="m{idx}" ', li_completo, count=1)
        mensagens.append({"i": idx, "t": texto_limpo[:500], "d": data})
        return li_com_id
    
    # Substituir cada <li class="...">...</li> ou <li id="mN" class="...">...</li>
    novo_conteudo = re.sub(
        r'<li(?:\s+id="m\d+")?\s+class="[^"]*"[^>]*>.*?</li>',
        processar_li,
        conteudo,
        flags=re.DOTALL
    )
    
    return novo_conteudo, mensagens

def processar_arquivo(html_path, rel_path):
    """Processa um arquivo HTML: adiciona IDs e retorna dados para o índice."""
    try:
        with open(html_path, 'r', encoding='utf-8') as f:
            conteudo = f.read()
    except Exception as e:
        print(f"  Erro ao ler {html_path.name}: {e}")
        return None
    
    nome = extrair_header(conteudo)
    novo_conteudo, mensagens = adicionar_ids_mensagens(conteudo)
    
    if novo_conteudo != conteudo:
        try:
            with open(html_path, 'w', encoding='utf-8') as f:
                f.write(novo_conteudo)
        except Exception as e:
            print(f"  Erro ao gravar {html_path.name}: {e}")
    
    return {
        "f": rel_path.replace("\\", "/"),
        "n": nome,
        "m": mensagens
    }

def main():
    print("Preparando sistema de busca...\n")
    
    html_files = [f for f in BASE_DIR.rglob('*.html') 
                  if not f.name.startswith(('renomear_', 'remover_', 'preparar_', 'busca_'))
                  and f.name not in ('index.html', 'busca_conversas.html')]
    
    indice = []
    processados = 0
    
    for html_path in sorted(html_files):
        rel_path = html_path.relative_to(BASE_DIR)
        resultado = processar_arquivo(html_path, str(rel_path))
        if resultado and resultado["m"]:
            indice.append(resultado)
            processados += 1
            if processados % 20 == 0:
                print(f"  Processados: {processados} conversas...")
    
    # Salvar índice
    index_path = BASE_DIR / "conversas_index.json"
    with open(index_path, 'w', encoding='utf-8') as f:
        json.dump(indice, f, ensure_ascii=False, indent=0)
    
    print(f"\n  Conversas indexadas: {len(indice)}")
    print(f"  Índice salvo em: {index_path.name}")
    
    # Gerar página de busca
    gerar_pagina_busca()

def gerar_pagina_busca():
    """Gera busca_conversas.html com a interface de busca (funciona local e online)."""
    index_path = BASE_DIR / "conversas_index.json"
    with open(index_path, 'r', encoding='utf-8') as f:
        indice = json.load(f)
    
    # Índice embutido para funcionar com file:// e em qualquer hospedagem
    indice_js = json.dumps(indice, ensure_ascii=False).replace('</', '<\\/')
    
    html = '''<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Busca em Conversas WhatsApp</title>
    <base href="./">
    <style>
        * { box-sizing: border-box; }
        body {
            font-family: "Segoe UI", system-ui, sans-serif;
            background: #0c1317;
            color: #e9edef;
            margin: 0;
            padding: 20px;
            min-height: 100vh;
        }
        .container {
            max-width: 800px;
            margin: 0 auto;
        }
        h1 {
            color: #00a884;
            font-size: 1.5rem;
            margin-bottom: 20px;
        }
        .busca-box {
            background: #202c33;
            border-radius: 12px;
            padding: 16px;
            margin-bottom: 24px;
        }
        .busca-input {
            width: 100%;
            padding: 14px 20px;
            font-size: 16px;
            border: none;
            border-radius: 8px;
            background: #2a3942;
            color: #e9edef;
        }
        .busca-input::placeholder { color: #8696a0; }
        .busca-input:focus {
            outline: 2px solid #00a884;
        }
        .stats {
            color: #8696a0;
            font-size: 13px;
            margin-top: 12px;
        }
        .resultados {
            display: flex;
            flex-direction: column;
            gap: 12px;
        }
        .resultado {
            background: #202c33;
            border-radius: 12px;
            overflow: hidden;
            border-left: 4px solid #00a884;
        }
        .resultado-header {
            padding: 12px 16px;
            background: #111b21;
            font-weight: 600;
            color: #00a884;
        }
        .resultado-msg {
            padding: 12px 16px;
            cursor: pointer;
            border-bottom: 1px solid #2a3942;
            transition: background 0.15s;
        }
        .resultado-msg:hover {
            background: #2a3942;
        }
        .resultado-msg:last-child { border-bottom: none; }
        .resultado-msg .snippet {
            color: #e9edef;
            font-size: 14px;
            line-height: 1.5;
        }
        .resultado-msg .data {
            color: #8696a0;
            font-size: 12px;
            margin-top: 4px;
        }
        .resultado-msg .highlight {
            background: rgba(0, 168, 132, 0.4);
            padding: 0 2px;
            border-radius: 2px;
        }
        .sem-resultados {
            text-align: center;
            color: #8696a0;
            padding: 40px;
        }
        .loading { opacity: 0.6; }
    </style>
</head>
<body>
    <div class="container">
        <h1>🔍 Busca em Conversas WhatsApp</h1>
        
        <div class="busca-box">
            <input type="text" class="busca-input" id="busca" placeholder="Digite uma palavra ou frase para buscar..." autofocus>
            <div class="stats" id="stats">0 conversas indexadas</div>
        </div>
        
        <div class="resultados" id="resultados"></div>
    </div>

    <script>
        const INDICE = ''' + indice_js + ''';
        
        const buscaEl = document.getElementById('busca');
        const resultadosEl = document.getElementById('resultados');
        const statsEl = document.getElementById('stats');
        
        statsEl.textContent = INDICE.length + ' conversas indexadas. Digite para buscar.';
        
        function highlight(texto, termo) {
            if (!termo) return escapeHtml(texto);
            const r = new RegExp('(' + escapeRegex(termo) + ')', 'gi');
            return escapeHtml(texto).replace(r, '<span class="highlight">$1</span>');
        }
        
        function escapeHtml(s) {
            const div = document.createElement('div');
            div.textContent = s;
            return div.innerHTML;
        }
        
        function escapeRegex(s) {
            return s.replace(/[.*+?^${}()|[\\]\\\\]/g, '\\\\$&');
        }
        
        function snippet(texto, termo, tam) {
            if (!texto) return '';
            const i = termo ? texto.toLowerCase().indexOf(termo.toLowerCase()) : 0;
            const inicio = Math.max(0, (i >= 0 ? i : 0) - tam);
            let s = texto.substring(inicio, inicio + tam * 2);
            if (inicio > 0) s = '...' + s;
            if (inicio + tam * 2 < texto.length) s = s + '...';
            return s;
        }
        
        function buscar() {
            const termo = buscaEl.value.trim().toLowerCase();
            resultadosEl.innerHTML = '';
            
            if (INDICE.length === 0) {
                resultadosEl.innerHTML = '<div class="sem-resultados">Carregando índice...</div>';
                return;
            }
            if (termo.length < 2) {
                resultadosEl.innerHTML = '<div class="sem-resultados">Digite pelo menos 2 caracteres para buscar.</div>';
                return;
            }
            
            const matches = [];
            for (const conv of INDICE) {
                for (const msg of conv.m) {
                    if (msg.t && msg.t.toLowerCase().includes(termo)) {
                        matches.push({
                            conv,
                            msg,
                            pos: msg.t.toLowerCase().indexOf(termo)
                        });
                    }
                }
            }
            
            if (matches.length === 0) {
                resultadosEl.innerHTML = '<div class="sem-resultados">Nenhuma mensagem encontrada para "' + escapeHtml(termo) + '".</div>';
                return;
            }
            
            // Agrupar por conversa
            const porConv = {};
            for (const m of matches) {
                const k = m.conv.f;
                if (!porConv[k]) porConv[k] = { conv: m.conv, msgs: [] };
                porConv[k].msgs.push(m);
            }
            
            let html = '';
            for (const f in porConv) {
                const { conv, msgs } = porConv[f];
                const urlBase = conv.f.split('/').map(encodeURIComponent).join('/');
                html += '<div class="resultado">';
                html += '<div class="resultado-header">' + escapeHtml(conv.n) + ' (' + msgs.length + ' resultado' + (msgs.length > 1 ? 's' : '') + ')</div>';
                for (const { msg } of msgs.slice(0, 10)) {
                    const url = urlBase + '#m' + msg.i;
                    const snip = snippet(msg.t, termo, 40);
                    html += '<a href="' + url + '" class="resultado-msg" target="_blank">';
                    html += '<div class="snippet">' + highlight(snip, termo) + '</div>';
                    html += '<div class="data">' + escapeHtml(msg.d) + '</div>';
                    html += '</a>';
                }
                if (msgs.length > 10) {
                    html += '<div class="resultado-msg" style="color:#8696a0;cursor:default">+ ' + (msgs.length - 10) + ' mais nesta conversa</div>';
                }
                html += '</div>';
            }
            
            resultadosEl.innerHTML = html;
            statsEl.textContent = matches.length + ' resultado(s) em ' + Object.keys(porConv).length + ' conversa(s)';
        }
        
        buscaEl.addEventListener('input', buscar);
        buscaEl.addEventListener('keydown', e => { if (e.key === 'Enter') buscar(); });
    </script>
</body>
</html>'''
    
    for nome in ["index.html", "busca_conversas.html"]:
        output_path = BASE_DIR / nome
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html)
        print(f"  Página de busca: {nome}")

if __name__ == '__main__':
    main()
