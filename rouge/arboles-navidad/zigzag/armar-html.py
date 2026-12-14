# -*- coding: utf-8 -*-
"""Arma arboles-navidad-zigzag.html (el que se pega en el Sandbox de VTEX) a partir de la plantilla. v2: recorrido en zigzag.

    python armar-html.py

- Las tiendas (nombre, marca, foto, dirección, posición en el mapa) se editan en TIENDAS, acá abajo.
- Las fotos van embebidas en base64 desde img/ (WebP), así el HTML funciona solo.
- Los links pendientes (URLS vacías) quedan desactivados hasta completarlos.
- Cada fila muestra siempre su mapa. Las filas aparecen al scrollear (ver REVEAL; el Sandbox borra los <script>, los atributos no).
"""
import base64
import html
import math
import os
import re
from urllib.parse import quote

AQUI = os.path.dirname(os.path.abspath(__file__))
PLANTILLA = os.path.join(AQUI, "arboles-navidad-zigzag.plantilla.html")
SALIDA = os.path.join(AQUI, "arboles-navidad-zigzag.html")

ORO, ROJO = "#B08A3E", "#730101"
NL = "\n"

# PENDIENTE: completar cuando estén
URLS = {
    "elite": "",   # suscripción al programa Elite
    "bases": "",   # bases y condiciones del sorteo
}

# x, y: posición del pin en el mapa (viewBox 600x560). lado: de qué lado va el nombre en el minimapa ("i" / "d")
# foto: archivo en img/tarjetas/ sin extensión ("" = placeholder "Foto pendiente"). nota: texto ocre debajo de la marca
# dir: dirección que se muestra debajo del minimapa (opcional). maps: búsqueda para "Cómo llegar" (si falta, usa
#      "Rouge <nombre> Buenos Aires"). sin_ubicacion=True: no muestra "Cómo llegar" (ubicación a confirmar)
TIENDAS = [
    dict(nombre="Alto Palermo", marca="Árbol Rouge", foto="alto-palermo", x=370, y=345, lado="i", rouge=True),
    dict(nombre="Alcorta", marca="Iconic", foto="alcorta", x=420, y=295, lado="d"),
    dict(nombre="Alto Avellaneda", marca="Azzaro", foto="alto-avellaneda", x=420, y=485, lado="d"),
    dict(nombre="Devoto", marca="Lendava", foto="devoto", x=230, y=300, lado="d"),
    dict(nombre="Dot", marca="Zadig", foto="dot", x=350, y=240, lado="d"),
    dict(nombre="Patio Bullrich", marca="A definir", foto="", x=445, y=345, lado="d", nota="Marca TBC"),
    dict(nombre="Pilar", marca="Versace", foto="pilar", x=90, y=70, lado="d"),
    dict(nombre="Pozzi", marca="Tommy", foto="pozzi", x=425, y=388, lado="i",
         dir="Edificio Pozzi · Av. Santa Fe 1326, CABA", maps="Av. Santa Fe 1326, CABA"),
    dict(nombre="Rouge Maison", marca="Árbol Rouge Maison", foto="", x=468, y=425, lado="i", rouge=True,
         nota="Ubicación y foto TBC", sin_ubicacion=True),
    dict(nombre="Unicenter", marca="Mugler", foto="", x=330, y=140, lado="d", nota="Foto pendiente"),
]

ARBOLITO = ('<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" '
            'stroke-linejoin="round"><path d="M12 3 7 10h3l-4 6h12l-4-6h3z"/><path d="M12 16v5"/></svg>')
# Aparición al scrollear: cada fila (tarjeta + mapa + pasitos) entra cuando llega a la pantalla.
# El Sandbox borra los <script>, así que arranca desde el onerror de una imagen vacía (y un <svg onload> de respaldo).
# Solo oculta las filas si el JS corrió (.rv); si en 2,5 s el observer no respondió, muestra todo.
REVEAL = ("var a=document.querySelector('.an');if(!a||a.classList.contains('rv')||!window.IntersectionObserver"
          "||(window.matchMedia?matchMedia('(prefers-reduced-motion: reduce)').matches:0))return;"
          "var r=document.querySelectorAll('.zz-row'),f=0;a.classList.add('rv');"
          "var o=new IntersectionObserver(function(es){f=1;es.forEach(function(x){if(x.isIntersecting){"
          "x.target.classList.add('in');o.unobserve(x.target)}})},{threshold:0.12});"
          "Array.prototype.forEach.call(r,function(x){o.observe(x)});"
          "setTimeout(function(){if(!f)Array.prototype.forEach.call(r,function(x){x.classList.add('in')})},2500)")


def e(s):
    return html.escape(s, quote=True)


def img_data(ruta):
    with open(os.path.join(AQUI, "..", "img", ruta + ".webp"), "rb") as f:
        return "data:image/webp;base64," + base64.b64encode(f.read()).decode("ascii")


def minimapa(i, t):
    """Mapa chico de una tienda: las otras como puntitos y esta resaltada con su nombre."""
    fill = ORO if t.get("rouge") else ROJO
    otros = "".join('<circle cx="%d" cy="%d" r="7" fill="#D9C2B0" stroke="#FFFFFF" stroke-width="2"/>' % (o["x"], o["y"])
                    for j, o in enumerate(TIENDAS) if j != i)
    lx = t["x"] + 26 if t["lado"] == "d" else t["x"] - 26
    anchor = "start" if t["lado"] == "d" else "end"
    return (
        '<svg viewBox="40 30 540 500" role="img" aria-label="Ubicación de %s en el mapa">'
        '<path d="M395 0 C420 110 450 210 478 290 C500 360 510 430 528 510 L540 560 L600 560 L600 0 Z" fill="#EBDCCF"/>'
        '<path d="M265 245 C320 215 400 225 452 262 C472 300 488 360 494 420 C450 450 360 450 300 420 C255 385 240 300 265 245 Z" '
        'fill="#F3E4D6" stroke="#D9BFA9" stroke-dasharray="4 5"/>'
        '<text x="330" y="395" fill="#A88573" font-size="12" letter-spacing="4">CABA</text>%s'
        '<circle cx="%d" cy="%d" r="30" fill="%s" opacity=".15"/>'
        '<circle cx="%d" cy="%d" r="16" fill="%s" stroke="#FFFFFF" stroke-width="3"/>'
        '<text x="%d" y="%d" text-anchor="middle" fill="#FFFFFF" font-size="13" font-weight="600">%02d</text>'
        '<text class="zz-lbl" x="%d" y="%d" text-anchor="%s" fill="#2A0A0A" font-size="17" font-weight="600">%s</text></svg>'
        % (e(t["nombre"]), otros, t["x"], t["y"], fill, t["x"], t["y"], fill, t["x"], t["y"] + 5, i + 1,
           lx, t["y"] + 6, anchor, e(t["nombre"])))


def pasitos(desde_izq):
    """Huellas doradas en curva desde la tarjeta de esta fila hasta la de la siguiente (viewBox 1000x150)."""
    x0, x1 = (250, 750) if desde_izq else (750, 250)
    p0, c1, c2, p1 = (x0, 0), (x0, 95), (x1, 55), (x1, 150)
    out, n = [], 13
    for k in range(1, n):
        t = k / n
        u = 1 - t
        x = u ** 3 * p0[0] + 3 * u * u * t * c1[0] + 3 * u * t * t * c2[0] + t ** 3 * p1[0]
        y = u ** 3 * p0[1] + 3 * u * u * t * c1[1] + 3 * u * t * t * c2[1] + t ** 3 * p1[1]
        dx = 3 * u * u * (c1[0] - p0[0]) + 6 * u * t * (c2[0] - c1[0]) + 3 * t * t * (p1[0] - c2[0])
        dy = 3 * u * u * (c1[1] - p0[1]) + 6 * u * t * (c2[1] - c1[1]) + 3 * t * t * (p1[1] - c2[1])
        ln = math.hypot(dx, dy) or 1
        lado = 1 if k % 2 else -1
        out.append('<g style="transition-delay:%.2fs" transform="translate(%d %d) rotate(%d)"><ellipse rx="9" ry="5"/>'
                   '<circle cx="-11" r="3.5"/></g>'
                   % (0.45 + k * 0.07, round(x + (-dy / ln) * 8 * lado), round(y + (dx / ln) * 8 * lado),
                      round(math.degrees(math.atan2(dy, dx)))))
    return ('<div class="zz-steps" aria-hidden="true"><svg viewBox="0 0 1000 150" fill="#B08A3E" opacity=".9">%s</svg></div>'
            '<div class="zz-steps-mb" aria-hidden="true"><span></span><span></span><span></span><span></span></div>'
            % "".join(out))


def filas():
    out = []
    for i, t in enumerate(TIENDAS):
        izq = i % 2 == 0
        lado_card, lado_mapa = ("zz-l", "zz-r") if izq else ("zz-r", "zz-l")
        fill = ORO if t.get("rouge") else ROJO
        if t["foto"]:
            foto = ('<img class="zz-img" src="%s" width="168" height="216" loading="lazy" alt="Árbol %s en %s">'
                    % (img_data("tarjetas/" + t["foto"]), e(t["marca"]), e(t["nombre"])))
        else:
            foto = ('<div class="zz-img zz-ph" aria-hidden="true"><svg width="36" height="36" viewBox="0 0 24 24" fill="none" '
                    'stroke="currentColor" stroke-width="1.4" stroke-linejoin="round"><path d="M12 3 7 10h3l-4 6h12l-4-6h3z"/>'
                    '<path d="M12 16v5"/></svg><span>Foto<br>pendiente</span></div>')
        nota = '<span class="zz-note">%s</span>' % e(t["nota"]) if t.get("nota") else ""
        if t.get("sin_ubicacion"):
            llegar = '<span class="zz-addr">Ubicación a confirmar</span>'
        else:
            q = t.get("maps") or ("Rouge " + t["nombre"] + " Buenos Aires")
            llegar = ('<a class="zz-go" href="https://www.google.com/maps/search/?api=1&amp;query=%s" target="_blank" '
                      'rel="noopener">Cómo llegar →</a>' % quote(q))
        addr = '<span class="zz-addr">%s</span>' % e(t["dir"]) if t.get("dir") else ""
        out.append(
            '                    <div class="zz-row">\n'
            '                        <article class="zz-card %s">%s<div class="zz-txt">'
            '<span class="zz-n" style="color:%s">%02d</span><span class="zz-name">%s</span>'
            '<span class="zz-brand">%s</span>%s</div></article>\n'
            '                        <div class="zz-side %s"><figure class="zz-map">%s'
            '<figcaption class="zz-cap">%s%s</figcaption></figure></div>\n'
            '                        %s\n'
            '                    </div>'
            % (lado_card, foto, fill, i + 1, e(t["nombre"]), e(t["marca"]), nota,
               lado_mapa, minimapa(i, t), addr, llegar,
               pasitos(izq) if i < len(TIENDAS) - 1 else ""))
    return NL.join(out)


def arranque():
    # Sin escapar: el código no lleva comillas dobles, & ni <, así el editor lo lee como JS válido
    assert not any(c in REVEAL for c in '"&<'), "REVEAL no puede tener comillas dobles, & ni <"
    js = REVEAL
    return ('                    <img src="data:," alt="" width="1" height="1" hidden onerror="%s">\n'
            '                    <svg width="0" height="0" style="position:absolute" aria-hidden="true" onload="%s"></svg>'
            % (js, js))


def main():
    with open(PLANTILLA, encoding="utf-8") as f:
        s = f.read()

    s = s.replace("ESTA ES LA PLANTILLA. No se pega en el Sandbox: después de editarla correr",
                  "GENERADO por armar-html.py desde arboles-navidad-zigzag.plantilla.html (no editar a mano). Para cambios:")
    s = s.replace("<!--ZIGZAG-->", filas())
    s = s.replace("<!--REVEAL-->", arranque())
    s = s.replace("<!--ARBOLITOS-->", NL.join("                        " + ARBOLITO for _ in TIENDAS))
    s = re.sub(r"\{\{img:([\w/-]+)\}\}", lambda m: img_data(m.group(1)), s)

    def link(m):
        url = URLS.get(m.group(1), "")
        if url:
            return 'href="%s" target="_top"' % e(url)
        return 'href="#" onclick="return false" aria-disabled="true"'
    s = re.sub(r'href="\{\{url:(\w+)\}\}" target="_top"', link, s)

    faltan = re.findall(r"\{\{[^}]+\}\}|<!--(?:ZIGZAG|ARBOLITOS|REVEAL)-->", s)
    if faltan:
        raise SystemExit("Quedaron marcadores sin reemplazar: %s" % faltan)

    with open(SALIDA, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)
    print("OK %s (%d KB)" % (os.path.basename(SALIDA), len(s.encode("utf-8")) // 1024))
    pend = [k for k, v in URLS.items() if not v]
    if pend:
        print("Links pendientes (desactivados): " + ", ".join(pend))


if __name__ == "__main__":
    main()
