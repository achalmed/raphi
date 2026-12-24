// DialogoAjustesStudio — «Configurar Raphi Studio…»: qué hacer con lo que llega, la terminal y el intérprete del motor.
import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami
import org.kde.kirigamiaddons.formcard as FormCard
import GuiComun

DialogoAjustes {
    id: dialogo
    title: "Configurar Raphi Studio"
    readonly property var a: studio.ajustes
    modulos: [{ titulo: "General", icono: "configure", pagina: paginaGeneral }]
    onGuardado: { dialogo.a.guardar(); ventana.mensajes.mostrar("Preferencias guardadas.", "positivo") }

    Component {
        id: paginaGeneral
        ColumnLayout {
            function guardar() { dialogo.a.filtrarAlRecibir = filtrar.checked; dialogo.a.terminal = terminal.text }
            FormCard.FormHeader { title: "Catálogo" }
            FormCard.FormCard {
                FormCard.FormCheckDelegate { id: filtrar; text: "Al soltar archivos, mostrar solo las herramientas que los aceptan"; checked: dialogo.a.filtrarAlRecibir }
            }
            FormCard.FormHeader { title: "Motor" }
            FormCard.FormCard {
                FormCard.FormTextDelegate { text: "Intérprete"; description: dialogo.a.interpreteMotor + (dialogo.a.hayVenv ? "" : " · falta el .venv del repo") }
            }
            FormCard.FormHeader { title: "Sistema" }
            FormCard.FormCard {
                FormCard.FormTextFieldDelegate { id: terminal; label: "Terminal"; text: dialogo.a.terminal; placeholderText: "konsole" }
            }
        }
    }
}
