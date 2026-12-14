"""Banner de Navidad "hasta 65% OFF | hasta 10 cuotas" con la KV de Navidad (árbol con moño de terciopelo rojo).

Misma estructura que el banner de Black Friday que pasaron de referencia (título a la izquierda con
botón COMPRAR, ofertas a la derecha separadas por una línea), con la KV de Navidad: fondo rojo
terciopelo, foto del árbol (../../arboles-navidad/img/kv-arbol.webp), Pinyon Script + HW Pano y dorado.

Genera en ../img:
  - navidad-10-cuotas.webp     desktop 1920x600
  - navidad-10-cuotas-mb.webp  mobile 750x1000

Uso:  python navidad_10_cuotas.py
"""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.normpath(os.path.join(AQUI, "..", "..", ".."))
SALIDA = os.path.join(AQUI, "..", "img")
KV = os.path.join(RAIZ, "rouge", "arboles-navidad", "img", "kv-arbol.webp")
F_DIFU = os.path.join(RAIZ, "servicios-difu", "fonts")
F_LOCAL = os.path.join(AQUI, "fonts")

# Paleta KV Navidad (la misma de la landing de árboles)
# fondo: el rojo del estudio de la foto (más oscuro que el hero de la landing) para que el árbol se funda
ROJO_CLARO = (118, 4, 8)
ROJO = (100, 2, 5)
ROJO_OSC = (70, 1, 2)
BORDO = (115, 1, 1)          # #730101
DORADO = (242, 217, 166)     # #F2D9A6
CREMA = (246, 238, 228)      # #F6EEE4
BLANCO = (255, 255, 255)

SS = 2  # supersampling


def f_pano(s):
    return ImageFont.truetype(os.path.join(F_DIFU, "HW Pano Regular.ttf"), int(s * SS))


def f_basis(s, peso="Medium"):
    return ImageFont.truetype(os.path.join(F_DIFU, "BasisGrotesqueArabicPro-%s.ttf" % peso), int(s * SS))


def f_pinyon(s):
    return ImageFont.truetype(os.path.join(F_LOCAL, "PinyonScript-Regular.ttf"), int(s * SS))


def f_anton(s):
    return ImageFont.truetype(os.path.join(F_LOCAL, "Anton-Regular.ttf"), int(s * SS))


# ---------------------------------------------------------------- fondo
def fondo(w, h, cx, cy):
    """Degradé radial como el hero de la landing + grano de terciopelo suave."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt(((xx - cx) / (w * 0.55)) ** 2 + ((yy - cy) / (h * 0.95)) ** 2)
    d = np.clip(d, 0, 1)[..., None]
    a, b, c = (np.array(x, np.float32) for x in (ROJO_CLARO, ROJO, ROJO_OSC))
    img = np.where(d < 0.45, a + (b - a) * (d / 0.45), b + (c - b) * ((d - 0.45) / 0.55))
    rng = np.random.default_rng(7)
    grano = rng.normal(0, 1, (h // 3 + 1, w // 3 + 1)).astype(np.float32)
    grano = np.asarray(Image.fromarray(grano).resize((w, h), Image.BICUBIC))[..., None]
    img *= 1 + grano * 0.025
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")


def arbol(alto):
    """Foto del árbol (sin el texto que asoma a la derecha), con bordes fundidos al fondo."""
    foto = Image.open(KV).convert("RGB").crop((20, 0, 630, 780))
    esc = alto / foto.height
    foto = foto.resize((int(foto.width * esc), alto), Image.LANCZOS)
    w, h = foto.size
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    # elipse que deja entero el árbol y funde costados, techo y piso
    d = np.sqrt(((xx - w / 2) / (w * 0.56)) ** 2 + ((yy - h * 0.5) / (h * 0.6)) ** 2)
    alfa = np.clip((1.0 - d) / 0.4, 0, 1)
    alfa = alfa * alfa * (3 - 2 * alfa)
    foto = foto.convert("RGBA")
    foto.putalpha(Image.fromarray((alfa * 255).astype(np.uint8)))
    return foto


# ---------------------------------------------------------------- texto
def texto(d, xy, t, f, color, track=0, ancla="la"):
    """Texto con tracking (en px de diseño). ancla: 'la' izquierda, 'ma' centrado, 'ra' derecha."""
    track *= SS
    ancho = sum(f.getlength(c) for c in t) + track * (len(t) - 1)
    x, y = xy[0] * SS, xy[1] * SS
    if ancla == "ma":
        x -= ancho / 2
    elif ancla == "ra":
        x -= ancho
    top = f.getbbox("H")[1]
    for c in t:
        d.text((x, y - top), c, font=f, fill=color)
        x += f.getlength(c) + track
    return ancho / SS


def alto_mayus(f):
    b = f.getbbox("H")
    return (b[3] - b[1]) / SS


def boton(d, cx, y, w, h, t, size):
    x0, y0 = (cx - w / 2) * SS, y * SS
    d.rounded_rectangle((x0, y0, x0 + w * SS, y0 + h * SS), radius=h * SS / 2, fill=CREMA)
    f = f_basis(size, "Bold")
    texto(d, (cx, y + (h - alto_mayus(f)) / 2), t, f, BORDO, track=size * 0.16, ancla="ma")


def estrella(d, cx, cy, r, color):
    p = []
    for i in range(8):
        import math
        a = math.pi / 4 * i - math.pi / 2
        rr = r if i % 2 == 0 else r * 0.22
        p.append(((cx + rr * math.cos(a)) * SS, (cy + rr * math.sin(a)) * SS))
    d.polygon(p, fill=color)


def bloque_titulo(d, cx, y, k):
    """EXCLUSIVO ONLINE / Felices / NAVIDAD / COMPRAR, centrado en cx. k = escala."""
    texto(d, (cx, y), "EXCLUSIVO ONLINE", f_basis(19 * k), DORADO, track=19 * k * 0.28, ancla="ma")
    texto(d, (cx, y + 40 * k), "Felices fiestas", f_pinyon(86 * k), BLANCO, ancla="ma")
    fp = f_pano(78 * k)
    wn = texto(d, (cx, y + 150 * k), "NAVIDAD", fp, BLANCO, track=78 * k * 0.04, ancla="ma")
    estrella(d, cx - wn / 2 - 34 * k, y + 150 * k + alto_mayus(fp) / 2, 13 * k, DORADO)
    estrella(d, cx + wn / 2 + 34 * k, y + 150 * k + alto_mayus(fp) / 2, 13 * k, DORADO)
    boton(d, cx, y + 150 * k + alto_mayus(fp) + 36 * k, 220 * k, 50 * k, "COMPRAR", 17 * k)


def oferta(d, x, y, k, chico, numero, sufijo, abajo, sufijo_dos=None):
    """HASTA (chico) arriba, número enorme, al lado sufijo (% + OFF, o CUOTAS / SIN INTERÉS)."""
    fn = f_anton(250 * k)
    hn = alto_mayus(fn)
    wn = sum(fn.getlength(c) for c in numero) / SS
    fs = f_anton(sufijo[1] * k)
    hs = alto_mayus(fs)
    fd = f_anton(sufijo_dos[1] * k) if sufijo_dos else None
    hd = alto_mayus(fd) if fd else 0
    gap = 14 * k
    ancho_sufijo = max(fs.getlength(sufijo[0]) / SS, fd.getlength(sufijo_dos[0]) / SS if fd else 0)
    total = wn + gap + ancho_sufijo
    x0 = x - total / 2
    fc = f_basis(28 * k, "Medium")
    texto(d, (x0 + wn + gap if sufijo_dos else x0 + wn / 2, y), chico, fc, DORADO, track=28 * k * 0.16,
          ancla="la" if sufijo_dos else "ma")
    yn = y + alto_mayus(fc) + 16 * k
    texto(d, (x0, yn), numero, fn, BLANCO)
    xs = x0 + wn + gap
    if sufijo_dos:   # CUOTAS / SIN INTERÉS, apilado y centrado en el alto del número
        sep = 16 * k
        ys = yn + (hn - hs - sep - hd) / 2
        texto(d, (xs, ys), sufijo[0], fs, BLANCO, track=2 * k)
        texto(d, (xs, ys + hs + sep), sufijo_dos[0], fd, DORADO, track=2 * k)
    else:            # % arriba grande, OFF abajo
        texto(d, (xs, yn), sufijo[0], fs, BLANCO)
        fo = f_anton(abajo[1] * k)
        texto(d, (xs, yn + hn - alto_mayus(fo)), abajo[0], fo, DORADO, track=3 * k)
    return x0, total, yn + hn


OF1 = ("HASTA", "65", ("%", 150), ("OFF", 78))
OF2 = ("HASTA", "10", ("CUOTAS", 92), None, ("SIN INTERÉS", 64))


def ofertas(d, cx, y, k, sep, alto_linea):
    """Dos ofertas lado a lado con la línea dorada en el medio (como la referencia)."""
    borrador = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    _, w1, _ = oferta(borrador, 0, 0, k, *OF1)
    _, w2, _ = oferta(borrador, 0, 0, k, *OF2)
    x0 = cx - (w1 + 2 * sep + w2) / 2
    c1 = x0 + w1 / 2
    _, _, fondo1 = oferta(d, c1, y, k, *OF1)
    texto(d, (c1, fondo1 + 20 * k), "EN SELECCIONADOS", f_basis(22 * k), BLANCO, track=22 * k * 0.12, ancla="ma")
    xl = x0 + w1 + sep
    d.line(((xl * SS, (y + 6) * SS), (xl * SS, (y + alto_linea) * SS)), fill=DORADO, width=2 * SS)
    oferta(d, xl + sep + w2 / 2, y, k, *OF2)


# ---------------------------------------------------------------- piezas
def desktop():
    W, H = 1920, 600
    lienzo = fondo(W * SS, H * SS, 960 * SS, 330 * SS)
    a = arbol(H * SS)
    lienzo.alpha_composite(a, (int(960 * SS - a.width / 2), 0))
    d = ImageDraw.Draw(lienzo)
    bloque_titulo(d, 430, 132, 1.0)

    # Ofertas a la derecha: 65% OFF | 10 CUOTAS, centradas como grupo en x=CX
    ofertas(d, cx=1535, y=196, k=0.64, sep=44, alto_linea=196)
    guardar(lienzo, "navidad-10-cuotas.webp", (W, H))


def guardar(lienzo, nombre, salida):
    img = lienzo.convert("RGB").resize(salida, Image.LANCZOS)
    ruta = os.path.join(SALIDA, nombre)
    img.save(ruta, quality=88, method=6)
    print(nombre, salida, os.path.getsize(ruta) // 1024, "KB", flush=True)


def mobile():
    """750x1000: título arriba, árbol al medio, ofertas abajo."""
    W, H = 750, 1000
    lienzo = fondo(W * SS, H * SS, 375 * SS, 560 * SS)
    a = arbol(520 * SS)
    lienzo.alpha_composite(a, (int(375 * SS - a.width / 2), 300 * SS))
    d = ImageDraw.Draw(lienzo)
    bloque_titulo(d, 375, 46, 0.84)
    ofertas(d, cx=375, y=812, k=0.54, sep=30, alto_linea=150)
    guardar(lienzo, "navidad-10-cuotas-mb.webp", (W, H))


if __name__ == "__main__":
    desktop()
    mobile()
