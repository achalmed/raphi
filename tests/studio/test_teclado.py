"""tests/studio/test_teclado.py — Raphi Studio con el teclado, pulsando teclas de verdad sobre la ventana (sin pantalla,
con el Python del sistema y los archivos de muestra; modernización del 2026-12-24): la paleta de herramientas se recorre
con las flechas y es una sola parada del tabulador, Intro abre, Ctrl+D marca la favorita sin perder el foco, desde la
búsqueda la flecha abajo pasa a la paleta e Intro abre la primera; la cola está una sola vez, en su panel, se pliega con
F9, y con el foco en su lista Intro abre el trabajo; F4 abre la salida del motor al pie. No son pruebas de carga: cada
orden se dispara y se comprueba su efecto (ninguna prueba descarga ni transcribe ni toca los archivos del usuario)."""
from __future__ import annotations

import json
import re

from conftest import MOTOR, STUDIO, correr_python, entorno_gui, requiere_sistema

QML = STUDIO / "qml"

TECLADO = """
import sys, json, os, time; sys.path.insert(0, sys.argv[1])
from escritorio.studio import aplicacion, muestra
from gui_comun.nucleo import Aplicacion
from gui_comun.qt import QObject, QMetaObject, Qt
from PySide6.QtCore import QCoreApplication, QEvent
from PySide6.QtGui import QKeyEvent
from PySide6.QtQml import QQmlExpression, qmlContext
m = muestra.crear(os.environ["RAPHI_STUDIO_MUESTRA"])
app = Aplicacion("raphi", "Raphi Studio", version="prueba", organizacion="raphi-pruebas", nombre_ajustes="Raphi Studio pruebas")
piezas = aplicacion.construir(app)
errores = []
app.motor.warnings.connect(lambda avisos: errores.extend(a.toString() for a in avisos))
ok = app.cargar(aplicacion.QML_DIR / "Main.qml")
raiz = app.motor.rootObjects()[0]
a, h, ar, t, o, e = piezas["acciones"], piezas["herramientas"], piezas["archivos"], piezas["trabajos"], piezas["operaciones"], piezas["espacio"]
raiz.setProperty("width", 1440); raiz.setProperty("height", 900)
raiz.show(); raiz.requestActivate()
def girar(ms=150):
    fin = time.monotonic() + ms / 1000
    while time.monotonic() < fin:
        app.app.processEvents(); time.sleep(0.01)
def tecla(k):
    # la tecla llega a la ventana y de ahí a lo que tiene el foco (el PySide6 del sistema no trae QtTest)
    for tipo in (QEvent.Type.KeyPress, QEvent.Type.KeyRelease):
        QCoreApplication.sendEvent(raiz, QKeyEvent(tipo, k, Qt.KeyboardModifier.NoModifier))
    girar(120)
def atajo(nombre, teclas):
    # los atajos de la ventana pasan por el mapa de atajos de Qt, que un evento enviado a mano no recorre: se comprueba
    # que la acción tiene ese atajo y se dispara la acción, que es lo que el atajo hace
    assert a.accion(nombre).atajoTexto == teclas, (nombre, a.accion(nombre).atajoTexto)
    a.accion(nombre).disparar(); girar(200)
def foco():
    i = raiz.property("activeFocusItem")
    return (i.objectName(), i.property("clave") or "") if i is not None else ("", "")
def en_qml(objeto, expresion):
    return QQmlExpression(qmlContext(objeto), objeto, expresion).evaluate()[0]
girar(600)
r = {"ok": ok}
catalogo = raiz.findChild(QObject, "paginaCatalogo")
panel = raiz.findChild(QObject, "panelCola")
# --- el ancho del panel de la cola: el guardado manda sobre el de la familia
r["ancho_inicial"] = round(panel.property("width"))
e.fijarAnchoCola(r["ancho_inicial"] + 60); girar(300)
r["ancho_recordado"] = round(panel.property("width"))
grupos = h.paleta
orden = [x["ref"] for g in grupos for x in g["herramientas"]]
r["sin_portada"] = not any(g["portada"] for g in grupos)
# --- la paleta: una parada del tabulador y flechas
r["tarjetas"] = int(en_qml(catalogo, "piezas().length"))
r["paradas"] = int(en_qml(catalogo, "piezas().filter(p => p.activeFocusOnTab).length"))
QMetaObject.invokeMethod(catalogo, "enfocarPrimera"); girar()
r["primera"] = (foco()[0], h.enfocada == orden[0])
tecla(Qt.Key.Key_Right); r["derecha"] = h.enfocada == orden[1]
tecla(Qt.Key.Key_Left); r["izquierda"] = h.enfocada == orden[0]
tecla(Qt.Key.Key_Down); bajo = h.enfocada
r["abajo"] = bajo in orden and orden.index(bajo) >= 2
tecla(Qt.Key.Key_Up); r["arriba"] = h.enfocada == orden[0]
tecla(Qt.Key.Key_End); r["fin"] = h.enfocada == orden[-1]
tecla(Qt.Key.Key_Up); r["sube_de_grupo"] = h.enfocada != orden[-1] and h.enfocada in orden
tecla(Qt.Key.Key_Home); r["inicio"] = h.enfocada == orden[0]
tecla(Qt.Key.Key_Right)
r["paradas_tras_mover"] = int(en_qml(catalogo, "piezas().filter(p => p.activeFocusOnTab).length"))
# --- Ctrl+D: favorita, y el foco vuelve a la misma herramienta aunque la paleta se rehaga con un grupo nuevo arriba
elegida = h.enfocada
r["favorita_habilitada"] = a.accion("herramienta.favorita").habilitada
atajo("herramienta.favorita", "Ctrl+D"); girar(300)
r["favoritas"] = h.favoritas == [elegida]
r["portada"] = h.paleta[0]["familia"] == "favoritas"
r["foco_tras_favorita"] = foco()[0] == "pieza" and foco()[1].endswith("/" + elegida) and h.enfocada == elegida
r["marcada"] = a.accion("herramienta.favorita").marcada
# --- Intro abre la herramienta
tecla(Qt.Key.Key_Return)
r["intro_abre"] = (e.vista, h.ref == elegida)
# --- la búsqueda: flecha abajo pasa a la paleta, Intro abre la primera
e.fijarVista("catalogo"); girar()
a.accion("editar.buscar").disparar(); girar()
r["foco_busqueda"] = type(raiz.property("activeFocusItem")).__name__ != "NoneType" and foco()[0] != "pieza"
e.fijarBusqueda("pdf"); girar(300)
filtradas = [x["ref"] for g in h.paleta for x in g["herramientas"]]
tecla(Qt.Key.Key_Down)
r["abajo_desde_busqueda"] = foco()[0] == "pieza" and h.enfocada == filtradas[0]
a.accion("editar.buscar").disparar(); girar()
tecla(Qt.Key.Key_Return)
r["intro_en_busqueda"] = (e.vista, h.ref == filtradas[0] == h.primeraVisible())
e.fijarBusqueda("")
# --- la cola: una sola lista, en su panel; F9 la pliega; Ctrl+3 la despliega y le da el foco; Intro abre el trabajo
r["panel_abierto"] = (e.colaAbierta, panel.property("visible"))
atajo("ver.panel_cola", "F9"); r["f9_pliega"] = (e.colaAbierta, panel.property("visible"), a.accion("ver.panel_cola").marcada)
atajo("ver.panel_cola", "F9"); r["f9_muestra"] = (e.colaAbierta, panel.property("visible"))
e.fijarColaAbierta(False)
if os.environ.get("RAPHI_MOTOR_PYTHON"):
    ar.recibir([str(m.archivos["srt"])])
    h.irA(h.queAceptan()[0])
    o.simular()
    inicio = time.monotonic()
    while (piezas["tareas"].activa or t.enCurso) and time.monotonic() - inicio < 120:
        app.app.processEvents(); time.sleep(0.05)
    e.fijarSoloAceptan(False)
    r["reciente"] = h.recientes[:1] == [h.ref] and [g["familia"] for g in h.paleta][:2] == ["favoritas", "recientes"]
    usado = t.id
    e.fijarVista("catalogo"); girar()
    atajo("ver.cola", "Ctrl+3"); girar(300)
    lista = raiz.findChild(QObject, "listaTrabajos")
    r["ctrl3"] = (e.vista, e.colaAbierta, panel.property("visible"), foco()[0], lista.property("count"))
    t._fijar_actual(""); girar()
    tecla(Qt.Key.Key_Return)
    r["intro_abre_trabajo"] = (t.hayActual, t.id == usado, e.vista)
# --- F4: la salida del motor al pie, sin diálogo; otra vez la cierra
atajo("herr.salida", "F4"); r["f4_abre"] = (bool(raiz.property("salidaAbierta")), a.accion("herr.salida").marcada)
atajo("herr.salida", "F4"); r["f4_cierra"] = bool(raiz.property("salidaAbierta"))
# --- una ventana angosta: el panel no cabe al lado; la cola ocupa el centro y elegir un trabajo muestra su detalle
raiz.setProperty("width", 720); e.fijarVista("catalogo"); girar(300)
r["angosta_catalogo"] = (bool(raiz.property("angosta")), panel.property("visible"))
e.fijarVista("cola"); girar(300)
r["angosta_cola"] = (bool(raiz.property("soloLaLista")), panel.property("visible"))
r["errores"] = errores
app.cerrar()
print(json.dumps(r))
"""


def _graves(errores):
    # los avisos del propio FormLayout de Kirigami al cambiar de herramienta (pendiente declarado en estado.md, de
    # PaginaFormulario de gui-comun; sin efecto visible) no son del studio: aquí se abren tres herramientas seguidas
    errores = [e for e in errores if not e.startswith("qrc:/qt/qml/org/kde/kirigami/")]
    return [e for e in errores if "TypeError" in e or "ReferenceError" in e or "is not a type" in e or "Cannot assign" in e or "No se puede asignar" in e]


@requiere_sistema
def test_la_ventana_con_el_teclado(tmp_path, muestra):
    r = correr_python(TECLADO, entorno_gui(tmp_path, muestra), plazo=300)
    assert r.returncode == 0, f"código {r.returncode}\n{r.stderr[-3000:]}"
    d = json.loads(r.stdout.strip().splitlines()[-1])
    assert d["ok"] and not _graves(d["errores"]), "\n".join(_graves(d["errores"]))
    assert d["sin_portada"] and d["tarjetas"] >= 4
    assert d["ancho_inicial"] > 0 and d["ancho_recordado"] == d["ancho_inicial"] + 60, (d["ancho_inicial"], d["ancho_recordado"])
    if MOTOR:
        assert d["tarjetas"] >= 60
    # la paleta es una sola parada del tabulador (antes, una por tarjeta: 92), antes y después de moverse
    assert d["paradas"] == 1 and d["paradas_tras_mover"] == 1
    assert d["primera"] == ["pieza", True]
    for paso in ("derecha", "izquierda", "abajo", "arriba", "fin", "sube_de_grupo", "inicio"):
        assert d[paso], paso
    assert d["favorita_habilitada"] and d["favoritas"] and d["portada"] and d["marcada"]
    assert d["foco_tras_favorita"], "el foco no volvió a la herramienta al rehacerse la paleta"
    assert d["intro_abre"] == ["herramienta", True]
    assert d["foco_busqueda"] and d["abajo_desde_busqueda"] and d["intro_en_busqueda"] == ["herramienta", True]
    assert d["panel_abierto"] == [True, True] and d["f9_pliega"] == [False, False, False] and d["f9_muestra"] == [True, True]
    assert d["f4_abre"] == [True, True] and d["f4_cierra"] is False
    assert d["angosta_catalogo"] == [True, False] and d["angosta_cola"] == [True, True]
    if MOTOR:
        assert d["reciente"]
        # el foco queda en la lista de trabajos (en su fila actual: la lista es un ámbito de foco)
        assert d["ctrl3"][:3] == ["cola", True, True] and d["ctrl3"][3] in ("listaTrabajos", "filaTrabajo") and d["ctrl3"][4] >= 1
        assert d["intro_abre_trabajo"] == [True, True, "cola"]


def test_la_cola_esta_una_sola_vez():
    """Había dos listas del mismo modelo (PanelCola y PaginaCola): ahora la lista de trabajos está solo en el panel
    acoplado, y la página del centro es el trabajo elegido."""
    componentes = QML / "componentes"
    assert not (componentes / "PaginaCola.qml").exists()
    con_lista = [q.name for q in QML.rglob("*.qml") if re.search(r"\bt\.modelo(Completo)?\b", "\n".join(l.split("//")[0] for l in q.read_text(encoding="utf-8").splitlines()))]
    assert con_lista == ["PanelCola.qml"], con_lista
    main = (QML / "Main.qml").read_text(encoding="utf-8")
    assert main.count("PanelCola {") == 1 and "PaginaTrabajo {" in main and "QQC2.SplitView {" in main
    assert "ListView" not in (componentes / "PaginaTrabajo.qml").read_text(encoding="utf-8")
    # la salida del motor ya no es un diálogo que tapa el taller: es el panel al pie
    assert "dialogoSalida" not in main and "PanelInferior {" in main


def test_las_tarjetas_conservan_el_borde_en_oscuro():
    """El borde de la tarjeta mezclaba el fondo con un 8 % del texto: en un esquema oscuro desaparecía. Ahora usa el
    contraste de marco del tema (el de las tarjetas y separadores de Kirigami), y el radio de la base."""
    catalogo = "\n".join(l.split("//")[0] for l in (QML / "componentes" / "PaginaCatalogo.qml").read_text(encoding="utf-8").splitlines())
    assert "Kirigami.Theme.frameContrast" in catalogo and not re.search(r"linearInterpolation\([^\n]*0\.0\d\)", catalogo)
    for qml in QML.rglob("*.qml"):
        assert "cornerRadius *" not in qml.read_text(encoding="utf-8"), f"{qml.name}: un radio propio"


def test_todo_boton_de_solo_icono_tiene_nombre():
    """R14: un control sin texto a la vista declara su nombre (`text` con IconOnly o `Accessible.name`)."""
    malos = []
    for qml in QML.rglob("*.qml"):
        texto = qml.read_text(encoding="utf-8")
        for m in re.finditer(r"QQC2\.(ToolButton|Button|RoundButton)\s*\{", texto):
            cuerpo, nivel, i = "", 1, m.end()
            while nivel and i < len(texto):
                nivel += {"{": 1, "}": -1}.get(texto[i], 0)
                cuerpo += texto[i]
                i += 1
            if not re.search(r"\btext\s*:", cuerpo) and "Accessible.name" not in cuerpo:
                malos.append(f"{qml.name}:{texto[:m.start()].count(chr(10)) + 1}")
    assert not malos, malos
