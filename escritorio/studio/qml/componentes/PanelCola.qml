// PanelCola — la cola de trabajos, una sola vez (modernización del 2026-12-24; antes había dos listas del mismo modelo:
// este panel y la de la vista Cola): un panel acoplado a la derecha del taller, que se pliega con F9 y se ensancha
// arrastrando su borde. Arriba, las cuentas y el filtro por grupo (todos, en cola, en curso, hechos, con error); después
// el trabajo en curso con su barra de avance (indeterminada si el motor aún no dice cuánto lleva) y Detener; debajo, los
// trabajos por sección, cada sección una vez (en curso, en cola, con error, hechos), con su estado en una etiqueta del
// color de su nivel y con su icono (nunca solo el color).
//
// Elegir un trabajo (clic, o flechas e Intro con el foco en la lista) lo abre en el centro —su resultado, sus salidas y
// su registro (PaginaTrabajo)— sin que la lista deje de verse.
import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami
import GuiComun

ColumnLayout {
    id: panel
    readonly property var t: studio.trabajos
    readonly property var e: studio.espacio
    readonly property var c: t.contadores
    readonly property bool hayVivos: t.enCurso || c.en_cola > 0
    spacing: 0
    objectName: "panelCola"
    Accessible.name: "Cola de trabajos"

    function enfocar() { lista.forceActiveFocus(Qt.TabFocusReason); if (lista.currentIndex < 0 && lista.count > 0) lista.currentIndex = 0 }
    function abrir(fila) {
        if (fila < 0 || fila >= lista.count) return
        lista.currentIndex = fila
        panel.t.fijarFila(fila)
        panel.t.irA(panel.t.id)
    }

    // el trabajo que el controlador elige (al encolar, desde la paleta de órdenes) es también la fila actual de la lista
    Connections { target: panel.t; function onSeleccionar(fila) { if (fila >= 0) lista.currentIndex = fila } }

    // ------------------------------------------------------------------ cabecera: la cola y sus cuentas
    RowLayout {
        Layout.fillWidth: true
        Layout.margins: Kirigami.Units.smallSpacing
        Layout.leftMargin: Kirigami.Units.largeSpacing
        spacing: Kirigami.Units.smallSpacing
        ColumnLayout {
            Layout.fillWidth: true
            spacing: 0
            Kirigami.Heading { level: 4; text: "Cola"; Layout.fillWidth: true }
            QQC2.Label {
                Layout.fillWidth: true
                text: panel.c.todos === 0 ? "Sin trabajos"
                      : [panel.c.en_curso ? panel.c.en_curso + " en curso" : "", panel.c.en_cola ? panel.c.en_cola + " en cola" : "",
                         panel.c.hechos ? panel.c.hechos + " hecho" + (panel.c.hechos === 1 ? "" : "s") : "",
                         panel.c.con_error ? panel.c.con_error + " con error" : ""].filter(x => x).join(" · ")
                font: Kirigami.Theme.smallFont
                color: Kirigami.Theme.disabledTextColor
                elide: Text.ElideRight
            }
        }
        // limpiar solo existe cuando hay algo terminado (un botón apagado en la cabecera de un panel vacío no dice nada)
        BotonAccion { accion: studio.acciones.accion("trabajos.limpiar"); conTexto: false; visible: panel.c.hechos + panel.c.con_error > 0 }
        QQC2.ToolButton {
            icon.name: "view-right-close"
            text: "Plegar la cola"
            display: QQC2.AbstractButton.IconOnly
            Accessible.name: text
            onClicked: studio.acciones.accion("ver.panel_cola").disparar()
            QQC2.ToolTip.text: "Plegar la cola (F9)"
            QQC2.ToolTip.visible: hovered
            QQC2.ToolTip.delay: Kirigami.Units.toolTipDelay
        }
    }
    // los grupos de la cola: un selector con la cifra de cada uno (con algo que filtrar; si no caben, se desplazan)
    Flickable {
        Layout.fillWidth: true
        Layout.leftMargin: Kirigami.Units.largeSpacing
        Layout.rightMargin: Kirigami.Units.smallSpacing
        Layout.bottomMargin: Kirigami.Units.smallSpacing
        Layout.preferredHeight: grupos.implicitHeight
        visible: panel.c.todos > 0
        contentWidth: grupos.implicitWidth
        flickableDirection: Flickable.HorizontalFlick
        boundsBehavior: Flickable.StopAtBounds
        clip: contentWidth > width
        SelectorSegmentado {
            id: grupos
            titulo: "Grupos de la cola"
            compacto: true
            opciones: panel.t.filasNavegacion.map(f => ({ clave: f.nombre === "trabajos" ? "todos" : f.nombre.substring(9), texto: f.texto,
                                                            icono: f.icono, contador: f.contador, descripcion: f.texto,
                                                            visible: f.nombre === "trabajos" || f.contador > 0 || panel.e.grupo === f.nombre.substring(9) }))
            actual: panel.e.grupo
            onElegida: (clave) => panel.e.fijarGrupo(clave)
        }
    }
    Kirigami.Separator { Layout.fillWidth: true }

    // ------------------------------------------------------------------ el trabajo en curso y su barra de avance (solo si
    // hay algo en curso o esperando)
    ColumnLayout {
        visible: panel.hayVivos
        Layout.fillWidth: true
        Layout.margins: Kirigami.Units.largeSpacing
        spacing: Kirigami.Units.smallSpacing
        RowLayout {
            Layout.fillWidth: true
            spacing: Kirigami.Units.smallSpacing
            Kirigami.Icon {
                source: panel.t.enCurso ? "media-playback-start" : "media-playback-stopped"
                implicitWidth: Kirigami.Units.iconSizes.small
                implicitHeight: implicitWidth
                color: panel.t.enCurso ? Kirigami.Theme.activeTextColor : Kirigami.Theme.disabledTextColor
                isMask: true
            }
            QQC2.Label {
                Layout.fillWidth: true
                text: panel.t.enCurso ? panel.t.tituloEnCurso : "Nada en curso"
                font.weight: panel.t.enCurso ? Font.DemiBold : Font.Normal
                color: panel.t.enCurso ? Kirigami.Theme.textColor : Kirigami.Theme.disabledTextColor
                elide: Text.ElideRight
            }
            QQC2.Label {
                visible: panel.t.enCurso && panel.t.progresoEnCurso > 0
                text: panel.t.progresoEnCurso + " %"
            }
            BotonAccion { accion: studio.acciones.accion("op.cancelar"); conTexto: false; visible: panel.t.enCurso }
        }
        QQC2.ProgressBar {
            Layout.fillWidth: true
            from: 0
            to: 100
            value: panel.t.enCurso ? panel.t.progresoEnCurso : 0
            indeterminate: panel.t.enCurso && panel.t.progresoEnCurso === 0
            enabled: panel.t.enCurso
            Accessible.name: panel.t.enCurso ? "Avance de " + panel.t.tituloEnCurso : "Sin trabajo en curso"
        }
        QQC2.Label {
            Layout.fillWidth: true
            visible: text !== ""
            text: panel.t.enCurso ? (panel.t.mensajeEnCurso + (panel.c.en_cola ? (panel.t.mensajeEnCurso ? " · " : "") + "después, " + panel.c.en_cola + " más" : ""))
                                  : panel.c.en_cola ? panel.c.en_cola + " esperando" : ""
            font: Kirigami.Theme.smallFont
            color: Kirigami.Theme.disabledTextColor
            elide: Text.ElideRight
        }
    }
    Kirigami.Separator { Layout.fillWidth: true; visible: panel.hayVivos }

    // ------------------------------------------------------------------ los trabajos
    ListView {
        id: lista
        objectName: "listaTrabajos"
        Layout.fillWidth: true
        Layout.fillHeight: true
        clip: true
        model: panel.t.modelo
        currentIndex: -1
        activeFocusOnTab: count > 0
        keyNavigationEnabled: true
        highlightFollowsCurrentItem: false
        Accessible.name: "Trabajos"
        Accessible.role: Accessible.List
        QQC2.ScrollBar.vertical: QQC2.ScrollBar {}
        section.property: "seccion"
        section.delegate: Kirigami.ListSectionHeader { required property string section; width: lista.width - Kirigami.Units.smallSpacing * 2; text: section }
        leftMargin: Kirigami.Units.smallSpacing
        rightMargin: Kirigami.Units.smallSpacing
        spacing: Kirigami.Units.smallSpacing / 2
        onActiveFocusChanged: if (activeFocus && currentIndex < 0 && count > 0) currentIndex = 0
        // con el foco en la lista: las flechas recorren los trabajos e Intro (o Espacio) abre el elegido en el centro
        Keys.onReturnPressed: panel.abrir(currentIndex)
        Keys.onEnterPressed: panel.abrir(currentIndex)
        Keys.onSpacePressed: panel.abrir(currentIndex)
        // cada trabajo: el elegido teñido del acento con su marca (nunca el bloque lleno: en Lliphi Oscuro el acento es
        // rojo y un trabajo hecho parecería un error); su estado, una etiqueta del color de su nivel
        delegate: QQC2.ItemDelegate {
            id: fila
            objectName: "filaTrabajo"
            required property var model
            required property int index
            readonly property bool elegida: panel.t.hayActual && panel.t.id === model.id
            readonly property bool conFoco: lista.activeFocus && ListView.isCurrentItem
            width: lista.width - Kirigami.Units.smallSpacing * 2
            hoverEnabled: true
            focusPolicy: Qt.NoFocus                       // el foco es de la lista (una parada del tabulador), no de cada fila
            onClicked: panel.abrir(index)
            Accessible.name: model.titulo + ": " + model.estado + (elegida ? ", elegido" : "")
            Accessible.description: model.archivos + (model.mensaje ? ". " + model.mensaje : "")
            QQC2.ToolTip.text: "Ver el trabajo: su resultado, sus salidas y su registro"
            QQC2.ToolTip.visible: hovered
            QQC2.ToolTip.delay: Kirigami.Units.toolTipDelay
            // sin los márgenes que el estilo de KDE deja alrededor del fondo: el fondo es la fila entera y
            // el contenido respeta su relleno (con ellos, la marca de lo elegido caía encima del texto)
            leftInset: 0; rightInset: 0; topInset: 0; bottomInset: 0
            topPadding: Kirigami.Units.smallSpacing * 2; bottomPadding: Kirigami.Units.smallSpacing * 2
            background: FondoSeleccion { elegida: fila.elegida; sobre: fila.hovered; pulsada: fila.pressed; foco: fila.conFoco }
            contentItem: ColumnLayout {
                spacing: Kirigami.Units.smallSpacing / 2
                RowLayout {
                    Layout.fillWidth: true
                    spacing: Kirigami.Units.smallSpacing
                    QQC2.Label {
                        text: fila.model.titulo
                        elide: Text.ElideRight
                        Layout.fillWidth: true
                        font.weight: Font.DemiBold
                    }
                    EtiquetaNivel {
                        text: fila.model.clave === "en_curso" ? fila.model.progreso : fila.model.estado
                        nivel: fila.model.nivel || ""
                        icono: fila.model.icono || ""
                    }
                }
                QQC2.Label {
                    Layout.fillWidth: true
                    text: fila.model.archivos + (fila.model.salidas ? " → " + fila.model.salidas + " salida" + (fila.model.salidas === 1 ? "" : "s") : "")
                          + " · " + fila.model.inicio + (fila.model.duracion && fila.model.duracion !== "—" ? " · " + fila.model.duracion : "")
                    elide: Text.ElideRight
                    font.pointSize: Kirigami.Theme.smallFont.pointSize
                    color: Kirigami.Theme.disabledTextColor
                }
                QQC2.ProgressBar {
                    Layout.fillWidth: true
                    visible: fila.model.clave === "en_curso"
                    from: 0; to: 100; value: fila.model.porcentaje
                    indeterminate: fila.model.porcentaje === 0
                    Accessible.name: "Avance de " + fila.model.titulo
                }
                QQC2.Label {
                    Layout.fillWidth: true
                    visible: fila.model.mensaje !== "" && fila.model.clave !== "hecho"
                    text: fila.model.mensaje
                    wrapMode: Text.WordWrap
                    maximumLineCount: 2
                    elide: Text.ElideRight
                    font: Kirigami.Theme.smallFont
                }
            }
        }
        // vacía: dos líneas arriba, sin el dibujo grande (el panel está siempre a la vista: no es una página)
        ColumnLayout {
            anchors { top: parent.top; left: parent.left; right: parent.right; margins: Kirigami.Units.largeSpacing }
            visible: lista.count === 0
            spacing: Kirigami.Units.smallSpacing
            QQC2.Label {
                Layout.fillWidth: true
                text: panel.t.total === 0 ? "La cola está vacía" : "Ningún trabajo " + panel.e.textoGrupo.toLowerCase()
                wrapMode: Text.WordWrap
            }
            QQC2.Label {
                Layout.fillWidth: true
                visible: panel.t.total === 0
                text: "Elige una herramienta y procesa (Ctrl+Intro): el trabajo aparece aquí con su avance."
                wrapMode: Text.WordWrap
                font: Kirigami.Theme.smallFont
                color: Kirigami.Theme.disabledTextColor
            }
        }
    }
}
