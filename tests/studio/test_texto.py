"""El texto de Raphi Studio (segunda ronda de la modernización, 2026-12-24): la ventana dice lo justo. Estas pruebas
vigilan que no vuelvan los párrafos, las indicaciones («Elige…», «Pulsa…») ni lo dicho dos veces: un tope de longitud
para lo que se ve, la ausencia de los textos retirados, la tarjeta del catálogo con su nombre y una línea, y la ayuda
de cada campo fuera del formulario (está en la Ficha). No abren ventana: leen los QML y llaman a los servicios."""

from __future__ import annotations

import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
STUDIO = REPO / "escritorio" / "studio"
QML = sorted((STUDIO / "qml").rglob("*.qml"))

# lo que se ve: el texto de un rótulo, un título, un marcador, la explicación de un estado vacío
VISIBLE = re.compile(r"\b(text|title|subtitle|explanation|placeholderText|label|description|mensajeVacio|vacio)\s*:")
LITERAL = re.compile(r'"((?:[^"\\]|\\.)*)"')
TOPE_VISIBLE = 80          # un rótulo o una línea de estado; un párrafo no cabe
TOPE_MOTIVO = 60           # por qué una acción está apagada (su pista)
TOPE_DESCRIPCION = 90      # la pista de una acción
# indicaciones y relleno: lo que hace parecer la ventana un asistente
RETIRADO = re.compile(r"Aquí puedes|\bElige\b|\bPulsa\b|[Tt]en en cuenta|[Rr]ecuerda que|No te preocupes|¡|verás|Suelta aquí|Pega el enlace|"
                      r"\(Ctrl\+Intro\)|para verl[ao] aquí|Dónde dejar|listas en esta máquina")


def _visibles():
    """(archivo, número de línea, literal) de cada cadena que la ventana enseña; ni pistas ni nombres accesibles."""
    for ruta in QML:
        for n, linea in enumerate(ruta.read_text(encoding="utf-8").splitlines(), 1):
            codigo = linea.split("//", 1)[0] if "://" not in linea else linea
            if not VISIBLE.search(codigo) or "Accessible." in codigo or "ToolTip." in codigo:
                continue
            for literal in LITERAL.findall(codigo):
                yield ruta.name, n, literal


def test_ningun_texto_visible_es_un_parrafo():
    largos = [f"{a}:{n} ({len(t)}): {t}" for a, n, t in _visibles() if len(t) > TOPE_VISIBLE]
    assert not largos, "textos visibles de más de %d letras:\n%s" % (TOPE_VISIBLE, "\n".join(largos))


def test_sin_indicaciones_ni_relleno():
    malos = [f"{a}:{n}: {t}" for a, n, t in _visibles() if RETIRADO.search(t)]
    # la raya larga solo en el título de la ventana («Vista — Raphi Studio», la forma de KDE)
    malos += [f"{a}:{n}: {t}" for a, n, t in _visibles() if "—" in t and t != " — Raphi Studio"]
    assert not malos, "\n".join(malos)


def test_un_estado_vacio_es_una_linea():
    """Los estados vacíos dicen qué pasa en su título; la explicación, solo si viene de un dato (el motivo del motor)."""
    for ruta in QML:
        for n, linea in enumerate(ruta.read_text(encoding="utf-8").splitlines(), 1):
            if re.search(r"\bexplanation\s*:", linea):
                literales = [t for t in LITERAL.findall(linea) if t]
                assert not literales, f"{ruta.name}:{n}: la explicación de un estado vacío no lleva texto fijo: {literales}"


def test_la_tarjeta_del_catalogo_nombre_y_una_linea():
    texto = (STUDIO / "qml" / "componentes" / "PaginaCatalogo.qml").read_text(encoding="utf-8")
    assert "text: pieza.modelData.resumen" in texto and "text: pieza.modelData.descripcion" not in texto
    assert "text: pieza.modelData.formatos" not in texto and "text: grupo.modelData.descripcion" not in texto
    bloque = texto.split('objectName: "resumenPieza"', 1)[1].split("}", 1)[0]
    assert "maximumLineCount: 1" in bloque and "wrapMode" not in bloque
    # lo retirado de la vista no se pierde: está en la pista de la tarjeta y en su descripción accesible
    assert 'QQC2.ToolTip.text: modelData.descripcion + "\\n" + modelData.formatos' in texto
    assert "Accessible.description: modelData.descripcion" in texto


def test_una_linea_es_la_primera_frase():
    from escritorio.studio.servicios.fichas import una_linea
    assert una_linea("Reduce el peso. Con un tope («10 MB»), prueba del más fiel al más agresivo.") == "Reduce el peso"
    assert una_linea("Gira las páginas elegidas (o todas).") == "Gira las páginas elegidas"
    assert una_linea("Lo abre LibreOffice y lo guarda como .docx: sirve para recuperar el texto.") == "Lo abre LibreOffice y lo guarda como .docx"
    assert una_linea("Parte un PDF por rangos o cada N páginas.") == "Parte un PDF por rangos o cada N páginas"
    assert una_linea("") == "" and una_linea("  Dos\n líneas ") == "Dos líneas"


def test_la_ayuda_de_un_campo_no_va_debajo():
    """`PaginaFormulario` escribe la ayuda bajo cada campo: el studio no se la pasa. Corta y de un campo de texto, queda
    de marcador; siempre, en la Ficha (su resumen en Markdown)."""
    from escritorio.studio.servicios import fichas
    larga = "El nombre del archivo unido, sin la extensión; si ya existe, se le añade un número al final para no pisarlo."
    f = {"id": "unir", "titulo": "Unir PDF", "descripcion": "Junta varios PDF.", "familia": "pdf", "acepta": ["pdf"], "parametros": [
        {"clave": "rangos", "etiqueta": "Rangos", "tipo": "texto", "ayuda": "«1-3; 4-10»: un PDF por rango."},
        {"clave": "nombre", "etiqueta": "Nombre", "tipo": "texto", "ayuda": larga},
        {"clave": "calidad", "etiqueta": "Calidad", "tipo": "entero", "ayuda": "De 1 a 100."},
        {"clave": "paginas", "etiqueta": "Páginas", "tipo": "paginas", "ayuda": "Las que se quieran."}]}
    campos = {c["clave"]: c for c in fichas.campos_formulario(f)}
    assert all(c["ayuda"] == "" for c in campos.values())
    assert campos["rangos"]["marcador"] == "«1-3; 4-10»: un PDF por rango" and campos["nombre"]["marcador"] == ""
    assert campos["calidad"]["marcador"] == "" and campos["paginas"]["marcador"] == "todas · 1-3,5 · último"
    md = fichas.resumen_markdown(f)
    assert larga in md and "De 1 a 100." in md and "un PDF por rango" in md


def test_los_motivos_y_las_pistas_son_cortos():
    fuente = (STUDIO / "controladores" / "operaciones.py").read_text(encoding="utf-8")
    cuerpo = fuente.split("def motivoNoSimular", 1)[1].split("def textoConfirmacion", 1)[0]
    motivos = re.findall(r'return f?"([^"]+)"', cuerpo)
    assert motivos and all(len(re.sub(r"\{[^}]*\}", "x" * 12, m)) <= TOPE_MOTIVO for m in motivos), motivos
    assert not [m for m in motivos if RETIRADO.search(m) or "pestaña" in m], motivos
    aplicacion = (STUDIO / "aplicacion.py").read_text(encoding="utf-8")
    pistas = re.findall(r'descripcion="([^"]+)"', aplicacion)
    assert pistas and not [p for p in pistas if len(p) > TOPE_DESCRIPCION], [p for p in pistas if len(p) > TOPE_DESCRIPCION]


def test_la_barra_de_estado_no_repite_la_cola():
    aplicacion = (STUDIO / "aplicacion.py").read_text(encoding="utf-8")
    assert "espacio.fijarResumen(herramientas.resumen)" in aplicacion and "trabajos.resumen}" not in aplicacion
    panel = (STUDIO / "qml" / "componentes" / "PanelCola.qml").read_text(encoding="utf-8")
    assert '" en cola"' not in panel and "Elige una herramienta y procesa" not in panel      # las cifras, solo en el filtro


def test_las_areas_caben_en_una_ventana_estrecha():
    """A 1024 px las ocho áreas no cabían y la última quedaba cortada: en estrecho van sin icono ni cifra."""
    barra = (STUDIO / "qml" / "componentes" / "BarraEstudio.qml").read_text(encoding="utf-8")
    assert "readonly property bool conCifras: width >= Kirigami.Units.gridUnit * 64" in barra
    assert 'icono: barra.conCifras ? a.icono : ""' in barra and 'contador: barra.conCifras ? (barra.h.porArea[a.nombre] || 0) : ""' in barra
