"""escritorio/studio/controladores/herramientas.py — el catálogo de herramientas (las operaciones del motor y las
recetas, de las fichas del corredor en caché; releídas en segundo plano) como cuadrícula filtrada por área, por la
búsqueda (título, descripción, palabras y formatos, sin distinguir tildes) o por los archivos que aceptan;
la herramienta actual con su Resumen (Markdown), los campos de sus Opciones (`PaginaFormulario`, desde la ficha) y
sus valores (recordados por herramienta en QSettings), el destino de la salida (junto a cada original · en una
carpeta); el último trabajo de cada herramienta."""
from __future__ import annotations

import json
import unicodedata
from pathlib import Path

from gui_comun.modelos import ModeloFiltrado, ModeloLista
from gui_comun.qt import QObject, QSettings, QStandardPaths, Property, Signal, Slot

from escritorio.studio import familias
from escritorio.studio.servicios import fichas as svc
from escritorio.studio.servicios import rutas

MAX_RECIENTES = 6        # una fila de la portada: lo último que se usó, no un historial
ROLES = ("ref", "titulo", "descripcion", "icono", "area", "areaTexto", "areas", "formatos", "acepta", "entradas", "opciones",
         "disponible", "estado", "nivel", "receta", "larga", "buscable", "familia")


def _plano(texto: str) -> str:
    """En minúsculas y sin tildes (la búsqueda del catálogo no distingue «video» de «vídeo»)."""
    return "".join(c for c in unicodedata.normalize("NFD", (texto or "").lower()) if unicodedata.category(c) != "Mn")


def cache_del_studio() -> Path:
    return Path(QStandardPaths.writableLocation(QStandardPaths.StandardLocation.CacheLocation) or (Path.home() / ".cache" / "raphi-studio"))


class Herramientas(QObject):
    cambiado = Signal()                 # la tabla y los contadores
    actualCambiado = Signal()           # la herramienta actual
    opcionesCambiadas = Signal()        # los valores y el destino
    camposCambiados = Signal()          # qué campos se ven (cambian con la herramienta y con `si` de la ficha)
    enlaceCambiado = Signal()           # lo que se sabe del enlace (vista «enlace»)
    _enlaceLlego = Signal(int, "QVariantMap")
    seleccionar = Signal(int)
    enfocadaCambiada = Signal()         # la tarjeta con el foco del teclado en el catálogo
    aviso = Signal(str, str)

    def __init__(self, espacio, archivos, consola, tareas, cache: Path | None = None, parent=None):
        super().__init__(parent)
        self.espacio, self.archivos, self.consola, self.tareas = espacio, archivos, consola, tareas
        self._s = QSettings()
        self._cache = cache or cache_del_studio()
        self._tabla = ModeloLista(ROLES, parent=self)
        self._modelo = ModeloFiltrado(self._tabla, parent=self)
        self._datos: dict = {}
        self._fichas: dict[str, dict] = {}
        self._orden: list[str] = []
        self._actual = ""
        self._valores: dict = {}
        self._destino = ""
        self._en_carpeta = False
        self._motivo = ""
        self._visibles: tuple = ()
        self._favoritas: list[str] = self._leer_lista("catalogo/favoritas")
        self._recientes: list[str] = self._leer_lista("catalogo/recientes")[:MAX_RECIENTES]
        self._enfocada = ""
        self._enlace: dict = {}
        self._enlace_estado = ""
        self._enlace_pedido = 0
        self._enlaceLlego.connect(self._enlace_recibido)
        self.actualCambiado.connect(self._campos_quizas)
        self._modelo.aceptar_con(self._acepta)
        espacio.filtroCambiado.connect(lambda: (self._modelo.aceptar_con(self._acepta), self.cambiado.emit()))
        archivos.cambiado.connect(self._archivos_cambiaron)
        self.cargar_cache()

    modelo = Property(QObject, lambda self: self._modelo, constant=True)

    # ------------------------------------------------------------------ las fichas
    def _archivo_cache(self) -> Path:
        return self._cache / "fichas.json"

    def cargar_cache(self) -> bool:
        datos = svc.leer_cache(self._archivo_cache())
        if datos:
            self._poner(datos)
            return True
        return False

    def _poner(self, datos: dict) -> None:
        self._datos = datos
        lista = svc.herramientas(datos)
        self._fichas = {f["ref"]: f for f in lista}
        self._orden = [f["ref"] for f in lista]
        self._tabla.poner([self._fila(f) for f in lista])
        self.cambiado.emit()
        if self._actual and self._actual not in self._fichas:
            self._fijar_actual("")
        elif self._actual:
            self.actualCambiado.emit()

    def _fila(self, f: dict) -> dict:
        faltan = [x.removeprefix("py:") for x in f.get("faltan") or []]
        areas = f.get("areas") or [f.get("area", "")]
        return {"ref": f["ref"], "titulo": f["titulo"], "descripcion": f.get("descripcion", ""), "icono": f.get("icono", ""), "familia": f.get("familia", ""),
                "area": areas[0], "areaTexto": " · ".join(familias.nombre_area(a) for a in areas), "areas": areas,
                "formatos": f.get("formatos") or svc.acepta_texto(f), "acepta": svc.acepta_texto(f), "entradas": svc.entrada_texto(f),
                "opciones": len(f.get("parametros", [])) if not f.get("es_receta") else len(f.get("pasos", [])),
                "disponible": not faltan, "estado": "lista" if not faltan else "falta " + ", ".join(faltan),
                "nivel": "positivo" if not faltan else "negativo", "receta": bool(f.get("es_receta")), "larga": bool(f.get("larga")),
                "buscable": _plano(" ".join([f["titulo"], f.get("descripcion", ""), " ".join(f.get("palabras", [])), f.get("formatos", ""),
                                             " ".join(familias.nombre_area(a) for a in areas)]))}

    @Slot()
    def releer(self) -> None:
        """Pide las fichas al corredor en segundo plano (F6 y al arrancar); la caché se actualiza al llegar."""
        if self.tareas.activa:
            return

        def trabajo(progress_cb=None, cancel_cb=None, message_cb=None):
            return svc.pedir()

        def listo(datos):
            if not isinstance(datos, dict):
                return
            svc.guardar_cache(self._archivo_cache(), datos)
            self._poner(datos)
            self._motivo = ""
            self.consola.registrar("info", f"Fichas releídas: {len(datos.get('operaciones', []))} operaciones y {len(datos.get('recetas', []))} recetas (Raphi {datos.get('version', '')}, {Path(datos.get('interprete', '')).parent.parent.name or 'motor'})")

        self.tareas.funcion("Leyendo las fichas del motor", trabajo, al_terminar=listo, silenciosa=True)

    def releer_ahora(self) -> bool:
        """Las fichas en este mismo hilo (las pruebas y las capturas)."""
        try:
            datos = svc.pedir()
        except Exception as e:      # noqa: BLE001
            self._motivo = str(e)
            self.consola.registrar("error", f"No se pudieron leer las fichas del motor: {e}")
            self.cambiado.emit()
            return False
        svc.guardar_cache(self._archivo_cache(), datos)
        self._poner(datos)
        return True

    @Property(str, notify=cambiado)
    def version(self) -> str:
        return str(self._datos.get("version", ""))

    @Property(str, notify=cambiado)
    def motivoSinFichas(self) -> str:
        return self._motivo

    # ------------------------------------------------------------------ la tabla
    def _acepta(self, fila_origen: int) -> bool:
        f = self._tabla.fila(fila_origen)
        if self.espacio.area and self.espacio.area not in (f.get("areas") or []):
            return False
        if self.espacio.busqueda and not all(p in f.get("buscable", "") for p in _plano(self.espacio.busqueda).split()):
            return False
        if self.espacio.soloAceptan:
            ficha = self._fichas.get(f.get("ref", ""))
            return bool(ficha) and familias.acepta(ficha, self.archivos.rutas)
        return True

    def _archivos_cambiaron(self) -> None:
        if self.espacio.soloAceptan:
            self._modelo.aceptar_con(self._acepta)
        self.cambiado.emit()

    @Property(int, notify=cambiado)
    def total(self) -> int:
        return len(self._fichas)

    @Property(int, notify=cambiado)
    def listas(self) -> int:
        return sum(1 for f in self._fichas.values() if not f.get("faltan"))

    @Property("QVariantList", notify=cambiado)
    def faltantes(self) -> list:
        """[{programa, usan: [títulos]}] de lo que falta en esta máquina."""
        por_programa: dict[str, list] = {}
        for f in self._fichas.values():
            for x in f.get("faltan") or []:
                por_programa.setdefault(x, []).append(f["titulo"])
        return [{"programa": p.removeprefix("py:") + (" (módulo de Python del motor)" if p.startswith("py:") else ""), "usan": sorted(set(u))} for p, u in sorted(por_programa.items())]

    @Property(str, notify=cambiado)
    def resumen(self) -> str:
        faltan = self.total - self.listas
        return f"{self.total} herramientas" + (f" · {faltan} sin instalar" if faltan else "")

    @Property("QVariantMap", notify=cambiado)
    def porArea(self) -> dict:
        """Cuántas herramientas hay en cada área (y en «» todas): el contador de cada filtro."""
        c = {"": len(self._fichas)}
        for f in self._fichas.values():
            for a in f.get("areas") or []:
                c[a] = c.get(a, 0) + 1
        return c

    @Property("QVariantList", notify=cambiado)
    def paleta(self) -> list:
        """La paleta del taller: las herramientas visibles (área, búsqueda, «solo las que aceptan») agrupadas por familia,
        en el orden de `familias.ORDEN_PALETA`; cada una dice si sirve para las entradas de ahora, si es favorita y el
        color de su familia. En la portada (todas las áreas, sin búsqueda) van antes «Favoritas» y «Recientes»: lo de
        todos los días, a la vista, antes de las 92. `inicio` es el índice de la primera tarjeta de cada grupo en el
        recorrido con las flechas."""
        sirven = set(self.queAceptan()) if self.archivos.rutas else set()
        favoritas = set(self._favoritas)
        grupos: dict[str, list] = {}
        vistas: dict[str, dict] = {}
        for i, f in enumerate(self._tabla.todas()):
            if self._acepta(i):
                familia = f.get("familia") or "archivos"
                pieza = dict(f, resumen=svc.una_linea(f.get("descripcion") or ""), sirve=f.get("ref") in sirven, favorita=f.get("ref") in favoritas, rol=familias.ROLES.get(familia, "gris"))
                grupos.setdefault(familia, []).append(pieza)
                vistas[pieza["ref"]] = pieza
        orden = list(familias.ORDEN_PALETA) + sorted(set(grupos) - set(familias.ORDEN_PALETA))
        salida = []
        if not self.espacio.area and not self.espacio.busqueda:
            for clave, texto, icono, descripcion, refs in (
                    ("favoritas", "Favoritas", "rating", "Marcadas con Ctrl+D", self._favoritas),
                    ("recientes", "Recientes", "document-open-recent", "Las últimas usadas", self._recientes)):
                propias = [vistas[r] for r in refs if r in vistas]
                if propias:
                    salida.append({"familia": clave, "texto": texto, "icono": icono, "rol": "gris", "descripcion": descripcion,
                                   "portada": True, "herramientas": propias})
        salida += [{"familia": fam, "texto": familias.nombre_de(fam), "icono": familias.icono_familia(fam), "rol": familias.ROLES.get(fam, "gris"),
                    "descripcion": familias.DESCRIPCIONES.get(fam, ""), "portada": False, "herramientas": grupos[fam]} for fam in orden if fam in grupos]
        inicio = 0
        for grupo in salida:
            grupo["inicio"] = inicio
            inicio += len(grupo["herramientas"])
        return salida

    # ------------------------------------------------------------------ favoritas y recientes (la portada del catálogo)
    def _leer_lista(self, clave: str) -> list[str]:
        try:
            lista = json.loads(str(self._s.value(clave, "") or "[]"))
        except (ValueError, TypeError):
            return []
        return [str(x) for x in lista] if isinstance(lista, list) else []

    def _guardar_lista(self, clave: str, lista: list[str]) -> None:
        self._s.setValue(clave, json.dumps(lista, ensure_ascii=False))

    @Property("QVariantList", notify=cambiado)
    def favoritas(self) -> list:
        """Las herramientas marcadas como favoritas, en el orden en que se marcaron (las que el motor ya no tiene, fuera)."""
        return [r for r in self._favoritas if r in self._fichas]

    @Property("QVariantList", notify=cambiado)
    def recientes(self) -> list:
        """Las últimas herramientas que se usaron (simuladas o procesadas), la más reciente primero."""
        return [r for r in self._recientes if r in self._fichas]

    @Slot(str, result=bool)
    def esFavorita(self, ref: str) -> bool:
        return ref in self._favoritas

    @Slot(str)
    def alternarFavorita(self, ref: str) -> None:
        if ref not in self._fichas:
            return
        if ref in self._favoritas:
            self._favoritas.remove(ref)
        else:
            self._favoritas.append(ref)
        self._guardar_lista("catalogo/favoritas", self._favoritas)
        self.cambiado.emit()
        self.actualCambiado.emit()

    @Slot(str)
    def registrarUso(self, ref: str) -> None:
        """Una herramienta que se acaba de usar pasa al frente de «Recientes»."""
        if ref not in self._fichas or (self._recientes and self._recientes[0] == ref):
            return
        self._recientes = ([ref] + [r for r in self._recientes if r != ref])[:MAX_RECIENTES]
        self._guardar_lista("catalogo/recientes", self._recientes)
        self.cambiado.emit()

    @Slot()
    def olvidarRecientes(self) -> None:
        if self._recientes:
            self._recientes = []
            self._guardar_lista("catalogo/recientes", [])
            self.cambiado.emit()

    @Property(str, notify=cambiado)
    def enfocada(self) -> str:
        """La herramienta con el foco del teclado en el catálogo (sobre ella actúa «Favorita», Ctrl+D)."""
        return self._enfocada if self._enfocada in self._fichas else ""

    @Slot(str)
    def fijarEnfocada(self, ref: str) -> None:
        if ref != self._enfocada:
            self._enfocada = ref
            self.enfocadaCambiada.emit()

    def objetivo_favorita(self) -> str:
        """Sobre qué actúa «Favorita»: la herramienta abierta o, en el catálogo, la que tiene el foco."""
        if self.espacio.vista == "herramienta" and self._actual:
            return self._actual
        return self.enfocada if self.espacio.vista == "catalogo" else ""

    @Property(bool, notify=actualCambiado)
    def actualFavorita(self) -> bool:
        return bool(self._actual) and self._actual in self._favoritas

    @Slot(result=str)
    def primeraVisible(self) -> str:
        """La primera herramienta de la paleta tal como está filtrada (Intro en la búsqueda la abre)."""
        for grupo in self.paleta:
            if grupo["herramientas"]:
                return grupo["herramientas"][0]["ref"]
        return ""

    @Property(int, notify=cambiado)
    def visibles(self) -> int:
        return self._modelo.rowCount()

    @Property("QVariantList", notify=cambiado)
    def refs(self) -> list:
        return list(self._orden)

    @Slot(str, result="QVariantMap")
    def ficha(self, ref: str) -> dict:
        return dict(self._fichas.get(ref, {}))

    @Slot(result="QVariantList")
    def queAceptan(self) -> list:
        """Las referencias de las herramientas que sirven para los archivos de la lista."""
        return [r for r in self._orden if familias.acepta(self._fichas[r], self.archivos.rutas)]

    # ------------------------------------------------------------------ la herramienta actual
    @Slot(int)
    def fijarFila(self, fila: int) -> None:
        if fila < 0 or fila >= self._modelo.rowCount():
            return
        self._fijar_actual(self._tabla.fila(self._modelo.filaOrigen(fila)).get("ref", ""))

    @Slot(str, result=int)
    def filaDe(self, ref: str) -> int:
        for i, f in enumerate(self._tabla.todas()):
            if f.get("ref") == ref:
                return self._modelo.filaVisible(i)
        return -1

    @Slot(str, result=bool)
    def irA(self, ref: str) -> bool:
        if ref not in self._fichas:
            return False
        self.espacio.fijarVista("herramienta")
        self._fijar_actual(ref)
        self.seleccionar.emit(self.filaDe(ref))
        return True

    def _fijar_actual(self, ref: str) -> None:
        if ref == self._actual:
            return
        self._actual = ref if ref in self._fichas else ""
        self._valores = self._leer_valores()
        self._en_carpeta = str(self._s.value(f"salida/{self._actual}/en_carpeta", "false")).lower() == "true" if self._actual else False
        self._destino = str(self._s.value(f"salida/{self._actual}/carpeta", "") or "") if self._actual else ""
        self.actualCambiado.emit()
        self.opcionesCambiadas.emit()

    def _ficha_actual(self) -> dict:
        return self._fichas.get(self._actual, {})

    @Property(bool, notify=actualCambiado)
    def hayActual(self) -> bool:
        return bool(self._actual)

    @Property(str, notify=actualCambiado)
    def ref(self) -> str:
        return self._actual

    @Property(str, notify=actualCambiado)
    def id(self) -> str:
        return self._ficha_actual().get("id", "")

    @Property(str, notify=actualCambiado)
    def titulo(self) -> str:
        return self._ficha_actual().get("titulo", "")

    @Property(str, notify=actualCambiado)
    def descripcion(self) -> str:
        return self._ficha_actual().get("descripcion", "")

    @Property(str, notify=actualCambiado)
    def icono(self) -> str:
        return self._ficha_actual().get("icono", "")

    @Property(str, notify=actualCambiado)
    def familia(self) -> str:
        return self._ficha_actual().get("familia", "")

    @Property(str, notify=actualCambiado)
    def rol(self) -> str:
        """El color de su familia (un rol de la paleta de gui-comun): la pastilla del icono en el espacio de trabajo."""
        return familias.ROLES.get(self.familia, "gris")

    @Property(str, notify=actualCambiado)
    def textoFamilia(self) -> str:
        return familias.nombre_de(self.familia) if self._actual else ""

    @Property(str, notify=actualCambiado)
    def textoAreas(self) -> str:
        return " · ".join(familias.nombre_area(a) for a in self._ficha_actual().get("areas", [])) if self._actual else ""

    @Property(str, notify=actualCambiado)
    def formatos(self) -> str:
        return self._ficha_actual().get("formatos", "") if self._actual else ""

    @Property(bool, notify=actualCambiado)
    def esReceta(self) -> bool:
        return bool(self._ficha_actual().get("es_receta"))

    @Property(bool, notify=actualCambiado)
    def larga(self) -> bool:
        return bool(self._ficha_actual().get("larga"))

    @Property(bool, notify=actualCambiado)
    def sinArchivos(self) -> bool:
        f = self._ficha_actual()
        return bool(f) and (f.get("entrada") == "ninguna" or f.get("minimo_entradas", 1) == 0)

    @Property(int, notify=actualCambiado)
    def minimoEntradas(self) -> int:
        return int(self._ficha_actual().get("minimo_entradas", 1)) if self._actual else 0

    @Property("QVariantList", notify=actualCambiado)
    def faltan(self) -> list:
        return [x.removeprefix("py:") for x in self._ficha_actual().get("faltan") or []]

    @Property(str, notify=actualCambiado)
    def textoAcepta(self) -> str:
        return svc.acepta_texto(self._ficha_actual()) if self._actual else ""

    @Property(str, notify=actualCambiado)
    def resumenMarkdown(self) -> str:
        return svc.resumen_markdown(self._ficha_actual()) if self._actual else ""

    @Property("QVariantList", notify=camposCambiados)
    def campos(self) -> list:
        return svc.campos_formulario(self._ficha_actual(), self._valores) if self._actual else []

    @Property("QVariantList", notify=camposCambiados)
    def camposMas(self) -> list:
        """Los campos plegados (el primer `grupo` de la ficha, p. ej. «Más opciones»)."""
        g = self.tituloMas
        return svc.campos_formulario(self._ficha_actual(), self._valores, g) if g else []

    @Property(str, notify=camposCambiados)
    def tituloMas(self) -> str:
        gs = svc.grupos(self._ficha_actual(), self._valores) if self._actual else []
        return gs[0] if gs else ""

    def _campos_quizas(self) -> None:
        """Avisa que cambiaron los campos solo si cambió QUÉ campos se ven: rehacer el formulario a cada tecla le quitaría
        el foco al campo en que se escribe."""
        f = self._ficha_actual() if self._actual else {}
        visibles = (self._actual, tuple(c["clave"] for c in svc.campos_formulario(f, self._valores)),
                    tuple(c["clave"] for g in svc.grupos(f, self._valores) for c in svc.campos_formulario(f, self._valores, g)))
        if visibles != self._visibles:
            self._visibles = visibles
            self.camposCambiados.emit()

    @Property("QVariantMap", notify=actualCambiado)
    def paramEnlace(self) -> dict:
        """El parámetro con vista «enlace» (EditorEnlace lo dibuja), o {}."""
        return svc.parametro_con_vista(self._ficha_actual(), "enlace") if self._actual else {}

    @Property("QVariantMap", notify=actualCambiado)
    def paramTramo(self) -> dict:
        """El parámetro con vista «tramo» (EditorTramo lo dibuja), o {}."""
        return svc.parametro_con_vista(self._ficha_actual(), "tramo") if self._actual else {}

    @Property(str, notify=actualCambiado)
    def accion(self) -> str:
        """El texto del botón que corre la herramienta («Descargar»), o "" (el de siempre)."""
        return str(self._ficha_actual().get("accion") or "") if self._actual else ""

    # ------------------------------------------------------------------ el enlace (vista «enlace»)
    @Property("QVariantMap", notify=enlaceCambiado)
    def infoEnlace(self) -> dict:
        return dict(self._enlace)

    @Property(str, notify=enlaceCambiado)
    def estadoEnlace(self) -> str:
        """"" · «consultando» · «listo» · «error»."""
        return self._enlace_estado

    @Slot(str)
    def consultarEnlace(self, texto: str) -> None:
        """Consulta el primer enlace en segundo plano (el corredor con yt-dlp); el resultado llega a `infoEnlace`."""
        import threading
        urls = [u.strip() for u in (texto or "").splitlines() if u.strip()]
        self._enlace_pedido += 1
        pedido = self._enlace_pedido
        if not urls:
            self._enlace, self._enlace_estado = {}, ""
            self.enlaceCambiado.emit()
            return
        self._enlace, self._enlace_estado = {"url": urls[0], "varios": len(urls) > 1}, "consultando"
        self.enlaceCambiado.emit()
        cookies = str(self._valores.get("cookies") or "")

        def trabajo():
            try:
                info = svc.consultar_enlace(urls[0], cookies)
            except Exception as e:      # noqa: BLE001
                info = {"error": str(e)}
            info["varios"] = len(urls) > 1
            self._enlaceLlego.emit(pedido, info)

        threading.Thread(target=trabajo, daemon=True).start()

    def _enlace_recibido(self, pedido: int, info: dict) -> None:
        if pedido != self._enlace_pedido:
            return
        self._enlace = dict(info)
        self._enlace_estado = "error" if info.get("error") else "listo"
        self.enlaceCambiado.emit()

    @Property(bool, notify=actualCambiado)
    def aceptaLosArchivos(self) -> bool:
        return bool(self._actual) and familias.acepta(self._ficha_actual(), self.archivos.rutas)

    @Property(str, notify=actualCambiado)
    def extensionesFiltro(self) -> str:
        ext = self._ficha_actual().get("extensiones") or []
        return " ".join(f"*{e}" for e in ext)

    # ------------------------------------------------------------------ las opciones
    def _leer_valores(self) -> dict:
        if not self._actual:
            return {}
        try:
            return dict(json.loads(str(self._s.value(f"opciones/{self._actual}", "") or "{}")))
        except (ValueError, TypeError):
            return {}

    @Property("QVariantMap", notify=opcionesCambiadas)
    def valores(self) -> dict:
        return dict(self._valores)

    @Slot(str, "QVariant")
    def fijarValor(self, clave: str, valor) -> None:
        if not self._actual:
            return
        if valor in ("", None):
            self._valores.pop(clave, None)
        else:
            self._valores[clave] = valor
        self._s.setValue(f"opciones/{self._actual}", json.dumps(self._valores, ensure_ascii=False, default=str))
        self.opcionesCambiadas.emit()
        self._campos_quizas()

    @Slot()
    def restablecerOpciones(self) -> None:
        if self._actual:
            self._valores = {}
            self._s.remove(f"opciones/{self._actual}")
            self.opcionesCambiadas.emit()
            self._campos_quizas()

    @Property(bool, notify=opcionesCambiadas)
    def enCarpeta(self) -> bool:
        return self._en_carpeta

    @Slot(bool)
    def fijarEnCarpeta(self, v: bool) -> None:
        if self._actual and bool(v) != self._en_carpeta:
            self._en_carpeta = bool(v)
            self._s.setValue(f"salida/{self._actual}/en_carpeta", "true" if v else "false")
            self.opcionesCambiadas.emit()

    @Property(str, notify=opcionesCambiadas)
    def destino(self) -> str:
        return self._destino

    @Slot(str)
    def fijarDestino(self, ruta: str) -> None:
        ruta = (ruta or "").strip()
        if self._actual and ruta != self._destino:
            self._destino = ruta
            self._s.setValue(f"salida/{self._actual}/carpeta", ruta)
            if ruta:
                self._en_carpeta = True
                self._s.setValue(f"salida/{self._actual}/en_carpeta", "true")
            self.opcionesCambiadas.emit()

    @Property(str, notify=opcionesCambiadas)
    def destinoEfectivo(self) -> str:
        if self._en_carpeta and self._destino:
            return self._destino
        if self.sinArchivos:
            return str(rutas.carpeta_descargas())
        return "junto a cada original"

    @Property(str, notify=opcionesCambiadas)
    def textoOpciones(self) -> str:
        if not self._valores:
            return "las de por omisión"
        return ", ".join(f"{k} = {v}" for k, v in self._valores.items())

    def entradas_paleta(self, _texto: str) -> list[dict]:
        return [{"nombre": f"herramienta.{f['ref']}", "texto": f["titulo"], "grupo": familias.nombre_area(f.get("area", "")), "icono": f.get("icono", ""),
                 "ejecutar": lambda r=f["ref"]: self.irA(r)} for f in self._fichas.values()]
