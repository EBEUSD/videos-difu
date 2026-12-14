"""Banner animado "12 cuotas exclusivo" con la KV de PRE BLACK FRIDAY.

Genera webp animados (desktop 1920x200 y mobile 1050x300 = 700x200 a 1,5x) en ../img:
  - fondo rojo con "BLACK FRIDAY" (o "PRE BLACK FRIDAY") repetido en relieve, tono sobre tono,
  - textura de papel rojo arrugado (foto papel-rojo.jpg),
  - caja negra con el titular en tipografía condensada,
  - cintas que corren con "PRE BLACK FRIDAY · EXCLUSIVO ROUGE".

Uso:  python cuotas_pre_black.py
Las tipografías (Anton y Archivo, ambas OFL de Google Fonts) se descargan la primera vez en ./fonts.
"""
import os
import sys
import urllib.request

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(AQUI, "fonts")
SALIDA = os.path.join(AQUI, "..", "img")
PAPEL = os.path.join(AQUI, "papel-rojo.jpg")  # textura de fondo (foto de papel rojo arrugado)

FUENTES = {
    "Anton-Regular.ttf": "https://github.com/google/fonts/raw/main/ofl/anton/Anton-Regular.ttf",
    "Archivo.ttf": "https://github.com/google/fonts/raw/main/ofl/archivo/Archivo%5Bwdth%2Cwght%5D.ttf",
}

# Paleta KV
ROJO = (226, 30, 32)
ROJO_OSC = (150, 8, 12)
NEGRO = (8, 8, 8)
CREMA = (243, 239, 234)

FRAMES = 110
DURACION_MS = 50
SS = 2          # supersampling: se dibuja al doble y se reduce con Lanczos (bordes suaves, sin serrucho)
CALIDAD = 82
R = 1           # escala de dibujo vigente (salida x SS); la fija render()


def px(v):
    """Medida de diseño (px a 1x) -> px de dibujo."""
    return int(round(v * R))


def fuente(spec):
    """("anton", size) o ("archivo", size, wght, wdth), en px de diseño."""
    if spec[0] == "anton":
        return anton(px(spec[1]))
    return archivo(px(spec[1]), *spec[2:])
LEGAL = "*Visa y Mastercard de todos los bancos en compras mayores a $180.000. Ver condiciones."


def fuentes():
    os.makedirs(FONTS, exist_ok=True)
    for nombre, url in FUENTES.items():
        ruta = os.path.join(FONTS, nombre)
        if not os.path.exists(ruta):
            urllib.request.urlretrieve(url, ruta)


def anton(size):
    return ImageFont.truetype(os.path.join(FONTS, "Anton-Regular.ttf"), size)


def archivo(size, wght=700, wdth=100):
    f = ImageFont.truetype(os.path.join(FONTS, "Archivo.ttf"), size)
    f.set_variation_by_axes([wght, wdth])  # orden de ejes: Weight, Width
    return f


# ---------------------------------------------------------------- fondo KV
def mascara_bf(w, h, cap, gap_filas, palabras=("BLACK", "FRIDAY"), desfase=0.37):
    """Filas de palabras casi pegadas (Anton) que llenan el lienzo, como la KV. Estático."""
    size = int(round(cap / 0.88))
    f = anton(size)
    top = f.getbbox("B")[1]
    hueco = int(size * 0.07)
    palabra = sum(f.getlength(p) for p in palabras) + hueco * (len(palabras) - 1)
    periodo = palabra + hueco * 4
    mask = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(mask)
    y = -int(cap * 0.45)
    fila = 0
    while y < h:
        x = -periodo * ((fila * desfase) % 1) - periodo * 0.2
        while x < w:
            xp = x
            for p in palabras:
                d.text((xp, y - top), p, font=f, fill=255)
                xp += f.getlength(p) + hueco
            x += periodo
        y += cap + gap_filas
        fila += 1
    return mask


def relieve(base_rgb, mask, fuerza=1.0):
    """Letras estampadas en el papel: luz desde arriba-izquierda."""
    m = np.asarray(mask, np.float32) / 255.0
    suave = np.asarray(mask.filter(ImageFilter.GaussianBlur(2.6 * R)), np.float32) / 255.0
    gy, gx = np.gradient(suave)
    gy, gx = gy * R, gx * R
    luz = -(gx + gy * 1.2)               # >0 en bordes que miran a la luz
    sombra_proy = np.asarray(mask.filter(ImageFilter.GaussianBlur(5 * R)), np.float32) / 255.0
    sombra_proy = np.roll(np.roll(sombra_proy, px(4), 0), px(3), 1) * (1 - m)
    img = np.empty(m.shape + (3,), np.float32)
    img[:] = base_rgb
    img *= (1 + 0.04 * m)[..., None]                          # cara de la letra apenas más clara
    img *= (1 + np.clip(luz, -1, 1) * 2.6 * fuerza)[..., None]
    img *= (1 - 0.38 * sombra_proy * fuerza)[..., None]        # sombra que proyecta la letra
    return img


def papel_rojo(w, h):
    """Foto de papel rojo arrugado: el ancho de la foto equivale a 1920 px de diseño
    (así los pliegues tienen el mismo tamaño en desktop y mobile); se recorta al centro."""
    foto = Image.open(PAPEL).convert("RGB")
    ancho = max(px(1920), w)
    alto = max(int(round(foto.height * ancho / foto.width)), h)
    foto = foto.resize((ancho, alto), Image.LANCZOS)
    x, y = (ancho - w) // 2, (alto - h) // 2
    return np.asarray(foto.crop((x, y, x + w, y + h)), np.float32)


def fondo_kv(w, h, cap, gap_filas, palabras):
    """Solo la textura de papel rojo, sin letras en relieve (cap, gap_filas y palabras quedan sin uso)."""
    img = papel_rojo(w, h)
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")


# ---------------------------------------------------------------- cintas
def cinta(texto, fuente, fondo, color, alto, track):
    grupo = "   ·   ".join(texto) + "   ·   "
    ancho = int(fuente.getlength(grupo) + track * len(grupo))
    reps = 6
    im = Image.new("RGB", (ancho * reps, alto), fondo)
    d = ImageDraw.Draw(im)
    x = 0
    asc, desc = fuente.getmetrics()
    y = (alto - (asc + desc)) // 2 + 1
    for _ in range(reps):
        for ch in grupo:
            d.text((x, y), ch, font=fuente, fill=color)
            x += fuente.getlength(ch) + track
    return im, ancho


def pegar_cinta(frame, tira, periodo, t, sentido, y_centro, angulo, oscurecer=1.0):
    w = frame.width
    margen = px(80)
    off = int(round(periodo * t * sentido)) % periodo
    trozo = tira.crop((off, 0, off + w + 2 * margen, tira.height))
    if oscurecer != 1.0:
        trozo = Image.eval(trozo, lambda v: int(v * oscurecer))
    rgba = trozo.convert("RGBA").rotate(angulo, resample=Image.BICUBIC, expand=True)
    # sombra
    sombra = Image.new("RGBA", rgba.size, (0, 0, 0, 0))
    sombra.putalpha(rgba.getchannel("A").point(lambda a: int(a * 0.55)))
    sombra = sombra.filter(ImageFilter.GaussianBlur(10 * R))
    x = (w - rgba.width) // 2
    y = y_centro - rgba.height // 2
    frame.alpha_composite(sombra, (x, y + px(8)))
    frame.alpha_composite(rgba, (x, y))


# ---------------------------------------------------------------- titular
def caja_titular(lineas, legal_size, pad_x, pad_y, gap, legal_gap, centrar_legal=True):
    """lineas: lista de líneas; cada línea = lista de (texto, fuente, color)."""
    medidas = []
    for linea in lineas:
        wl = sum(f.getlength(t) for t, f, _ in linea)
        hl = max(f.getbbox("ÁT")[3] - f.getbbox("T")[1] for _, f, _ in linea)
        medidas.append((wl, hl))
    fl = archivo(legal_size, wght=500)
    wleg = fl.getlength(LEGAL)
    ancho = int(max(max(m[0] for m in medidas), wleg) + 2 * pad_x)
    alto_txt = sum(m[1] for m in medidas) + gap * (len(lineas) - 1)
    alto = int(alto_txt + legal_gap + legal_size + 2 * pad_y)
    im = Image.new("RGBA", (ancho, alto), NEGRO + (255,))
    d = ImageDraw.Draw(im)
    y = pad_y
    for linea, (wl, hl) in zip(lineas, medidas):
        x = (ancho - wl) / 2
        for t, f, c in linea:
            top = f.getbbox("T")[1]
            d.text((x, y - top), t, font=f, fill=c)
            x += f.getlength(t)
        y += hl + gap
    y += legal_gap - gap
    d.text(((ancho - wleg) / 2, y), LEGAL, font=fl, fill=(200, 196, 190))
    return im


# ---------------------------------------------------------------- render
def render(nombre, w, h, cap_bf, gap_bf, lineas, legal_size, caja_y, cintas_cfg, pad=(36, 14),
           palabras_bf=("BLACK", "FRIDAY"), escala=1):
    """Medidas en px de diseño. La salida es (w, h) x escala; se dibuja a escala x SS."""
    global R
    R = escala * SS
    W, H = px(w), px(h)
    lineas = [[(t, fuente(f), c) for t, f, c in linea] for linea in lineas]
    fondo = fondo_kv(W, H, px(cap_bf), px(gap_bf), palabras_bf)
    caja = caja_titular(lineas, px(legal_size), px(pad[0]), px(pad[1]), gap=px(4), legal_gap=px(10))
    # sombra de la caja
    m = px(30)
    sombra_caja = Image.new("RGBA", (caja.width + 2 * m, caja.height + 2 * m), (0, 0, 0, 0))
    ImageDraw.Draw(sombra_caja).rectangle((m, m, m + caja.width, m + caja.height), fill=(60, 0, 0, 150))
    sombra_caja = sombra_caja.filter(ImageFilter.GaussianBlur(14 * R))
    caja_x = (W - caja.width) // 2

    tiras = []
    for c in cintas_cfg:
        tira, periodo = cinta(c["texto"], fuente(c["fuente"]), c["fondo"], c["color"], px(c["alto"]), px(c["track"]))
        tiras.append((tira, periodo, c))

    salida = (int(w * escala), int(h * escala))
    frames = []
    for i in range(FRAMES):
        t = i / FRAMES
        frame = fondo.copy()
        frame.alpha_composite(sombra_caja, (caja_x - m + px(6), px(caja_y) - m + px(10)))
        frame.alpha_composite(caja, (caja_x, px(caja_y)))
        for tira, periodo, c in tiras:
            pegar_cinta(frame, tira, periodo, t, c["sentido"], px(c["y"]), c["angulo"], c.get("oscurecer", 1.0))
        frames.append(frame.convert("RGB").resize(salida, Image.LANCZOS))

    ruta = os.path.join(SALIDA, nombre)
    frames[0].save(ruta, save_all=True, append_images=frames[1:], duration=DURACION_MS,
                   loop=0, quality=CALIDAD, method=4, minimize_size=True)
    print(nombre, salida, os.path.getsize(ruta) // 1024, "KB", flush=True)


def render_estatico(nombre, w, h, lineas, legal_size, pad, rotulo, escala=1):
    """Versión fija, sin cintas: papel rojo + caja negra centrada + rótulo crema sobre el borde."""
    global R
    R = escala * SS
    W, H = px(w), px(h)
    lineas = [[(t, fuente(f), c) for t, f, c in linea] for linea in lineas]
    lienzo = fondo_kv(W, H, 0, 0, ())
    caja = caja_titular(lineas, px(legal_size), px(pad[0]), px(pad[1]), gap=px(4), legal_gap=px(10))

    # rótulo crema con texto rojo condensado ("FRAGANCIAS FEMENINAS" en la KV)
    fr = fuente(("anton", rotulo["size"]))
    top = fr.getbbox("P")[1]
    alto_txt = fr.getbbox("P")[3] - top
    rx, ry = px(rotulo["pad"][0]), px(rotulo["pad"][1])
    tab = Image.new("RGBA", (int(fr.getlength(rotulo["texto"])) + 2 * rx, alto_txt + 2 * ry), CREMA + (255,))
    ImageDraw.Draw(tab).text((rx, ry - top), rotulo["texto"], font=fr, fill=ROJO)

    # bloque = rótulo montado a la mitad sobre el borde superior de la caja; centrado en el lienzo
    solape = tab.height // 2
    # la caja crece hacia arriba lo que tapa el rótulo, para que el titular no quede pegado
    alta = Image.new("RGBA", (caja.width, caja.height + solape), NEGRO + (255,))
    alta.alpha_composite(caja, (0, solape))
    caja = alta
    alto_bloque = caja.height + tab.height - solape
    caja_x = (W - caja.width) // 2
    caja_y = (H - alto_bloque) // 2 + tab.height - solape

    m = px(30)
    sombra = Image.new("RGBA", (caja.width + 2 * m, caja.height + 2 * m), (0, 0, 0, 0))
    ImageDraw.Draw(sombra).rectangle((m, m, m + caja.width, m + caja.height), fill=(60, 0, 0, 150))
    sombra = sombra.filter(ImageFilter.GaussianBlur(14 * R))
    lienzo.alpha_composite(sombra, (caja_x - m + px(6), caja_y - m + px(10)))
    lienzo.alpha_composite(caja, (caja_x, caja_y))
    lienzo.alpha_composite(tab, ((W - tab.width) // 2, caja_y - solape))

    salida = (int(w * escala), int(h * escala))
    img = lienzo.convert("RGB").resize(salida, Image.LANCZOS)
    ruta = os.path.join(SALIDA, nombre)
    img.save(ruta, quality=90, method=6)
    print(nombre, salida, os.path.getsize(ruta) // 1024, "KB", flush=True)


def main_estatico():
    fuentes()
    blanco = (255, 255, 255)
    rotulo = dict(texto="PRE BLACK FRIDAY", pad=(16, 5))

    # Desktop: caja ancha y titular grande para que el rojo de los costados no domine
    A = ("anton", 86)
    render_estatico(
        "10-cuotas-pre-black.webp", 1920, 200,
        lineas=[[("TODO EN ", A, blanco), ("10 CUOTAS", A, ROJO), (" SIN INTERÉS*", A, blanco)]],
        legal_size=16, pad=(150, 14), rotulo=dict(rotulo, size=22),
    )
    A = ("anton", 54)
    render_estatico(
        "10-cuotas-pre-black-mb.webp", 700, 200,
        lineas=[[("TODO EN ", A, blanco), ("10 CUOTAS", A, ROJO)],
                [("SIN INTERÉS*", A, blanco)]],
        legal_size=11.5, pad=(34, 10), rotulo=dict(rotulo, size=17, pad=(12, 4)), escala=1.5,
    )


# Variantes del fondo: sufijo de archivo -> palabras en relieve
FONDOS = {
    "": ("BLACK", "FRIDAY"),
}


def main():
    fuentes()
    blanco = (255, 255, 255)
    texto_cinta = ["PRE BLACK FRIDAY", "EXCLUSIVO", "ROUGE"]

    solo = sys.argv[1:]  # opcional: sufijos de FONDOS a generar ("base" = sin sufijo)
    for sufijo, palabras in FONDOS.items():
        if solo and (sufijo or "base") not in solo:
            continue
        # Desktop 1920x200 — titular en una línea
        A = ("anton", 66)
        render(
            f"12-cuotas-pre-black-cintas{sufijo}.webp", 1920, 200,
            cap_bf=96, gap_bf=10, palabras_bf=palabras,
            lineas=[[("TODO EN ", A, blanco), ("12 CUOTAS", A, ROJO), (" SIN INTERÉS*", A, blanco)]],
            legal_size=13, caja_y=14, pad=(44, 14),
            cintas_cfg=[
                dict(texto=texto_cinta, fuente=("archivo", 13, 800, 125), fondo=NEGRO, color=ROJO,
                     alto=26, track=3, sentido=-1, y=178, angulo=1.4),
                dict(texto=texto_cinta, fuente=("archivo", 14, 800, 125), fondo=CREMA, color=NEGRO,
                     alto=30, track=3, sentido=1, y=170, angulo=-1.6),
            ],
        )

        # Mobile: diseño 700x200, exportado a 1050x300 (1,5x) para que se vea nítido en celulares
        A = ("anton", 44)
        render(
            f"12-cuotas-pre-black-cintas{sufijo}-mb.webp", 700, 200,
            cap_bf=84, gap_bf=9, palabras_bf=palabras,
            lineas=[[("TODO EN ", A, blanco), ("12 CUOTAS", A, ROJO)],
                    [("SIN INTERÉS*", A, blanco)]],
            legal_size=10, caja_y=10, pad=(26, 10), escala=1.5,
            cintas_cfg=[
                dict(texto=texto_cinta, fuente=("archivo", 12, 800, 125), fondo=NEGRO, color=ROJO,
                     alto=24, track=3, sentido=-1, y=184, angulo=2.4),
                dict(texto=texto_cinta, fuente=("archivo", 13, 800, 125), fondo=CREMA, color=NEGRO,
                     alto=28, track=3, sentido=1, y=176, angulo=-2.6),
            ],
        )


if __name__ == "__main__":
    if sys.argv[1:] == ["estatico"]:   # python cuotas_pre_black.py estatico -> banner fijo, sin cintas
        main_estatico()
    else:
        main()
