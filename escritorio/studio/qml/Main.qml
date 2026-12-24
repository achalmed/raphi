// Main.qml — Raphi Studio, un taller (rediseño aprobado del 2026-11-18, sobre la reingeniería del 2026-11-02,
// docs/reingenieria.md) sobre GuiComun.VentanaBase (sin navegación lateral, tabla ni panel de detalles impuestos).
// Arriba, la barra del estudio: volver, buscar herramientas, las áreas, Simular y Procesar, la cola con su contador.
// Debajo, la zona para soltar archivos y carpetas con lo que ya entró (ZonaSoltar). En el centro, una de tres vistas:
// la paleta de herramientas (favoritas, recientes y después por familia: PDF, imágenes, audio y video, documentos…), la
// Herramienta (monitor y opciones) y el trabajo elegido en la cola (su resultado, sus salidas, su registro y repetir).
// A la derecha, la cola —la única lista de trabajos— en un panel acoplado que se pliega (F9) y se ensancha por su
// borde (PanelCola): se ve trabajar mientras se elige otra herramienta. Al pie, si se pide (F4), la salida del motor en
// un panel que no tapa el taller, y la barra de estado. Soltar desde Dolphin en cualquier parte añade a las entradas. Ninguna llamada al motor ni al disco aquí: todo lo hacen los controladores de Python (studio.*); los
// avisos sin decisión van a las notificaciones de KDE por los Mensajes de gui-comun.
import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami
import GuiComun
import "componentes"

VentanaBase {
    id: ventana

    readonly property var espacio: studio.espacio
    readonly property var registro: studio.acciones
    readonly property var herramientas: studio.herramientas
    readonly property var archivos: studio.archivos
    readonly property var trabajos: studio.trabajos
    readonly property var ops: studio.operaciones
    readonly property string vista: espacio.vista

    title: (vista === "cola" ? "Cola" : vista === "herramienta" && herramientas.hayActual ? herramientas.titulo : espacio.textoArea) + " — Raphi Studio"
    acciones: registro
    tareas: studio.tareas
    consola: studio.consola
    descripcion: descripcionStudio
    autor: "Edison Achalma (@achalmed)"
    claveAjustes: "ventana-3"
    width: 1360
    height: 860

    // el panel de la cola cabe al lado desde 56 unidades de ancho (1024 px con la letra de siempre); más angosta, la
    // cola ocupa el centro: primero la lista y, al elegir un trabajo, su detalle con «Cola» para volver
    readonly property bool angosta: width < Kirigami.Units.gridUnit * 56
    property bool listaEnAngosta: true
    readonly property bool soloLaLista: angosta && vista === "cola" && listaEnAngosta
    property bool salidaAbierta: false
    onSalidaAbiertaChanged: registro.marcar("herr.salida", salidaAbierta)

    function accion(nombre) { return registro.accion(nombre) }

    Connections {
        target: studio.interfaz
        function onPedir(nombre, datos) {
            switch (nombre) {
            case "buscar": barra.enfocarBusqueda(); break
            case "elegir_archivos": selectorArchivos.abrir(archivos.carpetaComun); break
            case "elegir_carpeta": selectorCarpeta.abrir(archivos.carpetaComun); break
            case "quitar_archivos": if (archivos.fila >= 0) archivos.quitar(archivos.fila); break
            case "venv": dialogoVenv.open(); break
            case "dolphin": dialogoDolphin.open(); break
            case "vigilar": dialogoVigilar.open(); break
            case "faltan": dialogoFaltan.open(); break
            case "salida": ventana.salidaAbierta = datos.alternar ? !ventana.salidaAbierta : true; break
            case "paleta": ventana.paleta.abrir(datos.texto || ""); break
            case "aviso": ventana.mensajes.mostrar(datos.texto, datos.tipo || "informacion"); break
            case "activar": ventana.show(); ventana.raise(); ventana.requestActivate(); break
            }
        }
    }
    Connections {
        target: espacio
        function onAviso(texto, tipo) { ventana.mensajes.mostrar(texto, tipo) }
        // ir a la cola (Ctrl+3) deja el foco en su lista: flechas e Intro
        function onVistaCambiada() { if (ventana.vista === "cola") { ventana.listaEnAngosta = true; Qt.callLater(panelCola.enfocar) } }
    }
    // elegir un trabajo (en el panel, desde la paleta de órdenes) muestra su detalle
    Connections { target: trabajos; function onSeleccionar(fila) { ventana.listaEnAngosta = false } }
    Connections { target: archivos; function onAviso(texto, tipo) { ventana.mensajes.mostrar(texto, tipo) } }
    Connections { target: herramientas; function onAviso(texto, tipo) { ventana.mensajes.mostrar(texto, tipo) } }
    Connections { target: trabajos; function onAviso(texto, tipo) { ventana.mensajes.mostrar(texto, tipo) } }
    Connections { target: ops; function onAviso(texto, tipo) { ventana.mensajes.mostrar(texto, tipo) } }

    // ------------------------------------------------------------------ la barra del estudio
    header: BarraEstudio {
        id: barra
        angosta: ventana.angosta
        onBajar: vistaCatalogo.enfocarPrimera()
        onAceptada: { const ref = herramientas.primeraVisible(); if (ref) herramientas.irA(ref) }
    }

    // ------------------------------------------------------------------ el taller: soltar arriba, las vistas, la cola a la derecha
    ColumnLayout {
        anchors.fill: parent
        spacing: 0
        ZonaSoltar {
            id: zona
            Layout.fillWidth: true
            visible: vista !== "cola"
            arrastrando: soltar.containsDrag
            onElegida: indice => {
                if (vista === "herramienta" && herramientas.hayActual) vistaHerramienta.verEntrada(indice)
                else archivos.fijarFila(indice)
            }
        }
        QQC2.SplitView {
            Layout.fillWidth: true
            Layout.fillHeight: true
            orientation: Qt.Horizontal
            StackLayout {
                QQC2.SplitView.fillWidth: !ventana.soloLaLista
                QQC2.SplitView.minimumWidth: Kirigami.Units.gridUnit * 20
                visible: !ventana.soloLaLista
                currentIndex: espacio.indiceVista
                PaginaCatalogo { id: vistaCatalogo }
                EspacioHerramienta { id: vistaHerramienta }
                PaginaTrabajo { id: vistaTrabajo; conVolver: ventana.angosta; onVolver: { ventana.listaEnAngosta = true; panelCola.enfocar() } }
            }
            // la cola, una sola vez: acoplada a la derecha (se pliega con F9 y se ensancha por su borde); en una ventana
            // angosta no cabe al lado y ocupa el centro al ir a la cola (Ctrl+3)
            PanelCola {
                id: panelCola
                QQC2.SplitView.fillWidth: ventana.soloLaLista
                QQC2.SplitView.preferredWidth: Kirigami.Units.gridUnit * 18
                QQC2.SplitView.minimumWidth: Kirigami.Units.gridUnit * 14
                visible: ventana.angosta ? ventana.soloLaLista : espacio.colaAbierta
            }
        }
        // la salida del motor, al pie y sin tapar el taller (F4): se lee mientras se cambia una opción
        Kirigami.Separator { Layout.fillWidth: true; visible: salida.visible }
        PanelInferior {
            id: salida
            Layout.fillWidth: true
            Layout.preferredHeight: altoPreferido
            visible: ventana.salidaAbierta
            consola: studio.consola
            onCerrar: ventana.salidaAbierta = false
        }
    }

    // soltar archivos desde Dolphin en cualquier parte (la zona de arriba se marca mientras tanto)
    DropArea {
        id: soltar
        anchors.fill: parent
        z: 100
        Accessible.name: "Soltar archivos y carpetas en la ventana"
        Accessible.description: "Con el teclado: Añadir archivos (Ctrl+O) o Añadir una carpeta (Ctrl+Mayús+O)"
        keys: ["text/uri-list"]
        onDropped: drop => {
            if (!drop.hasUrls) return
            studio.archivos.recibir(drop.urls.map(u => String(u)))
            drop.accept(Qt.CopyAction)
        }
    }

    footer: BarraEstado {
        resumen: espacio.resumen
        contexto: espacio.contexto
        tareas: studio.tareas
        onProgresoPulsado: espacio.fijarVista("cola")
    }

    // ------------------------------------------------------------------ diálogos (los de archivos y carpetas: los de KDE)
    ElegirArchivos {
        id: selectorArchivos
        titulo: "Añadir archivos de entrada"
        multiple: true
        filtros: herramientas.hayActual && herramientas.extensionesFiltro !== "" ? ["Lo que acepta " + herramientas.titulo + " (" + herramientas.extensionesFiltro + ")"] : []
        onElegidos: rutas => archivos.recibir(rutas)
    }
    ElegirCarpeta {
        id: selectorCarpeta
        titulo: "Añadir una carpeta de entrada"
        onElegida: ruta => archivos.recibir([ruta])
    }
    Kirigami.PromptDialog {
        id: dialogoVenv
        title: "El entorno del motor"
        subtitle: (studio.ajustes.hayVenv ? "El motor corre como proceso con " + studio.ajustes.interpreteMotor + " (el .venv del repo: pikepdf, PyMuPDF, Pillow, pyhanko…); la ventana, con el Python del sistema."
                                           : "No existe el .venv del repo: las herramientas que necesitan pikepdf, PyMuPDF o Pillow fallarán.")
                  + "\n\nPara crearlo (sin sudo ni apt):\n" + studio.ajustes.ordenVenv
        standardButtons: Kirigami.Dialog.Close
        customFooterActions: [Kirigami.Action { text: "Copiar la orden"; icon.name: "edit-copy"; onTriggered: { espacio.copiar(studio.ajustes.ordenVenv); dialogoVenv.close() } }]
    }
    Kirigami.PromptDialog {
        id: dialogoDolphin
        title: "Menús de Dolphin"
        subtitle: (ops.dolphinInstalado ? "Están instalados: clic derecho sobre un archivo → Raphi → la herramienta, sin abrir la ventana."
                                        : "No están instalados. Añaden «Raphi ▸ Abrir en Raphi · Comprimir PDF · PDF a Word · A JPG · A PDF · Quitar metadatos…» al clic derecho de Dolphin.")
                  + "\n\nSe escriben en la configuración de KDE de tu usuario (kio/servicemenus); quitarlos borra solo los de Raphi."
        standardButtons: Kirigami.Dialog.Cancel
        customFooterActions: [Kirigami.Action { text: ops.dolphinInstalado ? "Quitar los menús" : "Instalar los menús"; icon.name: ops.dolphinInstalado ? "list-remove" : "list-add"; onTriggered: { ops.instalarDolphin(!ops.dolphinInstalado); dialogoDolphin.close() } }]
    }
    Kirigami.PromptDialog {
        id: dialogoFaltan
        title: "Lo que falta en esta máquina"
        subtitle: herramientas.faltantes.length === 0 ? "Están todos los programas y módulos: cada herramienta puede correr."
                  : herramientas.faltantes.map(f => f.programa + " — lo usan: " + f.usan.join(", ")).join("\n") + "\n\nLos programas del sistema los instala backends/docflow/install.sh; los módulos de Python, install.sh (el .venv)."
        standardButtons: Kirigami.Dialog.Close
    }
    DialogoVigilar { id: dialogoVigilar }
    dialogoAjustes: DialogoAjustesStudio {}
}
