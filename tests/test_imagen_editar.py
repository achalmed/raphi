"""Lo que se añadió el 2026-12-19 para igualar a los sitios de herramientas en línea: editar imágenes y recortar PDF."""
from __future__ import annotations

import pytest

from raphi import motor


def correr(op, entradas, salida, **params):
    inf = motor.ejecutar(op, entradas, params, destino=salida)
    assert inf.ok, [e.error for e in inf.elementos]
    return inf


@pytest.fixture
def foto(tmp_path):
    """Un círculo rojo sobre fondo blanco liso, de 400×300: sirve para girar, ampliar y quitar el fondo."""
    from PIL import Image, ImageDraw
    img = Image.new("RGB", (400, 300), "white")
    ImageDraw.Draw(img).ellipse((120, 70, 280, 230), fill=(200, 30, 30))
    ruta = tmp_path / "foto.png"
    img.save(ruta)
    return ruta


def test_girar_y_voltear(foto, salida):
    from PIL import Image
    g = correr("girar_imagen", [foto], salida, angulo="90").archivos[0]
    with Image.open(g) as img:
        assert img.size == (300, 400)
    v = correr("girar_imagen", [foto], salida, angulo="0", voltear="horizontal").archivos[0]
    with Image.open(v) as img:
        assert img.size == (400, 300)
    inf = motor.ejecutar("girar_imagen", [foto], {"angulo": "0"}, destino=salida)
    assert not inf.ok and "Elija" in inf.elementos[0].error


def test_editor_marca_meme_y_pixelar(foto, salida):
    from PIL import Image
    gris = correr("editar_foto", [foto], salida, filtro="blanco_negro", marco=10).archivos[0]
    with Image.open(gris) as img:
        r, g, b = img.convert("RGB").getpixel((200, 150))
        assert r == g == b and img.size == (420, 320)
    assert not motor.ejecutar("editar_foto", [foto], {}, destino=salida).ok      # nada que cambiar
    correr("marca_agua_imagen", [foto], salida, texto="Prueba", posicion="mosaico")
    correr("marca_agua_imagen", [foto], salida, texto="Prueba", posicion="arriba-izquierda")
    m = correr("crear_meme", [foto], salida, arriba="cuando compila", abajo="a la primera").archivos[0]
    with Image.open(m) as img:
        assert img.size == (400, 300)
    p = correr("pixelar", [foto], salida, caja="100,50,200,200").archivos[0]
    with Image.open(p) as img:
        assert img.convert("RGB").getpixel((5, 5)) == (255, 255, 255)        # fuera de la zona, intacto
    assert not motor.ejecutar("pixelar", [foto], {"caja": "900,900,10,10"}, destino=salida).ok


def test_gif_ampliar_y_quitar_fondo(foto, salida, tmp_path):
    from PIL import Image
    otra = tmp_path / "otra.png"
    Image.new("RGB", (400, 300), "navy").save(otra)
    gif = correr("gif_animado", [foto, otra], salida, ancho=200).archivos[0]
    with Image.open(gif) as img:
        assert img.n_frames == 2 and img.size == (200, 150)
    assert not motor.ejecutar("gif_animado", [foto], {}, destino=salida).ok
    a = correr("ampliar_imagen", [foto], salida, factor="3").archivos[0]
    with Image.open(a) as img:
        assert img.size == (1200, 900)
    sin = correr("quitar_fondo", [foto], salida).archivos[0]
    with Image.open(sin) as img:
        assert img.mode == "RGBA" and img.getpixel((5, 5))[3] == 0 and img.getpixel((200, 150))[3] == 255


def test_recortar_pdf(corpus, salida):
    import pymupdf
    with pymupdf.open(corpus["texto"]) as doc:
        antes = doc[0].rect
    auto = correr("recortar_pdf", [corpus["texto"]], salida).archivos[0]
    with pymupdf.open(auto) as doc:
        assert doc[0].rect.width < antes.width and doc[0].rect.height < antes.height
    m = correr("recortar_pdf", [corpus["texto"]], salida, modo="margenes", arriba=20, abajo=20, izquierda=20, derecha=20).archivos[0]
    with pymupdf.open(m) as doc:
        assert abs(doc[0].rect.width - (antes.width - 40 * 72 / 25.4)) < 1
    inf = motor.ejecutar("recortar_pdf", [corpus["texto"]], {"modo": "margenes", "arriba": 400, "abajo": 400}, destino=salida)
    assert not inf.ok and "se comen" in inf.elementos[0].error


def test_html_pide_una_direccion_completa(salida):
    inf = motor.ejecutar("html_a_pdf", [], {"url": "ejemplo.com"}, destino=salida, simular=True)
    assert not inf.ok and "http" in inf.elementos[0].error
