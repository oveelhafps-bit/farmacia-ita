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

# pedido: sem a aba de receita, começa na lista
troca(r'<button type="button" role="tab" aria-controls="painel-pedido" class="aba" data-m="receita" aria-selected="true">Tenho receita</button>', '', regex=True)
troca('class="aba" data-m="lista" aria-selected="false">', 'class="aba" data-m="lista" aria-selected="true">')
troca('.tabs{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));', '.tabs{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));')
troca('<label id="campo2" hidden>', '<label id="campo2">')
troca('Tenho uma receita e quero um orçamento. Vou mandar a foto agora.</span>', 'Quero um orçamento desta lista:</span>')
troca('let modo="receita";', 'let modo="lista";')
troca('Item e quantidade. Ex.: 2 caixas de dipirona 500mg', 'Item e quantidade. Ex.: fralda G, protetor solar 50', n=2)

# seção "Pedido em três toques" (receita e remédio controlado)
troca(r'<section class="white sec">\s*<div class="wrap steps-grid">.*?</section>\s*', '', regex=True)
# cartão de medicamentos do catálogo
troca(r'<a class="cat" href="[^"]*"><span class="ic"[^>]*><svg[^>]*>.*?</svg></span><b>Medicamentos e genéricos</b>.*?</a>\s*', '', regex=True)
# pergunta sobre remédio controlado
troca(r'\["Dá para pedir remédio controlado\?","[^"]*"\],', '', regex=True)

# pedidos que vêm do anúncio chegam marcados no WhatsApp da loja
troca(' $("previa").textContent=msg;const ok=', ' msg+=" (vi no Google)";$("previa").textContent=msg;const ok=')
s = re.sub(r'(href="https://wa\.me/5511987656046\?text=)([^"]+?)(")', lambda m: m.group(1)+m.group(2)+'%20(vi%20no%20Google)'+m.group(3), s)
s = s.replace('href="https://wa.me/5511987656046"', 'href="https://wa.me/5511987656046?text=Ol%C3%A1!%20Vi%20no%20Google%20e%20quero%20fazer%20um%20pedido."')
s = s.replace('"Olá! Quero a oferta: "+o.nome+" por R$ "+brl(o.preco)+"."', '"Olá! Quero a oferta: "+o.nome+" por R$ "+brl(o.preco)+". (vi no Google)"')

saida = RAIZ / "farmacia-grimaldi" / "index.html"
saida.parent.mkdir(exist_ok=True)
saida.write_text(s, encoding="utf-8")
for palavra in ["receita original", "Tenho receita", "controlado", "Medicamentos e genéricos", "Fotografou"]:
    if palavra in s:
        sys.exit(f"Sobrou '{palavra}' na página dos anúncios.")
print("ok:", saida.relative_to(RAIZ))
