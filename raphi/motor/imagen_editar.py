"""Editar imágenes y lo que faltaba frente a los sitios de herramientas en línea (2026-12-19).

Girar, ajustar una foto (brillo, contraste, filtros, marco), marca de agua, meme, GIF animado, ampliar, quitar el
fondo, pixelar una zona; y, del lado PDF, recortar márgenes, PDF a PowerPoint y una página web (HTML) a PDF o a imagen.
Todo local: Pillow y numpy para las imágenes, PyMuPDF para el PDF, Chrome sin ventana para las páginas web.
"""
from __future__ import annotations

import shutil
from pathlib import Path

from raphi.motor.base import ErrorOperacion, Parametro, Resultado, operacion
from raphi.motor.medios import IMG, _abrir_imagen, _color, _guardar_imagen
from raphi.motor.utiles import correr, interpretar_paginas

FUENTES_NEGRITA = ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                   "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
                   "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf")
POSICIONES = (("centro", "Al centro"), ("arriba-izquierda", "Arriba a la izquierda"), ("arriba-derecha", "Arriba a la derecha"),
              ("abajo-izquierda", "Abajo a la izquierda"), ("abajo-derecha", "Abajo a la derecha"), ("mosaico", "En mosaico"))


def _formato_de(ruta: Path) -> str:
    """El formato de salida: el de la entrada (un SVG o un GIF quieto se escriben como PNG)."""
    f = ruta.suffix.lstrip(".").lower().replace("jpeg", "jpg")
    return "png" if f in ("svg", "gif", "heif") else f


def _fuente(tamano: int):
    from PIL import ImageFont
    for ruta in FUENTES_NEGRITA:
        if Path(ruta).is_file():
            return ImageFont.truetype(ruta, max(8, tamano))
    return ImageFont.load_default(size=max(8, tamano))


# --- imágenes ---------------------------------------------------------------------------------------------------


@operacion("girar_imagen", "Medios", "Girar imagen",
           "Gira muchas fotos a la vez 90°, 180° o 270°, o las voltea como en un espejo.",
           entrada="medios", extensiones=IMG, sufijo="girada", requiere=("py:PIL",),
           parametros=(Parametro("angulo", "Girar", "opcion", "90",
                                 opciones=(("0", "No girar"), ("90", "90° a la derecha"), ("180", "180°"),
                                           ("270", "90° a la izquierda"))),
                       Parametro("voltear", "Voltear", "opcion", "",
                                 opciones=(("", "No voltear"), ("horizontal", "Espejo horizontal"),
                                           ("vertical", "Espejo vertical"))),
                       Parametro("calidad", "Calidad", "entero", 92, minimo=10, maximo=100, grupo="Más opciones")),
           palabras=("rotar", "voltear", "espejo", "orientación", "girar foto"))
def girar_imagen(ctx):
    from PIL import Image
    angulo, voltear = int(ctx.p("angulo")), ctx.p("voltear")
    if not angulo and not voltear:
        raise ErrorOperacion("Elija un giro o un volteo.")
    formato = _formato_de(ctx.entrada)
    destino = ctx.salida(extension=f".{formato}")
    if ctx.simular:
        return Resultado(plan=[f"{ctx.entrada.name}: {angulo}°{' y ' + voltear if voltear else ''} → {destino.name}"])
    img = _abrir_imagen(ctx.entrada, ctx)
    if angulo:                                   # Pillow gira a la izquierda: 90° a la derecha es ROTATE_270
        img = img.transpose({90: Image.Transpose.ROTATE_270, 180: Image.Transpose.ROTATE_180,
                             270: Image.Transpose.ROTATE_90}[angulo])
    if voltear:
        img = img.transpose(Image.Transpose.FLIP_LEFT_RIGHT if voltear == "horizontal" else Image.Transpose.FLIP_TOP_BOTTOM)
    return Resultado([_guardar_imagen(img, destino, formato, ctx.p("calidad"))], {"tamano": list(img.size)})


FILTROS = (("", "Ninguno"), ("blanco_negro", "Blanco y negro"), ("sepia", "Sepia"), ("desenfoque", "Desenfoque"),
           ("enfocar", "Más nitidez"), ("invertir", "Negativo"), ("contorno", "Contornos"))


@operacion("editar_foto", "Medios", "Editor de fotos",
           "Brillo, contraste, saturación y nitidez; filtros (blanco y negro, sepia, desenfoque…) y un marco de color.",
           entrada="medios", extensiones=IMG, sufijo="editada", requiere=("py:PIL",),
           parametros=(Parametro("filtro", "Filtro", "opcion", "", opciones=FILTROS),
                       Parametro("brillo", "Brillo (1 = igual)", "decimal", 1.0, minimo=0.0, maximo=3.0),
                       Parametro("contraste", "Contraste (1 = igual)", "decimal", 1.0, minimo=0.0, maximo=3.0),
                       Parametro("saturacion", "Saturación (1 = igual, 0 = gris)", "decimal", 1.0, minimo=0.0, maximo=3.0),
                       Parametro("nitidez", "Nitidez (1 = igual)", "decimal", 1.0, minimo=0.0, maximo=5.0),
                       Parametro("marco", "Marco (px, 0 = sin marco)", "entero", 0, minimo=0, maximo=500, grupo="Marco"),
                       Parametro("color_marco", "Color del marco", "color", "#ffffff", grupo="Marco"),
                       Parametro("calidad", "Calidad", "entero", 90, minimo=10, maximo=100, grupo="Más opciones")),
           palabras=("filtro", "brillo", "contraste", "sepia", "blanco y negro", "marco", "retocar", "editor"))
def editar_foto(ctx):
    from PIL import ImageEnhance, ImageFilter, ImageOps
    formato = _formato_de(ctx.entrada)
    destino = ctx.salida(extension=f".{formato}")
    cambios = [n for n in ("brillo", "contraste", "saturacion", "nitidez") if abs(ctx.p(n) - 1.0) > 1e-6]
    if not (cambios or ctx.p("filtro") or ctx.p("marco")):
        raise ErrorOperacion("No hay nada que cambiar: elija un filtro, un ajuste o un marco.")
    if ctx.simular:
        return Resultado(plan=[f"{ctx.entrada.name}: {', '.join(cambios + [ctx.p('filtro')] * bool(ctx.p('filtro')))} → {destino.name}"])
    img = _abrir_imagen(ctx.entrada, ctx)
    alfa = img.getchannel("A") if img.mode in ("RGBA", "LA") else None
    img = img.convert("RGB")
    for clave, clase in (("brillo", ImageEnhance.Brightness), ("contraste", ImageEnhance.Contrast),
                         ("saturacion", ImageEnhance.Color), ("nitidez", ImageEnhance.Sharpness)):
        if clave in cambios:
            img = clase(img).enhance(ctx.p(clave))
    filtro = ctx.p("filtro")
    if filtro == "blanco_negro":
        img = ImageOps.grayscale(img).convert("RGB")
    elif filtro == "sepia":
        img = ImageOps.colorize(ImageOps.grayscale(img), "#2e1f0f", "#f4e3c1", mid="#a2804f")
    elif filtro == "desenfoque":
        img = img.filter(ImageFilter.GaussianBlur(max(2, min(img.size) // 300)))
    elif filtro == "enfocar":
        img = img.filter(ImageFilter.UnsharpMask(radius=2, percent=160, threshold=2))
    elif filtro == "invertir":
        img = ImageOps.invert(img)
    elif filtro == "contorno":
        img = ImageOps.invert(img.filter(ImageFilter.FIND_EDGES).convert("L")).convert("RGB")
    if alfa is not None:
        img.putalpha(alfa)
    if ctx.p("marco"):
        img = ImageOps.expand(img, border=ctx.p("marco"), fill=_color(ctx.p("color_marco")))
    return Resultado([_guardar_imagen(img, destino, formato, ctx.p("calidad"))])


def _texto_en(lienzo, texto: str, fuente, color, opacidad: int, centro: tuple[int, int], angulo: int):
    """Pone un texto (con su opacidad y girado) centrado en un punto de una capa RGBA del tamaño del lienzo."""
    from PIL import Image, ImageDraw
    caja = ImageDraw.Draw(lienzo).textbbox((0, 0), texto, font=fuente)
    w, h = caja[2] - caja[0] + 4, caja[3] - caja[1] + 4
    sello = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(sello).text((-caja[0] + 2, -caja[1] + 2), texto, font=fuente, fill=(*color, opacidad))
    if angulo:
        sello = sello.rotate(angulo, expand=True, resample=Image.Resampling.BICUBIC)
    lienzo.alpha_composite(sello, (centro[0] - sello.width // 2, centro[1] - sello.height // 2))


@operacion("marca_agua_imagen", "Medios", "Marca de agua en imagen",
           "Pone un texto sobre las fotos: en una esquina, al centro o en mosaico, con su color, tamaño y transparencia.",
           entrada="medios", extensiones=IMG, sufijo="marca", requiere=("py:PIL",),
           parametros=(Parametro("texto", "Texto", "texto", "© Raphi", obligatorio=True),
                       Parametro("posicion", "Dónde", "opcion", "abajo-derecha", opciones=POSICIONES),
                       Parametro("tamano", "Tamaño (% del ancho)", "entero", 6, minimo=1, maximo=50),
                       Parametro("opacidad", "Opacidad (%)", "entero", 50, minimo=5, maximo=100),
                       Parametro("color", "Color", "color", "#ffffff"),
                       Parametro("angulo", "Ángulo (°)", "entero", 0, minimo=-90, maximo=90, grupo="Más opciones"),
                       Parametro("calidad", "Calidad", "entero", 90, minimo=10, maximo=100, grupo="Más opciones")),
           palabras=("watermark", "proteger foto", "firma", "copyright", "logo"))
def marca_agua_imagen(ctx):
    from PIL import Image, ImageDraw
    formato = _formato_de(ctx.entrada)
    destino = ctx.salida(extension=f".{formato}")
    if ctx.simular:
        return Resultado(plan=[f"«{ctx.p('texto')}» ({ctx.p('posicion')}) → {destino.name}"])
    img = _abrir_imagen(ctx.entrada, ctx).convert("RGBA")
    capa = Image.new("RGBA", img.size, (0, 0, 0, 0))
    fuente = _fuente(round(img.width * ctx.p("tamano") / 100 / max(1, len(ctx.p("texto"))) * 1.8))
    color, opacidad, angulo = _color(ctx.p("color")), round(255 * ctx.p("opacidad") / 100), ctx.p("angulo")
    w, h = img.size
    margen = max(8, min(w, h) // 25)
    t = ImageDraw.Draw(capa).textbbox((0, 0), ctx.p("texto"), font=fuente)
    tw, th = t[2] - t[0], t[3] - t[1]
    posicion = ctx.p("posicion")
    if posicion == "mosaico":
        paso_x, paso_y = tw + margen * 4, th + margen * 4
        for fila, y in enumerate(range(-paso_y, h + paso_y, paso_y)):
            for x in range(-paso_x + (paso_x // 2 if fila % 2 else 0), w + paso_x, paso_x):
                _texto_en(capa, ctx.p("texto"), fuente, color, opacidad, (x, y), angulo or 30)
    else:
        cx = {"izquierda": margen + tw // 2, "derecha": w - margen - tw // 2}.get(posicion.split("-")[-1], w // 2)
        cy = {"arriba": margen + th // 2, "abajo": h - margen - th // 2}.get(posicion.split("-")[0], h // 2)
        _texto_en(capa, ctx.p("texto"), fuente, color, opacidad, (cx, cy), angulo)
    img.alpha_composite(capa)
    return Resultado([_guardar_imagen(img, destino, formato, ctx.p("calidad"))])


@operacion("crear_meme", "Medios", "Crear meme",
           "Texto arriba y abajo, en letras blancas con borde negro, sobre su propia imagen.",
           entrada="medios", extensiones=IMG, sufijo="meme", requiere=("py:PIL",),
           parametros=(Parametro("arriba", "Texto de arriba", "texto", ""),
                       Parametro("abajo", "Texto de abajo", "texto", ""),
                       Parametro("tamano", "Tamaño de la letra (% del alto)", "entero", 10, minimo=3, maximo=30),
                       Parametro("mayusculas", "En mayúsculas", "casilla", True),
                       Parametro("color", "Color", "color", "#ffffff", grupo="Más opciones"),
                       Parametro("borde", "Color del borde", "color", "#000000", grupo="Más opciones")),
           palabras=("meme", "humor", "texto en foto", "chiste"))
def crear_meme(ctx):
    from PIL import ImageDraw
    arriba, abajo = ctx.p("arriba").strip(), ctx.p("abajo").strip()
    if not (arriba or abajo):
        raise ErrorOperacion("Escriba el texto de arriba, el de abajo o ambos.")
    if ctx.p("mayusculas"):
        arriba, abajo = arriba.upper(), abajo.upper()
    formato = _formato_de(ctx.entrada)
    destino = ctx.salida(extension=f".{formato}")
    if ctx.simular:
        return Resultado(plan=[f"«{arriba}» / «{abajo}» → {destino.name}"])
    img = _abrir_imagen(ctx.entrada, ctx).convert("RGB")
    dib = ImageDraw.Draw(img)
    w, h = img.size

    def poner(texto: str, abajo_: bool):
        tamano = round(h * ctx.p("tamano") / 100)
        while tamano > 10:                        # se achica hasta que quepa en una línea con margen
            fuente = _fuente(tamano)
            caja = dib.textbbox((0, 0), texto, font=fuente, stroke_width=max(1, tamano // 14))
            if caja[2] - caja[0] <= w * 0.94:
                break
            tamano = int(tamano * 0.9)
        fuente = _fuente(tamano)
        trazo = max(1, tamano // 14)
        caja = dib.textbbox((0, 0), texto, font=fuente, stroke_width=trazo)
        x = (w - (caja[2] - caja[0])) // 2 - caja[0]
        y = (h - (caja[3] - caja[1]) - h // 30 - caja[1]) if abajo_ else (h // 30 - caja[1])
        dib.text((x, y), texto, font=fuente, fill=_color(ctx.p("color")), stroke_width=trazo, stroke_fill=_color(ctx.p("borde")))

    if arriba:
        poner(arriba, False)
    if abajo:
        poner(abajo, True)
    return Resultado([_guardar_imagen(img, destino, formato, 92)])


@operacion("gif_animado", "Medios", "Crear GIF animado",
           "Junta varias imágenes, en el orden dado, en un GIF que se mueve.",
           entrada="imagenes", lote=False, extensiones=IMG, sufijo="animado", requiere=("py:PIL",),
           parametros=(Parametro("nombre", "Nombre del archivo", "texto", "animado"),
                       Parametro("duracion", "Cada cuadro (milisegundos)", "entero", 500, minimo=20, maximo=10000),
                       Parametro("ancho", "Ancho (px)", "entero", 640, minimo=16, maximo=2000),
                       Parametro("bucle", "Repetir sin fin", "casilla", True)),
           palabras=("gif", "animación", "jpg a gif", "png a gif", "secuencia"))
def gif_animado(ctx):
    from PIL import Image
    if len(ctx.entradas) < 2:
        raise ErrorOperacion("Un GIF animado necesita al menos dos imágenes.")
    destino = ctx.salida(nombre=ctx.p("nombre") or "animado", extension=".gif")
    if ctx.simular:
        return Resultado(plan=[f"{len(ctx.entradas)} cuadros de {ctx.p('duracion')} ms → {destino.name}"])
    ancho = ctx.p("ancho")
    cuadros = []
    alto = None
    for i, ruta in enumerate(ctx.entradas):
        ctx.avisar(i / len(ctx.entradas), ruta.name)
        img = _abrir_imagen(ruta, ctx).convert("RGB")
        alto = alto or max(1, round(img.height * ancho / img.width))
        lienzo = Image.new("RGB", (ancho, alto), "white")     # todas del tamaño de la primera, sin deformar
        img.thumbnail((ancho, alto), Image.Resampling.LANCZOS)
        lienzo.paste(img, ((ancho - img.width) // 2, (alto - img.height) // 2))
        cuadros.append(lienzo.convert("P", palette=Image.Palette.ADAPTIVE, colors=255))
    cuadros[0].save(destino, "GIF", save_all=True, append_images=cuadros[1:], duration=ctx.p("duracion"),
                    loop=0 if ctx.p("bucle") else 1, optimize=True, disposal=2)
    return Resultado([destino], {"cuadros": len(cuadros)})


@operacion("ampliar_imagen", "Medios", "Ampliar imagen",
           "Agranda una foto 2, 3 o 4 veces con un remuestreo cuidadoso y un toque de nitidez.",
           entrada="medios", extensiones=IMG, sufijo="ampliada", requiere=("py:PIL",),
           parametros=(Parametro("factor", "Ampliar", "opcion", "2", opciones=(("2", "2×"), ("3", "3×"), ("4", "4×"))),
                       Parametro("nitidez", "Realzar bordes", "casilla", True),
                       Parametro("calidad", "Calidad", "entero", 92, minimo=10, maximo=100, grupo="Más opciones")),
           palabras=("upscale", "agrandar", "resolución", "escalar", "mejorar"))
def ampliar_imagen(ctx):
    from PIL import Image, ImageFilter
    factor = int(ctx.p("factor"))
    formato = _formato_de(ctx.entrada)
    destino = ctx.salida(extension=f".{formato}")
    img = _abrir_imagen(ctx.entrada, ctx)
    nuevo = (img.width * factor, img.height * factor)
    if nuevo[0] * nuevo[1] > 200_000_000:
        raise ErrorOperacion(f"{img.width}×{img.height} × {factor} da una imagen demasiado grande.")
    if ctx.simular:
        return Resultado(plan=[f"{img.width}×{img.height} → {nuevo[0]}×{nuevo[1]} · {destino.name}"])
    img = img.resize(nuevo, Image.Resampling.LANCZOS)
    if ctx.p("nitidez"):
        img = img.filter(ImageFilter.UnsharpMask(radius=1.2 * factor, percent=70, threshold=3))
    return Resultado([_guardar_imagen(img, destino, formato, ctx.p("calidad"))], {"tamano": list(nuevo)})


def _mascara_fondo(img, tolerancia: int):
    """Lo que es fondo: los píxeles parecidos al color de los bordes y unidos a ellos (no un blanco en medio de la foto).

    Se calcula sobre una copia pequeña (crecer la región es iterativo) y se devuelve del tamaño original, suavizada."""
    import numpy as np
    from PIL import Image, ImageFilter
    chica = img.convert("RGB").copy()
    chica.thumbnail((480, 480))
    a = np.asarray(chica, dtype=np.int16)
    borde = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]])
    fondo = np.median(borde, axis=0)
    parecido = np.abs(a - fondo).max(axis=2) <= tolerancia
    region = np.zeros_like(parecido)
    region[0], region[-1], region[:, 0], region[:, -1] = parecido[0], parecido[-1], parecido[:, 0], parecido[:, -1]
    for _ in range(max(a.shape[:2]) * 2):        # crece por los vecinos parecidos hasta que no cambie
        nueva = region.copy()
        nueva[1:] |= region[:-1]
        nueva[:-1] |= region[1:]
        nueva[:, 1:] |= region[:, :-1]
        nueva[:, :-1] |= region[:, 1:]
        nueva &= parecido
        if (nueva == region).all():
            break
        region = nueva
    mascara = Image.fromarray(np.where(region, 0, 255).astype(np.uint8)).resize(img.size, Image.Resampling.BILINEAR)
    return mascara.filter(ImageFilter.GaussianBlur(1.2)), region.mean()


@operacion("quitar_fondo", "Medios", "Eliminar fondo",
           "Quita el fondo liso (blanco, de color o de estudio) que rodea al objeto y deja un PNG transparente.",
           entrada="medios", extensiones=IMG, sufijo="sin_fondo", requiere=("py:PIL", "py:numpy"),
           parametros=(Parametro("tolerancia", "Tolerancia (qué tan distinto puede ser el fondo)", "entero", 40,
                                 minimo=1, maximo=200),
                       Parametro("relleno", "Poner otro color en vez de transparencia", "color", "", grupo="Más opciones",
                                 ayuda="vacío = transparente")),
           palabras=("remove background", "transparente", "recortar fondo", "png", "producto", "sin fondo"))
def quitar_fondo(ctx):
    from PIL import Image, ImageChops
    destino = ctx.salida(extension=".png" if not ctx.p("relleno") else f".{_formato_de(ctx.entrada)}")
    if ctx.simular:
        return Resultado(plan=[f"{ctx.entrada.name}: quitar el fondo → {destino.name}"])
    img = _abrir_imagen(ctx.entrada, ctx).convert("RGBA")
    mascara, proporcion = _mascara_fondo(img, ctx.p("tolerancia"))
    if proporcion < 0.01:
        raise ErrorOperacion("No se encontró un fondo liso en los bordes; suba la tolerancia.")
    if proporcion > 0.98:
        raise ErrorOperacion("Toda la imagen parece fondo; baje la tolerancia.")
    img.putalpha(ImageChops.darker(img.getchannel("A"), mascara))   # lo ya transparente sigue transparente
    if ctx.p("relleno"):
        fondo = Image.new("RGBA", img.size, (*_color(ctx.p("relleno")), 255))
        fondo.alpha_composite(img)
        img = fondo.convert("RGB")
        return Resultado([_guardar_imagen(img, destino, _formato_de(ctx.entrada), 92)], {"fondo": round(proporcion, 3)})
    return Resultado([_guardar_imagen(img, destino, "png", 90)], {"fondo": round(proporcion, 3)})


@operacion("pixelar", "Medios", "Pixelar o desenfocar",
           "Oculta una cara, una placa o un dato: pixela o desenfoca la zona marcada (o toda la imagen).",
           entrada="medios", extensiones=IMG, sufijo="pixelada", requiere=("py:PIL",),
           parametros=(Parametro("caja", "Zona (x,y,ancho,alto)", "texto", "", vista="caja",
                                 ayuda="En píxeles; vacío = toda la imagen"),
                       Parametro("efecto", "Efecto", "opcion", "pixelar",
                                 opciones=(("pixelar", "Pixelar"), ("desenfocar", "Desenfocar"), ("tapar", "Tapar con negro"))),
                       Parametro("intensidad", "Intensidad", "entero", 12, minimo=2, maximo=100),
                       Parametro("calidad", "Calidad", "entero", 90, minimo=10, maximo=100, grupo="Más opciones")),
           palabras=("cara", "censurar", "anonimizar", "placa", "matrícula", "privacidad", "blur", "difuminar"))
def pixelar(ctx):
    from PIL import Image, ImageFilter
    img = _abrir_imagen(ctx.entrada, ctx)
    w, h = img.size
    if ctx.p("caja"):
        try:
            x, y, cw, ch = (int(float(v)) for v in ctx.p("caja").split(","))
        except ValueError as e:
            raise ErrorOperacion("Escriba la zona como x,y,ancho,alto.") from e
        x, y = max(0, x), max(0, y)
        cw, ch = min(cw, w - x), min(ch, h - y)
        if cw < 1 or ch < 1:
            raise ErrorOperacion(f"La zona queda fuera de la imagen ({w}×{h}).")
    else:
        x, y, cw, ch = 0, 0, w, h
    formato = _formato_de(ctx.entrada)
    destino = ctx.salida(extension=f".{formato}")
    if ctx.simular:
        return Resultado(plan=[f"{ctx.p('efecto')} {cw}×{ch} en ({x},{y}) → {destino.name}"])
    zona = img.crop((x, y, x + cw, y + ch))
    n = ctx.p("intensidad")
    if ctx.p("efecto") == "pixelar":
        bloque = max(2, round(max(cw, ch) / max(2, 100 // n * 2)))
        zona = zona.resize((max(1, cw // bloque), max(1, ch // bloque)), Image.Resampling.BILINEAR)
        zona = zona.resize((cw, ch), Image.Resampling.NEAREST)
    elif ctx.p("efecto") == "desenfocar":
        zona = zona.filter(ImageFilter.GaussianBlur(max(cw, ch) * n / 400))
    else:
        zona = Image.new(zona.mode, zona.size, "black")
    img = img.copy()
    img.paste(zona, (x, y))
    return Resultado([_guardar_imagen(img, destino, formato, ctx.p("calidad"))])


# --- PDF ----------------------------------------------------------------------------------------------------------


@operacion("recortar_pdf", "Editar", "Recortar PDF",
           "Quita los márgenes en blanco (solo) o los milímetros que se digan de cada lado, en todas o en algunas páginas.",
           sufijo="recortado", requiere=("py:pymupdf",),
           parametros=(Parametro("modo", "Cómo", "opcion", "auto",
                                 opciones=(("auto", "Al contenido (quita el blanco)"), ("margenes", "Por márgenes"))),
                       Parametro("holgura", "Holgura alrededor del contenido (mm)", "decimal", 3.0, minimo=0, maximo=50,
                                 si=("modo", "auto")),
                       Parametro("arriba", "Arriba (mm)", "decimal", 10.0, minimo=0, si=("modo", "margenes")),
                       Parametro("abajo", "Abajo (mm)", "decimal", 10.0, minimo=0, si=("modo", "margenes")),
                       Parametro("izquierda", "Izquierda (mm)", "decimal", 10.0, minimo=0, si=("modo", "margenes")),
                       Parametro("derecha", "Derecha (mm)", "decimal", 10.0, minimo=0, si=("modo", "margenes")),
                       Parametro("paginas", "Páginas (vacío = todas)", "paginas", "")),
           palabras=("crop", "márgenes", "bordes", "recortar márgenes", "área"))
def recortar_pdf(ctx):
    import pymupdf
    mm = 72 / 25.4
    destino = ctx.salida()
    with pymupdf.open(ctx.entrada) as doc:
        if doc.needs_pass:
            raise ErrorOperacion(f"{ctx.entrada.name} tiene contraseña: quítela primero.")
        indices = interpretar_paginas(ctx.p("paginas"), len(doc))
        if ctx.simular:
            return Resultado(plan=[f"recortar {len(indices)} página(s) ({ctx.p('modo')}) → {destino.name}"])
        recortadas = 0
        for k, n in enumerate(indices):
            ctx.avisar(k / len(indices), f"página {n + 1}")
            pagina = doc[n]
            visible = pagina.rect
            if ctx.p("modo") == "auto":
                pix = pagina.get_pixmap(matrix=pymupdf.Matrix(1, 1), alpha=False, colorspace=pymupdf.csGRAY)
                caja = _caja_tinta(pix)
                if caja is None:                  # una página en blanco no se toca
                    continue
                h = ctx.p("holgura") * mm
                nueva = pymupdf.Rect(caja[0] - h, caja[1] - h, caja[2] + h, caja[3] + h) & visible
            else:
                nueva = pymupdf.Rect(visible.x0 + ctx.p("izquierda") * mm, visible.y0 + ctx.p("arriba") * mm,
                                     visible.x1 - ctx.p("derecha") * mm, visible.y1 - ctx.p("abajo") * mm)
            if nueva.is_empty or nueva.width < 36 or nueva.height < 36:
                raise ErrorOperacion(f"Página {n + 1}: los márgenes se comen la página.")
            sin_giro = nueva * pagina.derotation_matrix
            sin_giro.normalize()
            pagina.set_cropbox(sin_giro)
            recortadas += 1
        if not recortadas:
            raise ErrorOperacion("No había nada que recortar: las páginas elegidas están en blanco.")
        doc.save(destino, garbage=3, deflate=True)
    return Resultado([destino], {"recortadas": recortadas})


def _caja_tinta(pix, umbral: int = 245) -> tuple[int, int, int, int] | None:
    """El rectángulo (x0, y0, x1, y1) que encierra lo que no es blanco en un mapa de grises de PyMuPDF."""
    import numpy as np
    a = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.stride)[:, :pix.width]
    tinta = a < umbral
    filas, columnas = np.flatnonzero(tinta.any(axis=1)), np.flatnonzero(tinta.any(axis=0))
    if not len(filas):
        return None
    return int(columnas[0]), int(filas[0]), int(columnas[-1]) + 1, int(filas[-1]) + 1


@operacion("pdf_a_powerpoint", "Convertir", "PDF a PowerPoint",
           "Cada página del PDF pasa a ser una diapositiva de un PPTX, con la misma apariencia.",
           sufijo="presentacion", requiere=("py:pymupdf", "py:pptx"),
           parametros=(Parametro("ppp", "Resolución (ppp)", "entero", 150, minimo=72, maximo=300),
                       Parametro("paginas", "Páginas (vacío = todas)", "paginas", "")),
           palabras=("pptx", "presentación", "diapositivas", "powerpoint", "ppt"))
def pdf_a_powerpoint(ctx):
    import io

    import pymupdf
    from pptx import Presentation
    from pptx.util import Emu
    destino = ctx.salida(extension=".pptx")
    with pymupdf.open(ctx.entrada) as doc:
        indices = interpretar_paginas(ctx.p("paginas"), len(doc))
        if ctx.simular:
            return Resultado(plan=[f"{len(indices)} diapositiva(s) → {destino.name}"])
        primera = doc[indices[0]].rect
        pres = Presentation()
        emu = 12700                                           # EMU por punto
        pres.slide_width, pres.slide_height = Emu(int(primera.width * emu)), Emu(int(primera.height * emu))
        vacia = pres.slide_layouts[6]
        for k, n in enumerate(indices):
            ctx.avisar(k / len(indices), f"página {n + 1}")
            pix = doc[n].get_pixmap(dpi=ctx.p("ppp"), alpha=False)
            diapo = pres.slides.add_slide(vacia)
            diapo.shapes.add_picture(io.BytesIO(pix.tobytes("png")), 0, 0, width=pres.slide_width, height=pres.slide_height)
        pres.save(destino)
    return Resultado([destino], {"diapositivas": len(indices)})


def _chrome() -> str:
    for nombre in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge"):
        if ruta := shutil.which(nombre):
            return ruta
    raise ErrorOperacion("Para convertir páginas web hace falta Google Chrome o Chromium.")


def _destino_web(ctx, url: str, extension: str) -> Path:
    from urllib.parse import urlparse

    from raphi.motor.audio_video import carpeta_de_descargas
    if not url.startswith(("http://", "https://", "file://")):
        raise ErrorOperacion("Escriba la dirección completa, con http:// o https://.")
    carpeta = Path(ctx.destino) if ctx.destino else carpeta_de_descargas()
    nombre = (urlparse(url).netloc or "pagina").replace("www.", "").replace(":", "_")
    return ctx.salida(nombre=nombre, extension=extension, base=carpeta / f"{nombre}.html")


@operacion("html_a_pdf", "Convertir", "HTML a PDF",
           "Pega la dirección de una página web y obtén un PDF de ella, como al imprimirla.",
           entrada="ninguna", lote=False, minimo_entradas=0, extensiones=(),
           parametros=(Parametro("url", "Dirección de la página", "texto", "", obligatorio=True,
                                 ayuda="https://…"),
                       Parametro("fondo", "Imprimir colores e imágenes de fondo", "casilla", True)),
           palabras=("web", "página web", "url", "sitio", "imprimir página"))
def html_a_pdf(ctx):
    url = ctx.p("url").strip()
    destino = _destino_web(ctx, url, ".pdf")
    if ctx.simular:
        return Resultado(plan=[f"{url} → {destino.name}"])
    destino.parent.mkdir(parents=True, exist_ok=True)
    orden = [_chrome(), "--headless=new", "--disable-gpu", "--no-sandbox", "--no-pdf-header-footer",
             f"--print-to-pdf={destino}", url]
    if not ctx.p("fondo"):
        orden.insert(-1, "--disable-background-graphics")
    correr(orden, timeout=120, mensaje="Chrome no pudo abrir la página")
    if not destino.is_file():
        raise ErrorOperacion("Chrome no produjo el PDF (¿la dirección existe?).")
    return Resultado([destino])


@operacion("html_a_imagen", "Medios", "HTML a imagen",
           "Una captura de una página web en PNG o JPG, del ancho que diga.",
           entrada="ninguna", lote=False, minimo_entradas=0, extensiones=(),
           parametros=(Parametro("url", "Dirección de la página", "texto", "", obligatorio=True, ayuda="https://…"),
                       Parametro("formato", "Formato", "opcion", "png", opciones=(("png", "PNG"), ("jpg", "JPG"))),
                       Parametro("ancho", "Ancho de la ventana (px)", "entero", 1280, minimo=320, maximo=3840),
                       Parametro("alto", "Alto de la captura (px)", "entero", 2000, minimo=240, maximo=16000)),
           palabras=("captura", "screenshot", "web", "página web", "url"))
def html_a_imagen(ctx):
    url = ctx.p("url").strip()
    destino = _destino_web(ctx, url, f".{ctx.p('formato')}")
    if ctx.simular:
        return Resultado(plan=[f"{url} ({ctx.p('ancho')}×{ctx.p('alto')}) → {destino.name}"])
    destino.parent.mkdir(parents=True, exist_ok=True)
    png = Path(ctx.temporal(".png")) if ctx.p("formato") == "jpg" else destino
    correr([_chrome(), "--headless=new", "--disable-gpu", "--no-sandbox", "--hide-scrollbars",
            f"--window-size={ctx.p('ancho')},{ctx.p('alto')}", f"--screenshot={png}", url],
           timeout=120, mensaje="Chrome no pudo abrir la página")
    if not png.is_file() or not png.stat().st_size:
        raise ErrorOperacion("Chrome no produjo la captura (¿la dirección existe?).")
    if ctx.p("formato") == "jpg":
        from PIL import Image
        with Image.open(png) as img:
            _guardar_imagen(img.convert("RGB"), destino, "jpg", 90)
    return Resultado([destino])
