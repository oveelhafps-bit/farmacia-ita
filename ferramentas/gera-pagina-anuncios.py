#!/usr/bin/env python3
"""Gera farmacia-grimaldi/index.html (página dos anúncios do Google) a partir do index.html.

A página dos anúncios é o mesmo site, sem as partes que fazem o Google tratar a loja como
"farmácia online de remédios com receita": a aba e a seção de receita, o cartão de
medicamentos e a pergunta sobre remédio controlado. Rode de novo sempre que mudar o index.html:

    python3 ferramentas/gera-pagina-anuncios.py
"""
import pathlib, re, sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent
s = (RAIZ / "index.html").read_text(encoding="utf-8")


def troca(antigo, novo, n=1, regex=False):
    global s
    achados = len(re.findall(antigo, s, flags=re.S)) if regex else s.count(antigo)
    if achados != n:
        sys.exit(f"Não achei exatamente {n}x: {antigo[:70]!r} (achei {achados}). Atualize este script.")
    s = re.sub(antigo, novo, s, flags=re.S) if regex else s.replace(antigo, novo)


# cabeçalho: não aparece no Google orgânico e aponta para a página principal
troca('<title>Drogaria Ita Farma – remédio em casa no Jardim Grimaldi</title>',
      '<title>Drogaria Ita Farma – farmácia no Jardim Grimaldi com entrega</title>\n<meta name="robots" content="noindex">')
# arquivos ficam uma pasta acima
troca('href="icone.svg"', 'href="../icone.svg"')
troca('href="icone.png"', 'href="../icone.png"')
troca('src="fachada.jpg" srcset="fachada-800.jpg 800w, fachada.jpg 1400w"',
      'src="../fachada.jpg" srcset="../fachada-800.jpg 800w, ../fachada.jpg 1400w"')

# título e texto do topo sem falar de receita
troca(r'<h1 class="display h1">.*?</h1>',
      '<h1 class="display h1"><span class="word">Farmácia</span><span>do bairro, com</span><span>entrega em casa</span><span>em até 2 horas.</span></h1>',
      regex=True)
troca(r'<p class="lead">Fotografou a receita.*?</p>',
      '<p class="lead">Peça pelo WhatsApp e o motoboy da loja entrega no Jardim Grimaldi, Vila Portuguesa, Sapopemba e arredores. Higiene, beleza, bebê e muito mais.</p>',
      regex=True)

# pedido: sem o botão de receita
troca(r'<a id="rx" [^>]*>.*?</a>', '', regex=True)

# seção "Pedido em três toques" (receita e remédio controlado)
troca(r'<section class="white sec">\s*<div class="wrap steps-grid">.*?</section>\s*', '', regex=True)
# cartão de medicamentos do catálogo
troca(r'<a class="cat" href="[^"]*"><span class="ic"[^>]*><svg[^>]*>.*?</svg></span><b>Medicamentos e genéricos</b>.*?</a>\s*', '', regex=True)
# pergunta sobre remédio controlado
troca(r'\["Dá para pedir remédio controlado\?","[^"]*"\],', '', regex=True)

# pedidos que vêm do anúncio chegam marcados no WhatsApp da loja
troca(' $("previa").textContent=msg;$("link").href=', ' msg+=" (vi no Google)";$("previa").textContent=msg;$("link").href=')
troca('<span id="previa">Olá! Quero fazer um pedido.</span>', '<span id="previa">Olá! Quero fazer um pedido. (vi no Google)</span>')
s = re.sub(r'(href="https://wa\.me/5511987656046\?text=)([^"]+?)(")', lambda m: m.group(1)+m.group(2)+'%20(vi%20no%20Google)'+m.group(3), s)
s = s.replace('href="https://wa.me/5511987656046"', 'href="https://wa.me/5511987656046?text=Ol%C3%A1!%20Vi%20no%20Google%20e%20quero%20fazer%20um%20pedido."')
s = s.replace('"Olá! Quero a oferta: "+o.nome+" por R$ "+brl(o.preco)+"."', '"Olá! Quero a oferta: "+o.nome+" por R$ "+brl(o.preco)+". (vi no Google)"')

# --- sem remédio de receita (exigência do Google para farmácia sem certificação) ---
troca(r'<meta name="description" content="[^"]*">',
      '<meta name="description" content="Drogaria Ita Farma no Jardim Grimaldi, São Paulo. Peça pelo WhatsApp com entrega por motoboy em até 2 horas: higiene, beleza, bebê e farmacêutico no balcão.">', regex=True)
troca(r'<meta property="og:title" content="[^"]*">',
      '<meta property="og:title" content="Drogaria Ita Farma – farmácia do bairro com entrega">', regex=True)
# Farmácia Popular (remédios do programa pedem receita): menu, atalho, cartão, seção e pergunta
s = re.sub(r'<a href="#popular">Farmácia Popular</a>', '', s)
troca(r'<div class="mini">\s*</div>', '', regex=True)
troca(r'<a class="cat hot" href="#popular">.*?</a>\s*', '', regex=True)
troca(r'<section class="dark sec" id="popular">.*?</section>\s*', '', regex=True)
troca(r'\["Como funciona o Farmácia Popular\?","[^"]*"\],', '', regex=True)
troca(r'<span class="chip"><svg(?:(?!</span>).)*?</svg>Farmácia Popular</span>\s*', '', regex=True)
# injetáveis pedem receita
troca(r'<li><svg[^>]*>(?:(?!</li>).)*?<b>Aplicação de injetáveis</b></li>\s*', '', regex=True)
troca('Sem agendar. Para injetáveis, traga a receita.', 'Sem agendar, é só chegar.')
troca('Tira dúvidas sobre remédios, genéricos e interações, no balcão ou pelo WhatsApp.', 'Tira dúvidas no balcão ou pelo WhatsApp.')

saida = RAIZ / "farmacia-grimaldi" / "index.html"
saida.parent.mkdir(exist_ok=True)
saida.write_text(s, encoding="utf-8")
for palavra in [" receita", "Receita", "controlado", "Medicamentos e genéricos", "Fotografou", "injet", "Farmácia Popular", "remédio", "Remédio", "remédios"]:
    if palavra in s:
        sys.exit(f"Sobrou '{palavra}' na página dos anúncios.")
print("ok:", saida.relative_to(RAIZ))
