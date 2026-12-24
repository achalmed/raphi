// PaginaTrabajo — el trabajo elegido en la cola (Ctrl+3; antes PaginaCola, que traía además su propia lista de
// trabajos: desde la modernización del 2026-12-24 la lista está una sola vez, en el panel acoplado de la derecha,
// PanelCola, y sigue a la vista mientras se lee el detalle): sus entradas, opciones y salida, el resultado (el plan si
// fue simulado), las salidas con su vista previa (abrir con su aplicación, mostrar en Dolphin) y el registro del
// motor — con Detener, Quitar, Repetir e Ir a su herramienta. En una ventana angosta, donde el panel no cabe al lado,
// `conVolver` muestra el botón que regresa a la lista.
import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami
import GuiComun

ColumnLayout {
    id: raiz
    readonly property var t: studio.trabajos
    readonly property var e: studio.espacio
    property bool conVolver: false
    signal volver()
    Accessible.name: "Trabajo elegido"
    spacing: 0
    Kirigami.PlaceholderMessage {
        Layout.fillWidth: true
        Layout.fillHeight: true
        visible: !raiz.t.hayActual
        icon.name: "view-task"
        text: "Elige un trabajo"
        explanation: raiz.t.total === 0 ? "La cola está vacía: procesa algo (Ctrl+Intro) y aquí verás su resultado, sus salidas y su registro."
                                        : "En la cola de la derecha (flechas e Intro): su resultado, sus salidas con vista previa y el registro del motor."
    }
    ColumnLayout {
        visible: raiz.t.hayActual
        Layout.fillWidth: true
        Layout.margins: Kirigami.Units.largeSpacing
        spacing: Kirigami.Units.smallSpacing
        RowLayout {
            Layout.fillWidth: true
            QQC2.ToolButton {
                visible: raiz.conVolver
                icon.name: "go-previous"
                text: "Cola"
                onClicked: raiz.volver()
                QQC2.ToolTip.text: "Volver a la lista de trabajos"
                QQC2.ToolTip.visible: hovered
                QQC2.ToolTip.delay: Kirigami.Units.toolTipDelay
            }
            Kirigami.Heading { level: 2; text: raiz.t.titulo + (raiz.t.simulado ? " (simulación)" : ""); elide: Text.ElideRight; Layout.fillWidth: true }
            BotonAccion { accion: studio.acciones.accion("op.cancelar"); visible: raiz.t.estado === "en_curso" }
            BotonAccion { accion: studio.acciones.accion("trabajos.quitar"); visible: raiz.t.estado === "en_cola" }
            BotonAccion { accion: studio.acciones.accion("trabajos.repetir"); visible: raiz.t.estado !== "en_cola" && raiz.t.estado !== "en_curso" }
            BotonAccion { accion: studio.acciones.accion("trabajos.herramienta"); conTexto: false }
        }
        QQC2.ProgressBar {
            Layout.fillWidth: true
            visible: raiz.t.estado === "en_curso"
            from: 0; to: 100; value: raiz.t.progreso
            indeterminate: raiz.t.progreso === 0
            Accessible.name: "Avance de " + raiz.t.titulo
        }
        Kirigami.FormLayout {
            Layout.fillWidth: true
            wideMode: true
            Layout.alignment: Qt.AlignLeft
            QQC2.Label { Kirigami.FormData.label: "Estado:"; text: raiz.t.textoEstado + (raiz.t.mensaje ? " · " + raiz.t.mensaje : ""); wrapMode: Text.WordWrap; Layout.fillWidth: true }
            QQC2.Label { Kirigami.FormData.label: "Entradas:"; text: raiz.t.textoArchivos; wrapMode: Text.WordWrap; Layout.fillWidth: true }
            QQC2.Label { Kirigami.FormData.label: "Opciones:"; text: raiz.t.textoOpciones; wrapMode: Text.WordWrap; Layout.fillWidth: true }
            QQC2.Label { Kirigami.FormData.label: "Salida:"; text: raiz.t.destino; wrapMode: Text.WrapAnywhere; Layout.fillWidth: true }
            QQC2.Label { Kirigami.FormData.label: "Inicio:"; text: raiz.t.inicio + (raiz.t.duracion ? " · " + raiz.t.duracion : "") }
        }
    }
    SelectorSegmentado {
        id: pestanas
        // qué se ve del trabajo: su propio estado (el selector de la base solo avisa con `elegida`)
        property string vista: "resultado"
        readonly property int currentIndex: ["resultado", "salidas", "registro"].indexOf(vista)
        visible: raiz.t.hayActual
        Layout.leftMargin: Kirigami.Units.largeSpacing
        Layout.bottomMargin: Kirigami.Units.smallSpacing
        titulo: "Lo que se ve del trabajo"
        actual: vista
        onElegida: (clave) => vista = clave
        opciones: [{ clave: "resultado", texto: "Resultado", icono: "view-task" },
                   { clave: "salidas", texto: "Salidas", icono: "document-preview", contador: raiz.t.nSalidas, visible: raiz.t.nSalidas > 0 },
                   { clave: "registro", texto: "Registro", icono: "utilities-terminal" }]
        Connections { target: raiz.t; function onCambiado() { if (raiz.t.nSalidas === 0 && pestanas.vista === "salidas") pestanas.vista = "resultado" } }
    }
    StackLayout {
        visible: raiz.t.hayActual
        Layout.fillWidth: true
        Layout.fillHeight: true
        currentIndex: pestanas.currentIndex
        VistaTexto {
            texto: raiz.t.resultado
            markdown: true
            mensajeVacio: raiz.t.estado === "en_curso" ? "En curso: " + raiz.t.progreso + " %" : raiz.t.estado === "en_cola" ? "En cola" : "Sin informe"
            iconoVacio: "view-task"
            nombreAccesible: "Resultado del trabajo"
        }
        ColumnLayout {
            spacing: 0
            Flow {
                Layout.fillWidth: true
                Layout.margins: Kirigami.Units.smallSpacing
                spacing: Kirigami.Units.smallSpacing
                Repeater {
                    model: raiz.t.salidas
                    delegate: QQC2.Button {
                        required property var modelData
                        required property int index
                        text: String(modelData).split("/").pop()
                        icon.name: "document-preview"
                        checkable: true
                        checked: raiz.t.salidaActual === String(modelData)
                        onClicked: { raiz.t.fijarSalida(index); studio.vista.mostrar(String(modelData)) }
                    }
                }
            }
            VistaPrevia {
                Layout.fillWidth: true
                Layout.fillHeight: true
                vacio: "Elige una salida arriba"
            }
        }
        VistaTexto {
            texto: raiz.t.registro
            definicion: "Bash"
            mensajeVacio: "Sin registro todavía"
            iconoVacio: "utilities-terminal"
            nombreAccesible: "Registro del trabajo"
        }
    }
}
