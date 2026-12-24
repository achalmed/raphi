"""tests/studio/test_controladores.py — los controladores de la ventana en proceso (sin QML) sobre los archivos de muestra:
espacio (vistas y filtros), archivos (la lista), herramientas (el catálogo desde las fichas, los filtros por área, por la
búsqueda y por
los archivos que aceptan, la actual con sus campos y sus opciones recordadas, la salida), trabajos y operaciones (F5
simula como trabajo, Ctrl+Intro aplica, la cola, el resultado con su vista previa, la CLI de solo lectura). Con el
.venv del repo corre el motor de verdad (convertir subtítulos y rotar un PDF); nada descarga ni transcribe."""
from __future__ import annotations

import time
from pathlib import Path

import pytest

from conftest import MOTOR, requiere_binding, requiere_motor

from test_servicios import FICHAS_MINIMAS


def _esperar(app, tareas, trabajos=None, segundos=240):
    inicio = time.monotonic()
    while (tareas.activa or (trabajos is not None and trabajos.enCurso)) and time.monotonic() - inicio < segundos:
        app.processEvents()
        time.sleep(0.05)
    app.processEvents()


@pytest.fixture
def piezas(app, muestra, ajustes_temporales):
    from gui_comun.consola import Consola
    from gui_comun.tareas import Tareas
    from escritorio.studio.controladores.ajustes import Ajustes
    from escritorio.studio.controladores.archivos import Archivos
    from escritorio.studio.controladores.espacio import Espacio
    from escritorio.studio.controladores.herramientas import Herramientas
    from escritorio.studio.controladores.operaciones import Operaciones
    from escritorio.studio.controladores.trabajos import Trabajos
    from escritorio.studio.servicios import fichas as svc_fichas
    cache = ajustes_temporales / "cache" / "studio"
    consola = Consola()
    tareas = Tareas(consola)
    ajustes = Ajustes()
    espacio = Espacio(consola, ajustes)
    archivos = Archivos(consola)
    herramientas = Herramientas(espacio, archivos, consola, tareas, cache=cache)
    if MOTOR:
        assert herramientas.releer_ahora()
    else:
        svc_fichas.guardar_cache(cache / "fichas.json", FICHAS_MINIMAS)
        assert herramientas.cargar_cache()
    trabajos = Trabajos(espacio, herramientas, consola, tareas, cache=cache)
    operaciones = Operaciones(espacio, herramientas, archivos, trabajos, consola, tareas, cache=cache)
    herramientas.actualCambiado.connect(lambda: herramientas.hayActual and operaciones.fijar("herramienta"))
    yield dict(consola=consola, tareas=tareas, espacio=espacio, archivos=archivos, herramientas=herramientas, trabajos=trabajos, operaciones=operaciones,
               ajustes=ajustes, muestra=muestra, cache=cache)
    _esperar(app, tareas, trabajos, 10)


@requiere_binding
def test_espacio_y_archivos(piezas):
    e, a, m = piezas["espacio"], piezas["archivos"], piezas["muestra"]
    assert e.vista == "catalogo" and e.area == "" and e.textoArea == "Todas las herramientas"
    e.fijarArea("audio")
    assert e.area == "audio" and e.textoArea == "Audio" and e.vista == "catalogo"
    e.fijarVista("cola")
    e.fijarGrupo("hechos")
    assert e.vista == "cola" and e.grupo == "hechos" and e.textoGrupo == "Hechos"
    e.fijarBusqueda("vídeo")
    assert e.vista == "catalogo" and e.busqueda == "vídeo" and "«vídeo»" in e.textoFiltro
    e.fijarArea("no-existe")
    assert e.area == ""
    assert a.total == 0 and a.resumen == "sin archivos"
    assert a.agregar([str(m.archivos["pdf"]), str(m.archivos["pdf"]), "/no/existe.pdf", m.archivos["otro"].as_uri()]) == 2
    assert a.total == 2 and a.rutas == [str(m.archivos["pdf"]), str(m.archivos["otro"])] and a.resumen.startswith("2 archivos: oficio.pdf, anexo.pdf")
    assert a.modelo.fila(0)["tipo"] == "PDF" and a.carpetaComun == str(m.archivos["pdf"].parent)
    a.quitar(0)
    assert a.rutas == [str(m.archivos["otro"])]
    a.vaciar()
    assert a.total == 0


def _refs_visibles(h) -> list:
    return [h.modelo.sourceModel().fila(h.modelo.filaOrigen(i))["ref"] for i in range(h.modelo.filas)]


@requiere_binding
def test_herramientas_catalogo_filtros_y_actual(piezas):
    h, e, a, m = piezas["herramientas"], piezas["espacio"], piezas["archivos"], piezas["muestra"]
    assert h.total >= 4 and h.listas >= 2 and h.porArea[""] == h.total and h.visibles == h.total
    assert "pdf" in {f["familia"] for f in (h.ficha(r) for r in h.refs)} and any(h.ficha(r)["es_receta"] for r in h.refs)
    fila = h.modelo.sourceModel().fila(0)
    assert {"titulo", "descripcion", "icono", "areaTexto", "formatos", "disponible", "estado"} <= set(fila)
    e.fijarArea("recetas")
    assert h.modelo.filas >= 1 and all(h.ficha(r)["es_receta"] for r in _refs_visibles(h))
    e.fijarArea("transcripcion")
    assert "convertir_subtitulos" in _refs_visibles(h)
    e.fijarArea("")
    e.fijarBusqueda("subtitulos")                      # sin tilde encuentra «subtítulos»
    assert "convertir_subtitulos" in _refs_visibles(h) and "unir" not in _refs_visibles(h)
    e.fijarBusqueda("")
    a.agregar([str(m.archivos["srt"])])
    e.fijarSoloAceptan(True)
    aceptan = h.queAceptan()
    assert "convertir_subtitulos" in aceptan and "unir" not in aceptan and h.modelo.filas == len(aceptan)
    assert h.irA("convertir_subtitulos") and h.hayActual and h.titulo == "Convertir subtítulos" and h.familia == "audio_video" and h.aceptaLosArchivos
    assert e.vista == "herramienta" and h.textoAreas.startswith("Transcripción") and h.formatos == "SRT VTT"
    assert h.campos == [] and h.resumenMarkdown.startswith("# Convertir subtítulos")
    assert h.irA("unir") and e.vista == "herramienta"
    assert [c["clave"] for c in h.campos][:1] == ["nombre"] and h.valores == {} and h.minimoEntradas == 2 and not h.aceptaLosArchivos
    h.fijarValor("nombre", "paquete")
    assert h.valores == {"nombre": "paquete"} and h.textoOpciones == "nombre = paquete"
    h.irA("convertir_subtitulos")
    h.irA("unir")
    assert h.valores == {"nombre": "paquete"}                                   # se recuerdan por herramienta
    h.restablecerOpciones()
    assert h.valores == {}
    assert h.destinoEfectivo == "junto a cada original"
    h.fijarDestino(str(m.raiz))
    assert h.enCarpeta and h.destinoEfectivo == str(m.raiz)
    h.fijarEnCarpeta(False)
    assert h.destinoEfectivo == "junto a cada original"
    nombres = [x["texto"] for x in h.entradas_paleta("")]
    assert "Unir PDF" in nombres


@requiere_binding
def test_paleta_del_taller(piezas):
    """La paleta del taller (rediseño del 2026-11-18): lo visible agrupado por familia en el orden PDF, imágenes, audio y
    video, documentos…; con entradas, cada herramienta dice si sirve para ellas; los filtros de siempre deciden qué entra."""
    from escritorio.studio import familias
    h, e, a, m = piezas["herramientas"], piezas["espacio"], piezas["archivos"], piezas["muestra"]
    grupos = h.paleta
    orden = [g["familia"] for g in grupos]
    assert orden == [f for f in familias.ORDEN_PALETA if f in orden] and orden[0] == "pdf" and "recetas" in orden
    assert sum(len(g["herramientas"]) for g in grupos) == h.visibles == h.total
    assert grupos[0]["texto"] == "PDF" and grupos[0]["icono"] and grupos[0]["descripcion"]
    assert all(x["familia"] == g["familia"] for g in grupos for x in g["herramientas"])
    assert not any(x["sirve"] for g in grupos for x in g["herramientas"])               # sin entradas, ninguna «sirve»
    a.agregar([str(m.archivos["srt"])])
    sirven = {x["ref"] for g in h.paleta for x in g["herramientas"] if x["sirve"]}
    assert sirven == set(h.queAceptan()) and "convertir_subtitulos" in sirven
    e.fijarSoloAceptan(True)
    assert {x["ref"] for g in h.paleta for x in g["herramientas"]} == sirven
    e.fijarSoloAceptan(False)
    e.fijarBusqueda("subtitulos")
    assert {x["ref"] for g in h.paleta for x in g["herramientas"]} >= {"convertir_subtitulos"} and "unir" not in {x["ref"] for g in h.paleta for x in g["herramientas"]}
    e.fijarBusqueda("no-hay-ninguna-asi")
    assert h.paleta == []


@requiere_binding
def test_operaciones_sin_poder(piezas):
    o, h, a, m = piezas["operaciones"], piezas["herramientas"], piezas["archivos"], piezas["muestra"]
    assert o.actual == "herramienta" and not o.puedeSimular and o.motivoNoSimular == "Ninguna herramienta abierta."
    h.irA("unir")
    assert "necesita al menos 2" in o.motivoNoSimular
    a.agregar([str(m.archivos["pdf"]), str(m.archivos["srt"])])
    assert "acepta PDF" in o.motivoNoSimular
    a.vaciar()
    a.agregar([str(m.archivos["pdf"]), str(m.archivos["otro"])])
    assert o.puedeSimular and o.puedeAplicar and o.escribe and o.verbo == "Simular"
    assert o.ordenSimular.startswith("operación unir · 2 archivo(s)") and "simulada" in o.ordenSimular and "de verdad" in o.ordenAplicar
    assert "Herramienta: Unir PDF" in o.textoConfirmacion and "Archivos: 2 archivos" in o.textoConfirmacion
    h.fijarEnCarpeta(True)
    h.fijarDestino("")
    assert "Falta la carpeta de salida" in o.motivoNoSimular
    o.fijar("doctor")
    assert o.puedeSimular and not o.escribe and o.verbo == "Ejecutar" and o.motivoNoAplicar.startswith("Solo lectura")
    o.fijar("formatos")
    assert o.puedeSimular and o.ordenSimular.endswith("anexo.pdf")


@requiere_binding
@requiere_motor
def test_trabajos_simular_aplicar_y_la_cli(piezas, app):
    o, h, a, t, tr, m = piezas["operaciones"], piezas["herramientas"], piezas["archivos"], piezas["trabajos"], piezas["tareas"], piezas["muestra"]
    a.agregar([str(m.archivos["srt"])])
    assert h.irA("convertir_subtitulos") and o.actual == "herramienta" and o.puedeSimular
    terminados = []
    t.terminado.connect(lambda i, s, e: terminados.append((i, s, e)))
    assert o.simular()
    _esperar(app, tr, t)
    assert terminados and terminados[0][1] is True and terminados[0][2] == "hecho"
    assert t.hayActual and t.simulado and t.estado == "hecho" and "entrevista.srt → entrevista.vtt" in t.resultado and t.nSalidas == 0
    assert t.contadores == {"todos": 1, "en_cola": 0, "en_curso": 0, "hechos": 1, "con_error": 0} and t.resumen == "1 trabajo: 1 hecho"
    assert o.aplicar()
    _esperar(app, tr, t)
    assert t.estado == "hecho" and not t.simulado and t.nSalidas == 1 and t.salidas[0].endswith("entrevista.vtt") and t.vistaPrevia == "texto" and "WEBVTT" in t.textoSalida
    assert t.registro.startswith("✓ ") and t.salidasModelo.fila(0)["nombre"] == "entrevista.vtt" and t.duracion.endswith("s")
    assert m.archivos["srt"].read_text(encoding="utf-8").startswith("1\n")                       # el original no se toca
    assert (m.archivos["srt"].parent / "entrevista.vtt").is_file()
    assert t.ultimoDe("convertir_subtitulos")["estado"] == "hecho" and t.filaDe(t.id) >= 0
    # un PDF rotado a otra carpeta, dos en cola: uno tras otro
    a.vaciar()
    a.agregar([str(m.archivos["pdf"])])
    assert h.irA("rotar")
    h.fijarValor("angulo", "180")
    h.fijarDestino(str(m.raiz / "salida"))
    assert o.aplicar() and o.aplicar()
    assert t.contadores["en_curso"] + t.contadores["en_cola"] == 2
    _esperar(app, tr, t)
    assert t.contadores == {"todos": 4, "en_cola": 0, "en_curso": 0, "hechos": 4, "con_error": 0}
    assert not t.enCurso and t.progresoEnCurso == 0 and t.tituloEnCurso == "" and t.mensajeEnCurso == ""   # el panel del taller, en reposo
    assert [f["seccion"] for f in t.modelo.sourceModel().todas()] == ["Hechos"] * 4             # la cola por secciones
    assert sorted(p.name for p in (m.raiz / "salida").iterdir()) == ["oficio_rotado-2.pdf", "oficio_rotado.pdf"]
    assert m.archivos["pdf"].stat().st_size > 0
    # repetir: el mismo trabajo (entradas, opciones, salida) otra vez a la cola, sin pisar lo anterior
    rotado = t.id
    nuevo = t.repetir(rotado)
    assert nuevo and nuevo != rotado
    _esperar(app, tr, t)
    assert t.contadores["hechos"] == 5 and "oficio_rotado-3.pdf" in {p.name for p in (m.raiz / "salida").iterdir()}
    # un trabajo que falla por archivo (un PDF que no es PDF): con error, con su mensaje
    malo = m.raiz / "malo.pdf"
    malo.write_text("esto no es un PDF", encoding="utf-8")
    a.vaciar()
    a.agregar([str(malo)])
    assert o.aplicar()
    _esperar(app, tr, t)
    assert t.estado == "fallido" and t.contadores["con_error"] == 1 and "malo.pdf" in t.resultado
    # el panel de la cola del taller ve la cola entera aunque la vista Cola filtre por grupo
    piezas["espacio"].fijarGrupo("con_error")
    assert t.modelo.filas == 1 and len(t.modeloCompleto.todas()) == t.total == 6
    malo.unlink()
    avisos = []
    t.aviso.connect(lambda texto, tipo: avisos.append(texto))
    assert t.repetir(t.id) == "" and "ya no existe malo.pdf" in avisos[-1]      # sin su entrada, no se repite
    # la CLI de solo lectura
    o.fijar("doctor")
    assert o.simular()
    _esperar(app, tr, t)
    assert "operaciones disponibles" in o.salida
    t.limpiarHechos()
    assert t.total == 0 and not t.hayActual


@requiere_binding
def test_lista_de_trabajos_persistida(piezas, muestra):
    t, c = piezas["trabajos"], piezas["cache"]
    ident = t.encolar("receta:para-enviar", "Para enviar", [str(muestra.archivos["pdf"])], {}, "", True)
    assert t.hayActual and t.id == ident
    from escritorio.studio.servicios import trabajos as svc
    lista = svc.Lista(c / "trabajos.json")
    assert lista.por_id(ident) is not None


@requiere_binding
def test_vista_previa_de_cada_tipo(piezas, app):
    from escritorio.studio.controladores.vista import Vista
    m = piezas["muestra"]
    v = Vista(piezas["cache"])
    try:
        v.mostrar(str(m.archivos["png"]))
        assert v.tipo == "imagen" and v.url.startswith("file://") and v.descripcion.startswith("Imagen PNG")
        v.mostrar(str(m.archivos["wav"]))
        assert v.tipo == "audio" and v.url.endswith("entrevista.wav")
        v.mostrar(str(m.archivos["srt"]))
        assert v.tipo == "texto" and "Hola, buenas tardes" in v.texto
        v.mostrar(str(m.archivos["carpeta"]))
        assert v.tipo == "carpeta" and v.url == ""
        v.mostrar(str(m.archivos["pdf"]))
        if v.paginas.filas:                                   # con poppler
            assert v.tipo == "pdf" and v.paginas.filas == 2 and "2 páginas" in v.descripcion
            assert v.renderizar_ya(1).endswith(".png") and v.paginas.fila(0)["imagen"].startswith("file://")
        v.mostrar("")
        assert v.tipo == "" and v.ruta == ""
    finally:
        v.apagar()


# ---------------------------------------------------------------------- modernización del 2026-12-24
@requiere_binding
def test_favoritas_y_recientes_en_la_portada(piezas):
    """La portada del catálogo: «Favoritas» y «Recientes» antes de las familias, solo sin área ni búsqueda; se recuerdan
    entre sesiones; cada tarjeta dice si es favorita y lleva el color de su familia; `inicio` numera el recorrido."""
    from escritorio.studio.controladores.herramientas import MAX_RECIENTES, Herramientas
    h, e, t = piezas["herramientas"], piezas["espacio"], piezas["trabajos"]
    refs = h.refs
    una, otra = refs[0], refs[-1]
    assert h.favoritas == [] and h.recientes == [] and not any(g["portada"] for g in h.paleta)
    cambios = []
    h.cambiado.connect(lambda: cambios.append(1))
    h.alternarFavorita(una)
    assert cambios and h.esFavorita(una) and h.favoritas == [una]
    grupos = h.paleta
    assert grupos[0]["familia"] == "favoritas" and grupos[0]["portada"] and [x["ref"] for x in grupos[0]["herramientas"]] == [una]
    assert grupos[0]["herramientas"][0]["favorita"] and grupos[0]["herramientas"][0]["rol"]
    # la favorita sigue además en su familia, marcada; el recorrido con las flechas numera todas las tarjetas
    assert sum(1 for g in grupos for x in g["herramientas"] if x["ref"] == una and x["favorita"]) == 2
    assert [g["inicio"] for g in grupos] == [sum(len(x["herramientas"]) for x in grupos[:i]) for i in range(len(grupos))]
    assert h.primeraVisible() == una
    # usar una herramienta (un trabajo encolado) la pone al frente de «Recientes», sin repetirla y con tope
    h.registrarUso(otra)
    h.registrarUso(una)
    h.registrarUso(otra)
    assert h.recientes == [otra, una]
    assert [g["familia"] for g in h.paleta][:2] == ["favoritas", "recientes"]
    for r in refs[:MAX_RECIENTES + 2]:
        h.registrarUso(r)
    assert len(h.recientes) == min(MAX_RECIENTES, len(set(refs[:MAX_RECIENTES + 2])))
    h.registrarUso("no-existe")
    assert "no-existe" not in h.recientes
    # con un área o una búsqueda, la portada no estorba: solo lo que se filtró
    e.fijarBusqueda(h.ficha(una)["titulo"])
    assert not any(g["portada"] for g in h.paleta)
    e.fijarBusqueda("")
    # se recuerdan: otro controlador sobre los mismos ajustes las trae
    otro = Herramientas(e, piezas["archivos"], piezas["consola"], piezas["tareas"], cache=piezas["cache"])
    assert otro.favoritas == [una] and otro.recientes == h.recientes
    # «Favorita» actúa sobre la herramienta abierta o, en el catálogo, sobre la tarjeta con el foco
    e.fijarVista("catalogo")
    assert h.objetivo_favorita() == ""
    h.fijarEnfocada(otra)
    assert h.objetivo_favorita() == otra
    h.irA(una)
    assert h.objetivo_favorita() == una and h.actualFavorita
    h.alternarFavorita(una)
    assert h.favoritas == [] and not h.actualFavorita
    h.olvidarRecientes()
    assert h.recientes == [] and not any(g["portada"] for g in h.paleta)
    assert t.total == 0


@requiere_binding
def test_la_cola_una_seccion_de_cada_cosa(piezas):
    """Las secciones de la cola salían repetidas («Hechos», «Con error», «Hechos») porque los terminados se ordenaban solo
    por fecha: ahora en curso, en cola, con error y hechos, cada una una vez y, dentro, lo más reciente primero."""
    from escritorio.studio.servicios import trabajos as svc
    t = piezas["trabajos"]
    for n, estado in enumerate(("hecho", "fallido", "hecho", "parcial", "cancelado", "en_cola")):
        trabajo = svc.nuevo("x", f"Trabajo {n}", [], {}, "", False)
        trabajo.estado, trabajo.creado, trabajo.fin = estado, 1000.0 + n, (0.0 if estado == "en_cola" else 2000.0 + n)
        t._lista.trabajos.append(trabajo)
    t._pintar()
    filas = t.modeloCompleto.todas()
    secciones = [f["seccion"] for f in filas]
    assert secciones == ["En cola", "Con error", "Con error", "Hechos", "Hechos", "Hechos"]
    assert [s for i, s in enumerate(secciones) if i == 0 or secciones[i - 1] != s] == ["En cola", "Con error", "Hechos"]
    assert [f["titulo"] for f in filas] == ["Trabajo 5", "Trabajo 3", "Trabajo 1", "Trabajo 4", "Trabajo 2", "Trabajo 0"]
    t._lista.trabajos.clear()
    t._pintar()


@requiere_binding
def test_el_panel_de_la_cola_se_pliega_y_se_recuerda(piezas):
    """El panel de la cola (F9): abierto de entrada, se pliega, se recuerda entre sesiones e ir a la cola lo despliega."""
    from escritorio.studio.controladores.espacio import Espacio
    e = piezas["espacio"]
    assert e.colaAbierta
    e.fijarColaAbierta(False)
    assert not e.colaAbierta and not Espacio(piezas["consola"], piezas["ajustes"]).colaAbierta
    e.fijarVista("cola")
    assert e.colaAbierta and e.vista == "cola"
    e.fijarVista("catalogo")


def test_el_ancho_del_panel_de_la_cola_se_recuerda(piezas):
    """El ancho que se le da al panel de la cola al arrastrar su borde se guarda y vuelve en la sesión siguiente (0: el
    de la familia); un valor estropeado en los ajustes no rompe el arranque."""
    from escritorio.studio.controladores.espacio import Espacio
    e = piezas["espacio"]
    assert e.anchoCola == 0
    avisos = []
    e.anchoColaCambiado.connect(lambda: avisos.append(e.anchoCola))
    e.fijarAnchoCola(412)
    e.fijarAnchoCola(412)
    assert e.anchoCola == 412 and avisos == [412]
    assert Espacio(piezas["consola"], piezas["ajustes"]).anchoCola == 412
    e._s.setValue("ventana/cola_ancho", "ancho")
    assert Espacio(piezas["consola"], piezas["ajustes"]).anchoCola == 0
    e.fijarAnchoCola(-5)
    assert e.anchoCola == 0
