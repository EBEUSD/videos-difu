# -*- coding: utf-8 -*-
"""Arma arboles-navidad-mapa.html (el que se pega en el Sandbox de VTEX) a partir de la plantilla.
Versión "mapa": un mapa grande con los 10 árboles unidos por un recorrido dorado.

    python armar-html.py

- Las tiendas (nombre, marca, colores del arbolito, posición) se editan en TIENDAS, acá abajo.
- Se arman dos mapas: uno de escritorio (como la referencia, en 3 filas) y uno vertical para celular.
  En celular (<= 760 px) se muestra el vertical.
- Los arbolitos están dibujados en SVG (no son fotos), así el mapa pesa poco y se ve nítido.
- Los links pendientes (URLS vacías) quedan desactivados hasta completarlos.
"""
import base64
import html
import os
import re
from urllib.parse import quote

AQUI = os.path.dirname(os.path.abspath(__file__))
PLANTILLA = os.path.join(AQUI, "arboles-navidad-mapa.plantilla.html")
SALIDA = os.path.join(AQUI, "arboles-navidad-mapa.html")

NL = "\n"
ROJO, ORO, CREMA = "#730101", "#B08A3E", "#F2D9A6"

# PENDIENTE: completar cuando estén
URLS = {
    "elite": "https://elite.perfumeriasrouge.com/",   # suscripción al programa Elite
    "bases": "",   # bases y condiciones del sorteo
}

# Colores de cada arbolito: (copa, adornos, adornos 2, regalos). "linea" = árbol solo con contorno dorado.
ROJO_A = ("#B3141A", "#E3B85C", "#7A0A0E", "#C9A24F")
BLANCO = ("#EFE6DA", "#C9A24F", "#FFFFFF", "#B88A4A")
NEGRO = ("#231C1C", "#D4A64E", "#5A4A3A", "#B88A4A")
DORADO = ("#C9A04E", "#8A6420", "#F2D9A6", "#B88A4A")
VIOLETA = ("#4B2A6B", "#E3B85C", "#7E5AA0", "#C9A24F")

# Orden y ubicación (filas: 01-03, 04-05, 06-08). Patio Bullrich y Rouge Maison salieron: no tienen árbol.
# dk = centro de la etiqueta en el mapa de escritorio (1300 x 810). marca: lista de renglones.
# foto = archivo en ../img/tarjetas/ (sin extensión). Sin foto se dibuja el arbolito con sus colores.
TIENDAS = [
    dict(nombre="Alto Palermo", marca=["Árbol Rouge"], colores=ROJO_A, dk=(230, 232), destacada=True, mono=True, foto="alto-palermo"),
    dict(nombre="Alcorta", marca=["Iconic"], colores=BLANCO, dk=(595, 232), foto="alcorta"),
    dict(nombre="Alto Avellaneda", marca=["Azzaro"], colores=NEGRO, dk=(1000, 232), foto="alto-avellaneda"),
    dict(nombre="Devoto", marca=["Lendava"], colores=BLANCO, dk=(950, 460), foto="devoto"),
    dict(nombre="Dot", marca=["Zadig"], colores=ROJO_A, dk=(500, 460), foto="dot"),
    dict(nombre="Pilar", marca=["Versace"], colores=DORADO, dk=(230, 690), foto="pilar"),
    dict(nombre="Pozzi", marca=["Tommy"], colores=BLANCO, dk=(650, 690), foto="pozzi"),
    dict(nombre="Unicenter", marca=["Mugler"], colores=VIOLETA, dk=(1060, 690), foto="unicenter"),
]
# Recorrido de escritorio: sigue los números. Fila 1 de izquierda a derecha, baja por la derecha,
# fila 2 (04-05) de derecha a izquierda, baja por la izquierda y fila 3 de izquierda a derecha.
RECORRIDO_DK = list(range(len(TIENDAS)))

# Popup "ver en el mapa": muestra un Google Maps de verdad (embed sin API key) con la búsqueda "q".
# Las búsquedas están probadas: cada una cae en el local de Rouge (Pozzi va por dirección, por nombre no lo encuentra).
# Sin "q" (ubicación a confirmar) se muestra el croquis: posición x/y (viewBox 600x560) y lado del nombre.
MINI = {
    "Alto Palermo": dict(x=370, y=345, lado="i", q="Perfumerías Rouge Alto Palermo"),
    "Alcorta": dict(x=420, y=295, lado="d", q="Perfumerías Rouge Alcorta Shopping"),
    "Alto Avellaneda": dict(x=420, y=485, lado="d", q="Perfumerías Rouge Alto Avellaneda"),
    "Devoto": dict(x=230, y=300, lado="d", q="Perfumerías Rouge Devoto Shopping"),
    "Dot": dict(x=350, y=240, lado="d", q="Perfumerías Rouge DOT Baires"),
    "Pilar": dict(x=90, y=70, lado="d", q="Perfumerías Rouge Pilar"),
    "Pozzi": dict(x=425, y=388, lado="i", dir="Edificio Pozzi · Av. Santa Fe 1326, CABA", q="Perfumerías Rouge Av. Santa Fe 1326"),
    "Unicenter": dict(x=330, y=140, lado="d", q="Perfumerías Rouge Unicenter"),
}


# Interacción sin <script> (el Sandbox los borra; los atributos onclick quedan).
def js_abrir(i, left, top, cls):
    """Abre el popup de la tienda al lado de su etiqueta y la deja marcada; tocarla de nuevo lo cierra."""
    return ("var f=this.closest('.an-bigmap'),q=f.querySelector('#bmp%d'),o=this.classList.contains('on');"
            "[].forEach.call(f.querySelectorAll('.on'),function(x){x.classList.remove('on')});if(o)return;"
            "this.classList.add('on');q.style.left='%s%%';q.style.top='%s%%';q.className='bm-pop on %s';"
            "var g=q.querySelector('iframe');if(g)if(!g.getAttribute('src'))g.src=g.getAttribute('data-src')"
            % (i, f(left), f(top), cls))


JS_CERRAR = "[].forEach.call(this.closest('.an-bigmap').querySelectorAll('.on'),function(x){x.classList.remove('on')})"
JS_ESC = "if(event.key==='Escape')[].forEach.call(this.querySelectorAll('.on'),function(x){x.classList.remove('on')})"
JS_TECLA = "if(event.key==='Enter'||event.key===' '){event.preventDefault();this.onclick()}"


def parada(i, t, cx, cy, m, p, marco_args, arbol_args, abrir, hint):
    """Árbol + etiqueta de una tienda, como un botón: el hover lo levanta (CSS) y el click abre su popup."""
    h = m["h"] + (len(t["marca"]) - 1) * m["linea"]
    if FOTOS:
        fr = marco(i, cx, cy - h / 2 + marco_args[0], marco_args[1], marco_args[2], t, p, marco_args[3])
    else:
        fr = arbol(cx, cy - h / 2 + arbol_args[0], arbol_args[1], t["colores"], t.get("mono")).replace("{p}", p)
    # Pastilla "Ver en el mapa" sobre la base de la propia foto (no se cruza con los árboles de otra fila)
    yb = cy - h / 2 - 22
    pista = ('<g class="bm-hint"><rect x="%s" y="%s" width="136" height="24" rx="12" fill="%s" stroke="%s" stroke-width="1"/>'
             '<text x="%s" y="%s" text-anchor="middle" fill="%s" font-size="11" font-weight="600" letter-spacing="1.4">'
             'VER EN EL MAPA ›</text></g>' % (f(cx - 68), f(yb - 12), ROJO, CREMA, f(cx), f(yb + 4), CREMA)) if hint else ""
    return ('<g class="bm-stop" role="button" tabindex="0" aria-label="%s, %s: ver en el mapa" onclick="%s" onkeydown="%s">'
            '<g class="bm-fr">%s%s</g><g class="bm-pill">%s</g></g>'
            % (e(t["nombre"]), e(" ".join(t["marca"])), abrir, JS_TECLA, fr, pista, etiqueta(i + 1, t, cx, cy, m, p)))


def minimapa(i, t):
    """Mapa chico para el popup: las otras tiendas como puntitos y esta resaltada con su nombre."""
    mi = MINI[t["nombre"]]
    fill = ORO if t.get("destacada") or t["colores"] == "linea" else ROJO
    otros = "".join('<circle cx="%d" cy="%d" r="10" fill="#D9C2B0" stroke="#FFFFFF" stroke-width="3"/>'
                    % (MINI[o["nombre"]]["x"], MINI[o["nombre"]]["y"]) for o in TIENDAS if o is not t)
    lx = mi["x"] + 34 if mi["lado"] == "d" else mi["x"] - 34
    anchor = "start" if mi["lado"] == "d" else "end"
    return ('<svg viewBox="40 30 540 500" role="img" aria-label="Ubicación de %s en el mapa">'
            '<path d="M395 0 C420 110 450 210 478 290 C500 360 510 430 528 510 L540 560 L600 560 L600 0 Z" fill="#EBDCCF"/>'
            '<path d="M265 245 C320 215 400 225 452 262 C472 300 488 360 494 420 C450 450 360 450 300 420 C255 385 240 300 265 245 Z" '
            'fill="#F3E4D6" stroke="#D9BFA9" stroke-dasharray="4 5"/>'
            '<text x="330" y="400" fill="#A88573" font-size="18" letter-spacing="5">CABA</text>%s'
            '<circle cx="%d" cy="%d" r="40" fill="%s" opacity=".15"/>'
            '<circle cx="%d" cy="%d" r="23" fill="%s" stroke="#FFFFFF" stroke-width="4"/>'
            '<text x="%d" y="%d" text-anchor="middle" fill="#FFFFFF" font-size="19" font-weight="600">%02d</text>'
            '<text x="%d" y="%d" text-anchor="%s" fill="#2A0A0A" font-size="30" font-weight="700">%s</text></svg>'
            % (e(t["nombre"]), otros, mi["x"], mi["y"], fill, mi["x"], mi["y"], fill, mi["x"], mi["y"] + 7, i + 1,
               lx, mi["y"] + 10, anchor, e(t["nombre"])))


def popups():
    out = []
    for i, t in enumerate(TIENDAS):
        mi = MINI[t["nombre"]]
        if mi.get("q"):
            mapa_html = ('<iframe data-src="https://maps.google.com/maps?q=%s&amp;z=15&amp;output=embed" title="Mapa de Rouge %s" '
                         'loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe>' % (quote(mi["q"]), e(t["nombre"])))
            llegar = ('<a class="bm-pop-go" href="https://www.google.com/maps/dir/?api=1&amp;destination=%s" target="_blank" '
                      'rel="noopener">Cómo llegar →</a>' % quote(mi["q"]))
        else:
            mapa_html = minimapa(i, t)
            llegar = '<span class="bm-pop-addr">Ubicación a confirmar</span>'
        addr = '<span class="bm-pop-addr">%s</span>' % e(mi["dir"]) if mi.get("dir") else ""
        out.append('                    <div class="bm-pop" id="bmp%d" role="dialog" aria-label="%s en el mapa">'
                   '<div class="bm-pop-head"><span class="bm-pop-n">%02d</span><span class="bm-pop-t"><strong>%s</strong>'
                   '<span>%s</span></span><button type="button" class="bm-pop-x" aria-label="Cerrar" onclick="%s">×</button></div>'
                   '<div class="bm-pop-map">%s</div><div class="bm-pop-cap">%s%s</div></div>'
                   % (i, e(t["nombre"]), i + 1, e(t["nombre"]), e(" ".join(t["marca"])), JS_CERRAR, mapa_html, addr, llegar))
    return NL.join(out)


# True: fotos reales en un marco con forma de arco. False: todos los arbolitos dibujados.
FOTOS = True

ARBOLITO = ('<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" '
            'stroke-linejoin="round"><path d="M12 3 7 10h3l-4 6h12l-4-6h3z"/><path d="M12 16v5"/></svg>')


def e(s):
    return html.escape(s, quote=True)


def img_data(nombre):
    with open(os.path.join(AQUI, "..", "img", nombre + ".webp"), "rb") as f:
        return "data:image/webp;base64," + base64.b64encode(f.read()).decode("ascii")


def f(n):
    return ("%.1f" % n).rstrip("0").rstrip(".")


# ---------- dibujo ----------

def arbol(cx, base, s, colores, mono=False):
    """Arbolito de 3 pisos con adornos, estrella (o moño) y dos regalos. base = y donde apoya; s = escala."""
    def P(pts):
        return " ".join("%s,%s" % (f(cx + x * s), f(base + y * s)) for x, y in pts)
    pisos = [[(0, -122), (-29, -80), (29, -80)], [(0, -98), (-42, -50), (42, -50)], [(0, -72), (-57, -10), (57, -10)]]
    out = ['<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="url(#{p}glow)"/>' % (f(cx), f(base - 60 * s), f(80 * s), f(80 * s))]
    estrella = [(0, -142), (5, -131), (17, -131), (8, -124), (11, -112), (0, -119), (-11, -112), (-8, -124), (-17, -131), (-5, -131)]
    if colores == "linea":
        for pts in reversed(pisos):
            out.append('<polygon points="%s" fill="none" stroke="%s" stroke-width="%s" stroke-linejoin="round"/>'
                       % (P(pts), ORO, f(2.6 * s)))
        out.append('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-width="%s"/>'
                   % (f(cx), f(base - 10 * s), f(cx), f(base), ORO, f(2.6 * s)))
        out.append('<polygon points="%s" fill="none" stroke="%s" stroke-width="%s" stroke-linejoin="round"/>'
                   % (P(estrella), ORO, f(2.2 * s)))
        regalo = ("#8C5A3C", "#C9A24F")
    else:
        copa, orn, orn2, reg = colores
        out.append('<rect x="%s" y="%s" width="%s" height="%s" fill="#5A3A26"/>'
                   % (f(cx - 6 * s), f(base - 12 * s), f(12 * s), f(12 * s)))
        for pts in reversed(pisos):
            out.append('<polygon points="%s" fill="%s"/>' % (P(pts), copa))
            mitad = [pts[0], pts[2], ((pts[1][0] + pts[2][0]) / 2, pts[1][1])]
            out.append('<polygon points="%s" fill="#000" opacity=".13"/>' % P(mitad))
        bolas = [(-8, -100, 4.5), (9, -90, 4), (-18, -72, 5), (14, -66, 5), (-3, -60, 4), (-34, -40, 5.5),
                 (-12, -36, 5), (10, -42, 5.5), (30, -34, 5), (-40, -18, 5), (-20, -16, 5.5), (2, -20, 5),
                 (22, -16, 5.5), (42, -18, 4.5)]
        for k, (x, y, r) in enumerate(bolas):
            out.append('<circle cx="%s" cy="%s" r="%s" fill="%s"/>' % (f(cx + x * s), f(base + y * s), f(r * s), orn if k % 3 else orn2))
        if mono:  # moño rojo de terciopelo, como el árbol Rouge
            out.append('<path d="M%s %s c%s %s %s %s %s %s c%s %s %s %s %s %s Z" fill="#C8141C"/>' % (
                f(cx), f(base - 124 * s), f(-14 * s), f(-14 * s), f(-26 * s), f(-6 * s), f(-22 * s), f(6 * s),
                f(14 * s), f(-2 * s), f(18 * s), f(-4 * s), f(22 * s), f(-6 * s)))
            out.append('<path d="M%s %s c%s %s %s %s %s %s c%s %s %s %s %s %s Z" fill="#C8141C"/>' % (
                f(cx), f(base - 124 * s), f(14 * s), f(-14 * s), f(26 * s), f(-6 * s), f(22 * s), f(6 * s),
                f(-14 * s), f(-2 * s), f(-18 * s), f(-4 * s), f(-22 * s), f(-6 * s)))
            out.append('<circle cx="%s" cy="%s" r="%s" fill="#8E0A10"/>' % (f(cx), f(base - 124 * s), f(5 * s)))
        else:
            out.append('<polygon points="%s" fill="#E3B85C" stroke="#B08A3E" stroke-width="%s"/>' % (P(estrella), f(0.8 * s)))
        regalo = (reg, "#7A0A0E" if reg != "#7A0A0E" else CREMA)
    for x, y, w, h in ((-66, -24, 24, 24), (-44, -16, 16, 16), (40, -26, 26, 26)):
        out.append('<rect x="%s" y="%s" width="%s" height="%s" rx="%s" fill="%s"/>'
                   % (f(cx + x * s), f(base + y * s), f(w * s), f(h * s), f(1.5 * s), regalo[0]))
        out.append('<path d="M%s %sv%sM%s %sh%s" stroke="%s" stroke-width="%s"/>'
                   % (f(cx + (x + w / 2) * s), f(base + y * s), f(h * s), f(cx + x * s), f(base + (y + h / 2) * s),
                      f(w * s), regalo[1], f(2 * s)))
    return "".join(out)


def fotos_defs():
    """Las fotos van una sola vez (en un SVG oculto) y los dos mapas las reusan, así no pesan el doble."""
    # Patrón que se estira a la caja del marco (el marco tiene la misma proporción que las fotos, 243x312)
    syms = "".join('<pattern id="ft-%s" patternContentUnits="objectBoundingBox" width="1" height="1">'
                   '<image width="1" height="1" preserveAspectRatio="none" href="%s"/></pattern>' % (t["foto"], img_data("tarjetas/" + t["foto"]))
                   for t in TIENDAS if t.get("foto"))
    return '<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>%s</defs></svg>' % syms


def marco(i, cx, base, w, h, t, p, s_arbol):
    """Foto del árbol en un marco con forma de arco, apoyado sobre la etiqueta. Sin foto: el arbolito dibujado."""
    x0, y0 = cx - w / 2, base - h
    d = "M%s %sV%sA%s %s 0 0 1 %s %sV%sZ" % (f(x0), f(base), f(y0 + w / 2), f(w / 2), f(w / 2), f(x0 + w), f(y0 + w / 2), f(base))
    cid = "%sc%d" % (p, i)
    out = ['<clipPath id="%s"><path d="%s"/></clipPath>' % (cid, d),
           '<path d="%s" fill="#F6ECDF" filter="url(#%ssombra)"/>' % (d, p)]
    if t.get("foto"):
        out.append('<path d="%s" fill="url(#ft-%s)"/>' % (d, t["foto"]))
    else:
        out.append('<g clip-path="url(#%s)">%s</g>' % (cid, arbol(cx, base - 4, s_arbol, t["colores"], t.get("mono")).replace("{p}", p)))
    out.append('<path d="%s" fill="none" stroke="#C9A24F" stroke-width="3"/>' % d)
    return "".join(out)


def ancho_etiqueta(t, m):
    texto = max(len(t["nombre"]) * m["ch_nombre"], max(len(l) for l in t["marca"]) * m["ch_marca"])
    return texto + m["r"] * 2 + m["pad"] * 3


def etiqueta(n, t, cx, cy, m, p):
    """Etiqueta tipo píldora: número en círculo, nombre y marca (la destacada va en bordó)."""
    lineas = len(t["marca"])
    h = m["h"] + (lineas - 1) * m["linea"]
    w = ancho_etiqueta(t, m)
    x0, y0 = cx - w / 2, cy - h / 2
    dest = t.get("destacada")
    fondo = "url(#%spillr)" % p if dest else "url(#%spill)" % p
    c_nombre, c_marca = ("#FFFFFF", CREMA) if dest else ("#2A0A0A", ROJO)
    ncx = x0 + m["pad"] + m["r"]
    tx = ncx + m["r"] + m["pad"]
    ty = cy - (lineas - 1) * m["linea"] / 2 - m["sep"]
    out = ['<rect x="%s" y="%s" width="%s" height="%s" rx="%s" fill="%s" stroke="%s" stroke-width="1.5" filter="url(#%ssombra)"/>'
           % (f(x0), f(y0), f(w), f(h), f(min(h, m["h"]) / 2), fondo, "#E2C58F" if not dest else "#C9A24F", p),
           '<circle cx="%s" cy="%s" r="%s" fill="%s" stroke="%s" stroke-width="2"/>'
           % (f(ncx), f(cy), f(m["r"]), ROJO, CREMA),
           '<text x="%s" y="%s" text-anchor="middle" fill="#FFFFFF" font-size="%s" font-weight="600">%02d</text>'
           % (f(ncx), f(cy + m["r"] * 0.36), f(m["r"] * 0.82), n),
           '<text x="%s" y="%s" fill="%s" font-size="%s" font-weight="700">%s</text>'
           % (f(tx), f(ty), c_nombre, f(m["f_nombre"]), e(t["nombre"]))]
    for k, l in enumerate(t["marca"]):
        out.append('<text x="%s" y="%s" fill="%s" font-size="%s" letter-spacing="%s">%s</text>'
                   % (f(tx), f(ty + m["sep_marca"] + k * m["linea"]), c_marca, f(m["f_marca"]), f(m["f_marca"] * 0.08), e(l.upper())))
    return "".join(out)


def pin(x, y, s):
    return ('<g transform="translate(%s %s) scale(%s)"><path d="M0 0c-3-12-18-20-18-34a18 18 0 0 1 36 0c0 14-15 22-18 34z" '
            'fill="#8C2F1F" stroke="%s" stroke-width="2"/><circle cy="-34" r="7" fill="#FFFFFF"/></g>' % (f(x), f(y), f(s), CREMA))


def bezier_medio(a, c1, c2, b):
    return tuple(0.125 * a[i] + 0.375 * c1[i] + 0.375 * c2[i] + 0.125 * b[i] for i in (0, 1))


def defs(p):
    return ('<defs>'
            '<radialGradient id="%sfondo" cx="50%%" cy="45%%" r="75%%"><stop offset="0" stop-color="#FBF6F0"/>'
            '<stop offset="1" stop-color="#EEDFD0"/></radialGradient>'
            '<linearGradient id="%spill" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF"/>'
            '<stop offset="1" stop-color="#F6ECDF"/></linearGradient>'
            '<linearGradient id="%spillr" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9A0B12"/>'
            '<stop offset="1" stop-color="#5E0302"/></linearGradient>'
            '<radialGradient id="%sglow"><stop offset="0" stop-color="#F7D98A" stop-opacity=".45"/>'
            '<stop offset="1" stop-color="#F7D98A" stop-opacity="0"/></radialGradient>'
            '<filter id="%ssombra" x="-20%%" y="-30%%" width="140%%" height="180%%">'
            '<feDropShadow dx="0" dy="4" stdDeviation="6" flood-color="#7A4A2A" flood-opacity=".18"/></filter>'
            '<filter id="%sblur" x="-10%%" y="-10%%" width="120%%" height="120%%"><feGaussianBlur stdDeviation="5"/></filter>'
            '</defs>' % ((p,) * 6))


def recorrido(d, chispas, p, grosor):
    out = ['<path d="%s" fill="none" stroke="#F2C66A" stroke-width="%s" opacity=".55" filter="url(#%sblur)"/>' % (d, f(grosor * 4), p),
           '<path class="bm-dash" d="%s" fill="none" stroke="%s" stroke-width="%s" stroke-dasharray="9 9" stroke-linecap="round"/>'
           % (d, ORO, f(grosor))]
    for k, (x, y) in enumerate(chispas):
        out.append('<g class="bm-spark" style="animation-delay:%ss"><circle cx="%s" cy="%s" r="%s" fill="#FFE7A8" filter="url(#%sblur)"/>'
                   '<circle cx="%s" cy="%s" r="%s" fill="#FFFFFF"/></g>'
                   % (f(k * 0.37 % 2.4), f(x), f(y), f(grosor * 4), p, f(x), f(y), f(grosor * 1.2)))
    return "".join(out)


def mapa_dk():
    p, W, H = "dk", 1300, 810
    m = dict(h=66, linea=19, r=23, pad=13, f_nombre=21, f_marca=15, ch_nombre=11.6, ch_marca=11.2, sep=4, sep_marca=22)
    pts = [TIENDAS[i]["dk"] for i in RECORRIDO_DK]
    d = "M%s %s" % (f(pts[0][0]), f(pts[0][1]))
    chispas = []
    for k in range(1, len(pts)):
        a, b = pts[k - 1], pts[k]
        if abs(a[1] - b[1]) > 120:  # cambio de fila: curva por el costado
            lado = 1 if b[0] > 650 else -1
            borde = max(a[0], b[0]) + 190 if lado > 0 else min(a[0], b[0]) - 150
            c1, c2 = (borde, a[1]), (borde, b[1])
        else:
            dx, amp = b[0] - a[0], (-26 if k % 2 else 26)
            c1, c2 = (a[0] + dx * 0.4, a[1] + amp), (a[0] + dx * 0.6, b[1] - amp)
        d += " C%s %s %s %s %s %s" % (f(c1[0]), f(c1[1]), f(c2[0]), f(c2[1]), f(b[0]), f(b[1]))
        chispas.append(bezier_medio(a, c1, c2, b))
    calles = "".join('<path d="M%d %d L%d %d" stroke="#E4D3C2" stroke-width="1.2" opacity=".7"/>' % c for c in (
        (0, 120, 1300, 60), (0, 330, 1300, 300), (0, 540, 1300, 520), (0, 720, 1300, 760), (140, 0, 90, 780),
        (420, 0, 400, 780), (760, 0, 790, 780), (1090, 0, 1120, 780), (0, 0, 600, 780), (700, 0, 1300, 700)))
    fondo = ('<rect width="%d" height="%d" rx="28" fill="url(#%sfondo)" onclick="{CERRAR}"/>%s'
             '<path d="M930 0 C1040 60 1180 120 1300 300 L1300 0 Z" fill="#E9DCD0"/>'
             '<text x="1215" y="95" fill="#A88573" font-size="15" letter-spacing="6" text-anchor="middle" transform="rotate(38 1215 95)">RÍO DE LA PLATA</text>'
             '<text x="400" y="40" fill="#A88573" font-size="15" letter-spacing="7" text-anchor="middle">ZONA NORTE</text>'
             '<text x="510" y="392" fill="#A88573" font-size="15" letter-spacing="7" text-anchor="middle">CABA</text>'
             '<text x="40" y="798" fill="#A88573" font-size="15" letter-spacing="7">ZONA SUR</text>' % (W, H, p, calles))
    fondo = fondo.replace("{CERRAR}", JS_CERRAR)
    cuerpo = []
    for i, t in enumerate(TIENDAS):
        cx, cy = t["dk"]
        w = ancho_etiqueta(t, m)
        # popup al costado de la etiqueta (a la derecha en las de la izquierda y al revés); en la fila de abajo, subido
        lado, left = ("der", cx + w / 2) if cx < 780 else ("izq", cx - w / 2)
        cls = lado + (" arriba" if cy > 600 else "")
        cuerpo.append(parada(i, t, cx, cy, m, p, (10, 120, 154, 0.85), (6, 1.1),
                             js_abrir(i, left / W * 100, cy / H * 100, cls), True))
    a0, a9 = TIENDAS[0], TIENDAS[-1]
    cuerpo.append(pin(a0["dk"][0] - ancho_etiqueta(a0, m) / 2 + 4, a0["dk"][1] - 50, 1.1))
    cuerpo.append(pin(a9["dk"][0] + ancho_etiqueta(a9, m) / 2 - 8, a9["dk"][1] - 36, 1.1))
    return ('<svg class="an-bigmap-dk" viewBox="0 0 %d %d">%s%s%s%s</svg>'
            % (W, H, defs(p), fondo, recorrido(d, chispas, p, 2.6), "".join(cuerpo)))


def mapa_mb():
    """Vertical para celular: todas en orden, alternando izquierda y derecha."""
    p, W, paso, y0 = "mb", 390, 152, 165
    m = dict(h=56, linea=16, r=18, pad=10, f_nombre=16, f_marca=11.5, ch_nombre=9.1, ch_marca=8.7, sep=3, sep_marca=17)
    pos = []
    for i, t in enumerate(TIENDAS):
        w = ancho_etiqueta(t, m)
        x = max(w / 2 + 10, 118) if i % 2 == 0 else min(W - w / 2 - 10, 272)
        pos.append((x, y0 + i * paso))
    H = pos[-1][1] + 80
    d = "M%s %s" % (f(pos[0][0]), f(pos[0][1]))
    chispas = []
    for k in range(1, len(pos)):
        a, b = pos[k - 1], pos[k]
        c1, c2 = (a[0], a[1] + 75), (b[0], b[1] - 75)
        d += " C%s %s %s %s %s %s" % (f(c1[0]), f(c1[1]), f(c2[0]), f(c2[1]), f(b[0]), f(b[1]))
        chispas.append(bezier_medio(a, c1, c2, b))
    fondo = ('<rect width="%d" height="%d" rx="24" fill="url(#%sfondo)" onclick="{CERRAR}"/>'
             '<path d="M%d 0 C%d %d %d %d %d %d L%d 0 Z" fill="#E9DCD0"/>'
             '<text x="190" y="40" fill="#A88573" font-size="12" letter-spacing="5">ZONA NORTE</text>'
             '<text x="20" y="%d" fill="#A88573" font-size="12" letter-spacing="5">CABA</text>'
             '<text x="20" y="%d" fill="#A88573" font-size="12" letter-spacing="5">ZONA SUR</text>'
             % (W, H, p, W - 30, W - 10, H * 0.3, W - 40, H * 0.7, W, H, W, H * 0.45, H - 18))
    fondo = fondo.replace("{CERRAR}", JS_CERRAR)
    cuerpo = []
    for i, (t, (cx, cy)) in enumerate(zip(TIENDAS, pos)):
        h = m["h"] + (len(t["marca"]) - 1) * m["linea"]
        # en celular el popup se abre centrado, justo debajo de la etiqueta tocada
        cuerpo.append(parada(i, t, cx, cy, m, p, (8, 88, 112, 0.62), (5, 0.72),
                             js_abrir(i, 50, (cy + h / 2 + 8) / H * 100, "mb"), False))
    a0, a9 = TIENDAS[0], TIENDAS[-1]
    cuerpo.append(pin(pos[0][0] - ancho_etiqueta(a0, m) / 2 + 4, pos[0][1] - 40, 0.8))
    cuerpo.append(pin(pos[-1][0] + ancho_etiqueta(a9, m) / 2 - 8, pos[-1][1] - 30, 0.8))
    return ('<svg class="an-bigmap-mb" viewBox="0 0 %d %d">%s%s%s%s</svg>'
            % (W, H, defs(p), fondo, recorrido(d, chispas, p, 2.2), "".join(cuerpo)))


def mapa():
    return ('                <figure class="an-bigmap" aria-label="Mapa del recorrido de árboles Rouge" onkeydown="%s">' % JS_ESC + NL +
            ('                    ' + fotos_defs() + NL if FOTOS else '') +
            '                    ' + mapa_dk() + NL +
            '                    ' + mapa_mb() + NL +
            popups() + NL +
            '                </figure>')


def main():
    with open(PLANTILLA, encoding="utf-8") as fh:
        s = fh.read()

    s = s.replace("ESTA ES LA PLANTILLA. No se pega en el Sandbox: después de editarla correr",
                  "GENERADO por armar-html.py desde arboles-navidad-mapa.plantilla.html (no editar a mano). Para cambios:")
    s = s.replace("<!--MAPA-->", mapa())
    s = s.replace("<!--ARBOLITOS-->", NL.join("                        " + ARBOLITO for _ in TIENDAS))
    s = re.sub(r"\{\{img:([\w/-]+)\}\}", lambda mm: img_data(mm.group(1)), s)

    def link(mm):
        url = URLS.get(mm.group(1), "")
        if url:
            return 'href="%s" target="_top"' % e(url)
        return 'href="#" onclick="return false" aria-disabled="true"'
    s = re.sub(r'href="\{\{url:(\w+)\}\}" target="_top"', link, s)

    faltan = re.findall(r"\{\{[^}]+\}\}|<!--(?:MAPA|ARBOLITOS)-->", s)
    if faltan:
        raise SystemExit("Quedaron marcadores sin reemplazar: %s" % faltan)

    with open(SALIDA, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(s)
    print("OK %s (%d KB)" % (os.path.basename(SALIDA), len(s.encode("utf-8")) // 1024))
    pend = [k for k, v in URLS.items() if not v]
    if pend:
        print("Links pendientes (desactivados): " + ", ".join(pend))


if __name__ == "__main__":
    main()
