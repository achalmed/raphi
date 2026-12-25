"""Las operaciones que envuelven los backends de medios: descargar, transcribir, acortar subtítulos y fotos (2026-10-31)."""
from __future__ import annotations

import shutil
import subprocess

import pytest

from raphi import motor
from raphi.__main__ import _expandir
from raphi.motor.base import REGISTRO, obtener

NUEVAS = ("descargar", "transcribir", "ajustar_subtitulos", "auditar_fechas_fotos", "ordenar_fotos_por_fecha")



def test_estan_registradas_con_su_ficha():
    for id in NUEVAS:
        ficha = obtener(id).ficha()
        assert ficha["titulo"] and ficha["descripcion"], id
    assert "audio_converter" not in REGISTRO   # el conversor retirado no vuelve como operación


def test_descargar_simula_sin_red_ni_escritura(tmp_path):
    inf = motor.ejecutar("descargar", [], {"url": "https://example.org/a\nhttps://example.org/b"}, destino=tmp_path,
                         simular=True)
    assert inf.ok and len(inf.elementos[0].resultado.plan) == 2
    assert not any(tmp_path.iterdir())


def test_descargar_sin_enlace_es_error_claro():
    with pytest.raises(motor.ErrorOperacion):
        motor.ejecutar("descargar", [], {}, simular=True)


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="falta ffmpeg")
def test_descargar_la_ficha_dice_como_pedirla():
    """La descarga guiada (2026-11-19): enlace y tramo con su vista, lo que depende de otro parámetro con `si`, lo
    demás plegado en «Más opciones» y el botón «Descargar»; ninguna interfaz sabe que es «descargar»."""
    f = obtener("descargar").ficha()
    p = {x["clave"]: x for x in f["parametros"]}
    assert p["url"]["vista"] == "enlace" and p["tramo"]["vista"] == "tramo"
    assert p["calidad"]["si"] == ["modo", "video"] and p["formato_audio"]["si"] == ["modo", "audio"]
    assert {k for k, x in p.items() if x["grupo"]} == {"subtitulos", "subtitulos_auto", "lista", "elementos", "caratula",
                                                       "sponsorblock", "cookies", "transcribir", "idioma_transcripcion",
                                                       "formato_transcripcion"}
    assert f["accion"] == "Descargar"


def test_leer_tramo_entiende_las_tres_clases():
    from raphi.motor.audio_video import leer_tramo
    assert leer_tramo("1:02:00-1:05:30") == {"clase": "abs", "inicio": 3720, "fin": 3930}
    assert leer_tramo("@11:17-@11:22") == {"clase": "reloj", "inicio": 40620, "fin": 40920}   # HH:MM en la hora
    assert leer_tramo("-16:30--14:08") == {"clase": "vivo", "inicio": -990, "fin": -848}
    assert leer_tramo("@23:50 a @00:10")["fin"] == 86400 + 600                                # pasa la medianoche
    for malo in ("1:00", "2:00-1:00", "-1:00-2:00", "ayer-hoy"):
        with pytest.raises(motor.ErrorOperacion):
            leer_tramo(malo)


def test_descargar_rechaza_un_tramo_mal_escrito_antes_de_bajar(tmp_path):
    inf = motor.ejecutar("descargar", [], {"url": "https://example.org/v", "tramo": "de 1 a 2"}, destino=tmp_path)
    assert not inf.ok and "no se entiende" in inf.elementos[0].error and not list(tmp_path.iterdir())


def test_consultar_enlace_rechaza_lo_que_no_es_enlace():
    from raphi.motor.audio_video import consultar_enlace
    with pytest.raises(motor.ErrorOperacion):
        consultar_enlace("no es un enlace")


@pytest.mark.skipif(obtener("transcribir").faltan() != [], reason="falta whisper (programa del sistema)")
def test_transcribir_simula(tmp_path):
    audio = tmp_path / "a.wav"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i", "sine=duration=1", str(audio)], check=True)
    inf = motor.ejecutar("transcribir", [audio], {"formato": "txt"}, simular=True)
    assert inf.ok and "a.txt" in inf.elementos[0].resultado.plan[0]
    assert sorted(p.name for p in tmp_path.iterdir()) == ["a.wav"]


@pytest.mark.skipif(not obtener("ajustar_subtitulos").faltan() == [], reason="falta pysrt")
def test_ajustar_subtitulos_no_toca_el_original(tmp_path):
    srt = tmp_path / "s.srt"
    srt.write_text("1\n00:00:01,000 --> 00:00:04,000\n" + "palabra " * 20 + "\n\n", encoding="utf-8")
    antes = srt.read_bytes()
    inf = motor.ejecutar("ajustar_subtitulos", [srt], {"largo": 25})
    assert inf.ok, inf.elementos[0].error
    salida = inf.archivos[0]
    assert srt.read_bytes() == antes and salida != srt
    assert all(len(l) <= 25 for l in salida.read_text(encoding="utf-8").splitlines() if "-->" not in l)


@pytest.mark.skipif(bool(obtener("ordenar_fotos_por_fecha").faltan()), reason="falta exiftool")
def test_ordenar_fotos_trabaja_sobre_una_copia(tmp_path):
    from PIL import Image
    carpeta = tmp_path / "fotos"
    carpeta.mkdir()
    Image.new("RGB", (16, 16), "red").save(carpeta / "IMG-20250314-WA0007.jpg")
    Image.new("RGB", (16, 16), "blue").save(carpeta / "Screenshot_20240102-101112.jpg", "PNG")   # extensión falsa
    antes = sorted(p.name for p in carpeta.iterdir())
    inf = motor.ejecutar("ordenar_fotos_por_fecha", [carpeta], {})
    assert inf.ok, inf.elementos[0].error
    assert sorted(p.name for p in carpeta.iterdir()) == antes            # el original, intacto
    nombres = {p.name for p in inf.archivos[0].iterdir()}
    assert {"20240102_101112.png", "20250314_wa0007.jpg"} <= nombres


@pytest.mark.skipif(bool(obtener("auditar_fechas_fotos").faltan()), reason="falta exiftool")
def test_auditar_fechas_no_escribe_en_la_carpeta(tmp_path):
    from PIL import Image
    carpeta = tmp_path / "fotos"
    carpeta.mkdir()
    Image.new("RGB", (16, 16), "red").save(carpeta / "IMG-20250314-WA0007.jpg")
    antes = sorted(p.name for p in carpeta.iterdir())
    inf = motor.ejecutar("auditar_fechas_fotos", [carpeta], {}, destino=tmp_path / "s")
    assert inf.ok, inf.elementos[0].error
    assert sorted(p.name for p in carpeta.iterdir()) == antes            # el backend dejaba date_audit.csv dentro
    r = inf.elementos[0].resultado
    assert any("Total auditados" in m for m in r.mensajes) and r.archivos[0].name == "fotos_fechas.csv"


def test_la_cli_expande_carpetas_segun_la_operacion(tmp_path):
    (tmp_path / "sub").mkdir()
    for n in ("a.mp3", "b.txt", "sub/c.ogg"):
        (tmp_path / n).write_bytes(b"x")
    audio = obtener("convertir_audio")
    assert [p.split("/")[-1] for p in _expandir([str(tmp_path)], audio, False)] == ["a.mp3"]
    assert {p.split("/")[-1] for p in _expandir([str(tmp_path)], audio, True)} == {"a.mp3", "c.ogg"}
    assert _expandir([str(tmp_path)], obtener("ordenar_fotos_por_fecha"), False) == [str(tmp_path)]


PAGINA_DE_NOTA = """<html><head>
<script type="application/ld+json">{"@context":"https://schema.org","@type":"NewsArticle","headline":"Nota",
"video":[{"@type":"VideoObject","name":"El video de la nota","embedUrl":"https://mdstrm.com/embed/6b17444e936bff637a666cda",
"contentUrl":"https://mdstrm.com/video/6b17444e936bff637a666cda.mp4"}]}</script></head><body>
<noscript><iframe src="https://mdstrm.com/embed/6541711ae7180b10e5c8e744"></iframe></noscript></body></html>"""


def test_el_video_de_la_nota_es_el_que_declara_su_json_ld_no_el_primer_iframe():
    """canaln.pe (2026-12-07): el primer iframe es un promocional de `<noscript>`; el de la nota está en su JSON-LD."""
    from raphi.motor.audio_video import video_de_la_pagina
    assert video_de_la_pagina(PAGINA_DE_NOTA, "https://canaln.pe/a") == "https://mdstrm.com/embed/6b17444e936bff637a666cda"
    solo_archivo = '<script type="application/ld+json">{"@graph":[{"@type":["VideoObject"],"contentUrl":"/v.mp4"}]}</script>'
    assert video_de_la_pagina(solo_archivo, "https://diario.pe/nota") == "https://diario.pe/v.mp4"
    assert video_de_la_pagina('<script type="application/ld+json">{roto</script>', "https://x.pe") is None
    assert video_de_la_pagina("<p>sin datos</p>", "https://x.pe") is None


def test_resolver_enlace_lee_la_pagina_solo_si_yt_dlp_no_conoce_el_sitio(monkeypatch):
    pytest.importorskip("yt_dlp")
    import io
    import urllib.request
    from raphi.motor import audio_video as av
    pedidas = []

    class Respuesta(io.BytesIO):
        headers = type("H", (), {"get_content_type": lambda s: "text/html", "get_content_charset": lambda s: "utf-8"})()
        def geturl(self): return pedidas[-1]
        def __enter__(self): return self
        def __exit__(self, *a): return False

    def abrir(req, timeout=0):
        pedidas.append(req.full_url)
        return Respuesta(PAGINA_DE_NOTA.encode())
    monkeypatch.setattr(urllib.request, "urlopen", abrir)
    monkeypatch.setattr(av, "_RESUELTOS", {})
    youtube = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
    assert av.resolver_enlace(youtube) == youtube and not pedidas          # sitio conocido: ni se mira la página
    nota = "https://canaln.pe/actualidad/una-nota-n1"
    assert av.resolver_enlace(nota) == "https://mdstrm.com/embed/6b17444e936bff637a666cda" and pedidas == [nota]


def test_descargar_y_transcribir_un_enlace(tmp_path, monkeypatch):
    """Muyu y la web (2026-12-08): «Transcribir» en la rueda de un enlace; sin Whisper, lo dice antes de bajar nada."""
    from raphi.motor import audio_video as av
    manera = next(o for o in av.opciones_para_enlaces(["https://www.youtube.com/watch?v=x"]) if o["etiqueta"] == "Transcribir")
    assert manera["params"]["transcribir"] and manera["params"]["modo"] == "audio" and not manera["pide"]
    assert manera.get("faltan", []) == obtener("transcribir").faltan()
    from raphi.motor import base
    real = base.disponible
    monkeypatch.setattr(base, "disponible", lambda r: r != "whisper" and real(r))
    inf = motor.ejecutar("descargar", [], {"url": "https://example.org/v", "transcribir": True}, destino=tmp_path)
    assert not inf.ok and "whisper" in inf.elementos[0].error and not list(tmp_path.iterdir())
    monkeypatch.setattr(base, "disponible", lambda r: True)
    inf = motor.ejecutar("descargar", [], {"url": "https://example.org/v", "transcribir": True,
                                           "formato_transcripcion": "txt"}, destino=tmp_path, simular=True)
    assert inf.ok and "transcripción (txt)" in inf.elementos[0].resultado.plan[0]


def test_un_audio_sin_voz_no_es_una_salida_que_no_se_escribio(tmp_path):
    """Sin voz, Whisper deja el .srt y el .txt vacíos (2026-12-24): con otros formatos al lado, siguen esos; solos, se dice."""
    from raphi.motor import audio_video
    from raphi.motor.base import ErrorOperacion

    for nombre, texto in (("a.srt", ""), ("a.txt", ""), ("a.json", '{"segments": []}')):
        (tmp_path / nombre).write_text(texto)
    audio_video._quitar_vacios(tmp_path)
    assert [p.name for p in tmp_path.iterdir()] == ["a.json"]
    solo = tmp_path / "solo"
    solo.mkdir()
    (solo / "a.srt").write_text("")
    with pytest.raises(ErrorOperacion, match="ninguna voz"):
        audio_video._quitar_vacios(solo)
