// PaginaCatalogo — la paleta de herramientas del taller (rediseño aprobado del 2026-11-18; modernización del
// 2026-12-24): en la portada, «Favoritas» y «Recientes» antes de las familias; después las herramientas agrupadas por
// familia, en el orden del taller (PDF, imágenes, audio y video, documentos; después archivos y recetas), cada una con
// su icono sobre el color de su familia, qué hace, los formatos que acepta y si está lista en esta máquina (o qué le
// falta). Con entradas, la que no sirve para ellas queda tenue. Los filtros de siempre (área, búsqueda, «solo las que
// sirven») deciden qué entra; el agrupado lo arma Python (`herramientas.paleta`).
//
// Teclado: la paleta es UNA parada del tabulador (no 92): dentro se anda con las flechas (arriba y abajo saltan de fila
// y de grupo por posición), Inicio y Fin van a la primera y a la última, Intro o Espacio abren la herramienta y Ctrl+D
// la marca como favorita (la acción «Favorita» de la ventana). Un clic abre el espacio de trabajo de la herramienta.
import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami
import GuiComun

QQC2.ScrollView {
    id: pagina
    readonly property var h: studio.herramientas
    readonly property var e: studio.espacio
    readonly property var a: studio.archivos
    readonly property int anchoPieza: Kirigami.Units.gridUnit * 16
    // la tarjeta en que se queda el tabulador: su índice en el recorrido y su clave (grupo/ref), que sobrevive a que la
    // paleta se rehaga (marcar una favorita añade un grupo arriba y corre los índices)
    property int actual: 0
    property string claveActual: ""
    contentWidth: availableWidth
    QQC2.ScrollBar.horizontal.policy: QQC2.ScrollBar.AlwaysOff
    objectName: "paginaCatalogo"
    Accessible.name: "Paleta de herramientas"
    Accessible.description: "Flechas para moverse, Intro para abrir, Ctrl+D para marcar como favorita"

    PaletaCategorica { id: paleta }

    // ------------------------------------------------------------------ el recorrido con el teclado
    function piezas() {
        const salida = []
        for (let g = 0; g < grupos.count; g++) {
            const grupo = grupos.itemAt(g)
            if (!grupo) continue
            for (let i = 0; i < grupo.tarjetas.count; i++) {
                const pieza = grupo.tarjetas.itemAt(i)
                if (pieza) salida.push(pieza)
            }
        }
        return salida
    }
    function enfocar(pieza) {
        if (!pieza) return false
        pieza.forceActiveFocus(Qt.TabFocusReason)
        return true
    }
    function enfocarPrimera() { return enfocar(piezas()[0]) }
    function enfocarActual() {
        const todas = piezas()
        return enfocar(todas.find(p => p.clave === claveActual) || todas[Math.min(actual, todas.length - 1)])
    }
    function asegurarVisible(pieza) {
        const lienzo = pagina.contentItem
        const y = pieza.mapToItem(columna, 0, 0).y
        const margen = Kirigami.Units.largeSpacing * 2
        if (y - margen < lienzo.contentY) lienzo.contentY = Math.max(0, y - margen)
        else if (y + pieza.height + margen > lienzo.contentY + lienzo.height) lienzo.contentY = y + pieza.height + margen - lienzo.height
    }
    // a la tarjeta de al lado (dx) o a la más cercana de la fila de arriba o de abajo (dy), aunque sea de otro grupo
    function mover(desde, dx, dy) {
        const todas = piezas()
        const i = todas.indexOf(desde)
        if (i < 0) return
        if (dx !== 0) { enfocar(todas[Math.max(0, Math.min(todas.length - 1, i + dx))]); return }
        const p = desde.mapToItem(columna, 0, 0)
        let mejor = null, mejorFila = 0, mejorLado = 0
        for (const otra of todas) {
            const q = otra.mapToItem(columna, 0, 0)
            const fila = (q.y - p.y) * dy
            if (fila < desde.height / 2) continue                 // la misma fila o la dirección contraria
            const lado = Math.abs(q.x - p.x)
            if (mejor === null || fila < mejorFila - 1 || (Math.abs(fila - mejorFila) <= 1 && lado < mejorLado)) {
                mejor = otra; mejorFila = fila; mejorLado = lado
            }
        }
        enfocar(mejor)
    }
    function irAlExtremo(ultima) { const todas = piezas(); enfocar(ultima ? todas[todas.length - 1] : todas[0]) }

    // la paleta se rehace entera cuando cambia (filtro, favorita, uso): si el foco estaba en una tarjeta, vuelve a la
    // misma herramienta en cuanto están las tarjetas nuevas
    function reenfocarLuego() { Qt.callLater(() => { if (pagina.e.vista === "catalogo") pagina.enfocarActual() }) }

    // la pastilla de un icono: un círculo teñido del color de su familia con el icono de la acción, monocromo
    component Pastilla: Rectangle {
        property string icono: ""
        property color tono: Kirigami.Theme.highlightColor
        property real lado: Kirigami.Units.gridUnit * 2.2
        implicitWidth: lado
        implicitHeight: lado
        radius: lado / 2
        color: Kirigami.ColorUtils.tintWithAlpha(Kirigami.Theme.backgroundColor, tono, 0.16)
        border.width: 1
        border.color: Kirigami.ColorUtils.tintWithAlpha(Kirigami.Theme.backgroundColor, tono, 0.38)
        Kirigami.Icon {
            anchors.centerIn: parent
            source: parent.icono
            fallback: "system-run"
            isMask: true
            color: Kirigami.ColorUtils.linearInterpolation(parent.tono, Kirigami.Theme.textColor, 0.35)
            implicitWidth: Kirigami.Units.iconSizes.smallMedium
            implicitHeight: implicitWidth
        }
    }

    ColumnLayout {
        id: columna
        width: pagina.availableWidth
        spacing: 0

        Repeater {
            id: grupos
            model: pagina.h.paleta
            delegate: ColumnLayout {
                id: grupo
                required property var modelData
                readonly property alias tarjetas: tarjetas
                readonly property color tono: paleta.rol(modelData.rol || "gris")
                Layout.fillWidth: true
                Layout.leftMargin: Kirigami.Units.largeSpacing * 2
                Layout.rightMargin: Kirigami.Units.largeSpacing * 2
                Layout.topMargin: Kirigami.Units.largeSpacing * 2
                spacing: Kirigami.Units.largeSpacing

                // el grupo: su pastilla, su nombre, cuántas y para qué
                RowLayout {
                    Layout.fillWidth: true
                    spacing: Kirigami.Units.largeSpacing
                    Pastilla { icono: grupo.modelData.icono; tono: grupo.tono; lado: Kirigami.Units.gridUnit * 1.6 }
                    Kirigami.Heading { level: 2; text: grupo.modelData.texto }
                    EtiquetaNivel { text: grupo.modelData.herramientas.length; Layout.alignment: Qt.AlignVCenter }
                    QQC2.Label {
                        Layout.fillWidth: true
                        text: grupo.modelData.descripcion
                        color: Kirigami.Theme.disabledTextColor
                        elide: Text.ElideRight
                        leftPadding: Kirigami.Units.smallSpacing
                    }
                }

                // sus herramientas, en tarjetas que responden al ratón y al teclado
                GridLayout {
                    id: rejilla
                    Layout.fillWidth: true
                    columns: Math.max(1, Math.floor((pagina.availableWidth - Kirigami.Units.largeSpacing * 4) / pagina.anchoPieza))
                    // el ancho de una columna (del ancho de la página, no del propio de la rejilla: sería un bucle): una fila a medias (dos favoritas, una reciente) no estira sus tarjetas
                    readonly property real anchoColumna: Math.floor((pagina.availableWidth - Kirigami.Units.largeSpacing * 4 - columnSpacing * (columns - 1)) / columns)
                    columnSpacing: Kirigami.Units.smallSpacing
                    rowSpacing: Kirigami.Units.smallSpacing
                    Repeater {
                        id: tarjetas
                        model: grupo.modelData.herramientas
                        delegate: QQC2.ItemDelegate {
                            id: pieza
                            objectName: "pieza"
                            required property var modelData
                            required property int index
                            readonly property int plano: grupo.modelData.inicio + index
                            readonly property string clave: grupo.modelData.familia + "/" + modelData.ref
                            // el color de la familia de la herramienta (en «Favoritas» y «Recientes» conviven varias)
                            readonly property color tono: paleta.rol(modelData.rol || "gris")
                            // con entradas, la que no sirve para ellas queda tenue (sigue abriéndose)
                            readonly property bool atenuada: pagina.a.total > 0 && !modelData.sirve
                            Layout.fillWidth: true
                            Layout.preferredWidth: pagina.anchoPieza
                            Layout.maximumWidth: rejilla.anchoColumna
                            Layout.fillHeight: true
                            hoverEnabled: true
                            // una sola parada del tabulador para toda la paleta: la tarjeta en que se quedó el foco
                            activeFocusOnTab: plano === pagina.actual
                            onClicked: pagina.h.irA(modelData.ref)
                            onActiveFocusChanged: {
                                if (!activeFocus) return
                                pagina.actual = plano
                                pagina.claveActual = clave
                                pagina.h.fijarEnfocada(modelData.ref)
                                pagina.asegurarVisible(pieza)
                            }
                            // si la paleta se rehace con el foco aquí, el foco vuelve a la misma herramienta
                            Component.onDestruction: if (activeFocus) pagina.reenfocarLuego()
                            Keys.onLeftPressed: pagina.mover(pieza, -1, 0)
                            Keys.onRightPressed: pagina.mover(pieza, 1, 0)
                            Keys.onUpPressed: pagina.mover(pieza, 0, -1)
                            Keys.onDownPressed: pagina.mover(pieza, 0, 1)
                            Keys.onReturnPressed: clicked()
                            Keys.onEnterPressed: clicked()
                            Keys.onPressed: event => {
                                if (event.key === Qt.Key_Home) { pagina.irAlExtremo(false); event.accepted = true }
                                else if (event.key === Qt.Key_End) { pagina.irAlExtremo(true); event.accepted = true }
                            }
                            Accessible.name: modelData.titulo + (grupo.modelData.portada ? ", en " + grupo.modelData.texto : "")
                            Accessible.description: modelData.descripcion + ". " + modelData.estado + (modelData.favorita ? ". Favorita" : "")
                                                    + (modelData.sirve ? ". Sirve para las entradas" : "")
                            Accessible.role: Accessible.Button
                            QQC2.ToolTip.text: modelData.descripcion + "\n" + modelData.areaTexto
                            QQC2.ToolTip.visible: hovered && !estrella.hovered
                            QQC2.ToolTip.delay: Kirigami.Units.toolTipDelay
                            // sin los márgenes que el estilo de KDE deja alrededor del fondo: el fondo es la fila entera y
                            // el contenido respeta su relleno (con ellos, la marca de lo elegido caía encima del texto)
                            leftInset: 0; rightInset: 0; topInset: 0; bottomInset: 0
                            padding: Kirigami.Units.largeSpacing
                            topPadding: Kirigami.Units.smallSpacing * 2; bottomPadding: Kirigami.Units.smallSpacing * 2
                            // el borde, con el contraste de marco del tema (el de las tarjetas y los separadores de
                            // Kirigami): con el 8 % de antes la tarjeta se quedaba sin borde en un esquema oscuro
                            background: Rectangle {
                                radius: Kirigami.Units.cornerRadius
                                color: pieza.pressed ? Kirigami.ColorUtils.tintWithAlpha(Kirigami.Theme.backgroundColor, pieza.tono, 0.14)
                                     : pieza.hovered || pieza.visualFocus ? Kirigami.ColorUtils.tintWithAlpha(Kirigami.Theme.backgroundColor, pieza.tono, 0.08)
                                     : "transparent"
                                border.width: pieza.visualFocus ? 2 : 1
                                border.color: pieza.visualFocus ? Kirigami.Theme.focusColor
                                            : pieza.hovered ? Kirigami.ColorUtils.tintWithAlpha(Kirigami.Theme.backgroundColor, pieza.tono, 0.40)
                                            : Kirigami.ColorUtils.linearInterpolation(Kirigami.Theme.backgroundColor, Kirigami.Theme.textColor, Kirigami.Theme.frameContrast)
                                Behavior on color { ColorAnimation { duration: Kirigami.Units.shortDuration } }
                            }
                            // favorita: la estrella llena se ve siempre; la vacía, al pasar el ratón o con el foco.
                            // Con el teclado es Ctrl+D (no es otra parada del tabulador en cada tarjeta). Va encima de la tarjeta, arriba a
                            // la derecha: dentro de la fila reservaba su ancho aunque no se viera
                            QQC2.ToolButton {
                                id: estrella
                                anchors { top: parent.top; right: parent.right; margins: Kirigami.Units.smallSpacing / 2 }
                                z: 1
                                icon.name: pieza.modelData.favorita ? "rating" : "rating-unrated"
                                opacity: pieza.modelData.favorita || pieza.hovered || pieza.visualFocus ? 1 : 0
                                focusPolicy: Qt.NoFocus
                                display: QQC2.AbstractButton.IconOnly
                                text: (pieza.modelData.favorita ? "Quitar de favoritas: " : "Marcar como favorita: ") + pieza.modelData.titulo
                                      + (grupo.modelData.portada ? ", en " + grupo.modelData.texto : "")
                                Accessible.name: text
                                QQC2.ToolTip.text: pieza.modelData.favorita ? "Quitar de favoritas (Ctrl+D)" : "Marcar como favorita (Ctrl+D)"
                                QQC2.ToolTip.visible: hovered
                                QQC2.ToolTip.delay: Kirigami.Units.toolTipDelay
                                onClicked: pagina.h.alternarFavorita(pieza.modelData.ref)
                            }
                            contentItem: RowLayout {
                                spacing: Kirigami.Units.largeSpacing
                                Pastilla {
                                    icono: pieza.modelData.icono
                                    tono: pieza.tono
                                    opacity: pieza.atenuada || !pieza.modelData.disponible ? 0.5 : 1
                                    Layout.alignment: Qt.AlignTop
                                }
                                ColumnLayout {
                                    Layout.fillWidth: true
                                    Layout.alignment: Qt.AlignTop
                                    spacing: Kirigami.Units.smallSpacing / 2
                                    opacity: pieza.atenuada ? 0.5 : 1
                                    QQC2.Label {
                                        text: pieza.modelData.titulo
                                        font.weight: Font.DemiBold
                                        elide: Text.ElideRight
                                        Layout.fillWidth: true
                                        Layout.rightMargin: estrella.opacity > 0 ? estrella.width - Kirigami.Units.largeSpacing : 0
                                    }
                                    QQC2.Label {
                                        text: pieza.modelData.descripcion
                                        wrapMode: Text.WordWrap
                                        maximumLineCount: 2
                                        elide: Text.ElideRight
                                        Layout.fillWidth: true
                                        font.pointSize: Kirigami.Theme.smallFont.pointSize
                                        opacity: 0.8
                                    }
                                    RowLayout {
                                        Layout.fillWidth: true
                                        Layout.topMargin: Kirigami.Units.smallSpacing / 2
                                        spacing: Kirigami.Units.smallSpacing
                                        QQC2.Label {
                                            Layout.fillWidth: true
                                            text: pieza.modelData.formatos
                                            elide: Text.ElideRight
                                            font.pointSize: Kirigami.Theme.smallFont.pointSize
                                            color: Kirigami.Theme.disabledTextColor
                                        }
                                        // lo que le falta a la máquina, o que tarda: etiquetas del color de su nivel
                                        EtiquetaNivel {
                                            visible: !pieza.modelData.disponible || pieza.modelData.larga
                                            text: !pieza.modelData.disponible ? pieza.modelData.estado : "tarda"
                                            nivel: !pieza.modelData.disponible ? "negativo" : "neutro"
                                            icono: !pieza.modelData.disponible ? "dialog-warning" : "chronometer"
                                            elide: Text.ElideRight
                                            Layout.maximumWidth: pieza.width * 0.55
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }

        Kirigami.PlaceholderMessage {
            Layout.fillWidth: true
            Layout.preferredHeight: pagina.availableHeight
            Layout.leftMargin: Kirigami.Units.gridUnit * 4
            Layout.rightMargin: Kirigami.Units.gridUnit * 4
            visible: pagina.h.paleta.length === 0
            icon.name: pagina.h.total === 0 ? "view-refresh" : "edit-find"
            text: pagina.h.total === 0 ? (pagina.h.motivoSinFichas ? "El motor no respondió" : "Leyendo las fichas del motor…") : "Ninguna herramienta"
            explanation: pagina.h.total === 0 ? (pagina.h.motivoSinFichas || "F6 las vuelve a leer.") : "Nada cumple «" + pagina.e.textoFiltro + "»."
        }
        Item { Layout.preferredHeight: Kirigami.Units.largeSpacing * 2 }
    }
}
