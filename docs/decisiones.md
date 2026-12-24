---
tipo: decision
titulo: Decisiones de raphi y sus pendientes
estado: activo
---
# Decisiones

Registro acumulativo, por tema, de lo que se decidió en este repo y por qué. Cada entrada lleva su fecha;
lo revocado se marca «Superada por …» y no se borra. Los pendientes, con fecha y dueño, al final.

## Producto

### 2026-12-24 · R16: la ventana dice lo justo (segunda ronda de la modernización); afina R15

- **Contexto.** El autor revisó el resultado de la primera ronda: «muchas letras muy abrumadoras», indicaciones que
  hacen parecer el programa hecho solo con IA; quiere la ventana «más precisa, exacta y entendible, nada más».
- **Decisión.** (1) La tarjeta del catálogo lleva el nombre y **una línea** (la primera frase de la descripción del
  motor, `servicios/fichas.una_linea`); la descripción entera, lo que acepta y si tarda van a su pista y a su
  descripción accesible; la etiqueta solo aparece si a la máquina le falta algo. El grupo, su nombre y su cuenta.
  (2) Ningún estado vacío explica qué hacer: una línea. Fuera las instrucciones («Elige…», «Pega el enlace…»,
  «(Ctrl+Intro)»), lo dicho dos veces (las cifras de la cola estaban en su cabecera, en su filtro y en la barra de
  estado: quedan en el filtro; «acepta PDF» estaba en la zona de soltar y en la cabecera: queda en la zona) y las
  etiquetas de la cabecera de la herramienta. (3) La ayuda de cada campo no va bajo el campo: si es de texto y corta,
  de marcador; siempre, en la Ficha. `PaginaFormulario` de gui-comun la escribiría debajo, así que el studio no se la
  pasa. (4) Los motivos de una acción apagada y las pistas de las acciones, cortos y sin referencias a pestañas que
  ya no existen. (5) El ancho del panel de la cola se recuerda (`ventana/cola_ancho`). (6) gui-comun mínima 4.6
  (`install.sh` fija `v4.6.0`): medidas con nombre de `GuiComun.Diseno` y `entorno_de_captura` en `capturar.py`.
- **Lo que no se hace, y por qué.** Las favoritas siguen en el orden en que se marcaron: reordenarlas pide un control
  más en cada tarjeta y son pocas. El avance del trabajo en curso sigue con la barra estándar de KDE, no con
  `AnilloProgreso`: es lo que el usuario ya conoce. «Esc» con un diálogo abierto cierra el diálogo (lo hace Qt antes
  que el atajo) y no detiene el trabajo: es lo esperado. Las descripciones de las fichas del motor no se tocan (son
  del motor y las usan la CLI y la web).
- **Lo vigila** `tests/studio/test_texto.py`: tope de 80 letras para lo visible, ninguna explicación fija en un estado
  vacío, la lista de giros retirados, la tarjeta de una línea y la ayuda fuera del formulario.

### 2026-12-24 · R15: una sola cola acoplada, portada con favoritas y recientes, catálogo con flechas; afina R14

- **Contexto.** El programa de modernización de las aplicaciones de escritorio
  (`meta/programa/08-mantenimiento/modernizacion-escritorio-2026-12-24/`) diagnosticó en Raphi Studio: la cola dos
  veces (panel y vista, dos delegados del mismo modelo), 92 tarjetas iguales que solo se recorrían con Tab, la salida
  del motor en un diálogo modal y cuatro fallos (versión de gui-comun en `install.sh`, borde de tarjeta en oscuro,
  secciones repetidas, `tests/run.sh`).
- **Decisión.** (1) La lista de trabajos vive solo en el panel acoplado de la derecha, plegable (F9) y redimensionable;
  la vista Cola es el detalle del trabajo elegido, con la lista al lado (visión general, filtro, detalle: R30 de los
  fundamentos del programa). (2) La portada del catálogo pone antes «Favoritas» y «Recientes»; con un área o una
  búsqueda no estorban. «Recientes» cuenta lo que se usó (un trabajo encolado), no lo que se abrió para mirar. (3) La
  paleta es una parada del tabulador con flechas dentro, resuelto en el studio (gui-comun no se toca desde aquí; el
  «catálogo de tarjetas con flechas» queda propuesto para la base). (4) La salida del motor pasa a un panel al pie.
  (5) La mínima de gui-comun es la 4.4 y se declara en `escritorio/studio/__init__.py`; no se adopta `Diseno` ni los
  indicadores de la 4.6 porque esa versión aún no está en el remoto público y `install.sh` no podría instalarla.
- **Consecuencias.** `PaginaCola.qml` se llama `PaginaTrabajo.qml`. La acción `herr.salida` conserva nombre y atajo y
  ahora es marcable. Acciones nuevas: `ver.panel_cola` (F9), `herramienta.favorita` (Ctrl+D), `ver.olvidar_recientes`.
  La forma del taller de R14 (soltar arriba, paleta al centro, cola a la derecha) no cambia. No se tocó el motor, la
  CLI, la web ni la ventana web.

### 2026-11-18 · R14: Raphi Studio es un taller (rediseño visual aprobado); afina R12

El autor aprobó el 2026-11-18 las maquetas «con identidad propia» de diez programas («cada programa tiene sus
particularidades visuales»; «el color que toman depende de mi tema personal de KDE»; «las notificaciones usan las de
KDE»). La de Raphi Studio es un **taller**: arriba, la **zona para soltar** archivos y carpetas con lo que ya entró
(`ZonaSoltar.qml`); en el centro, la **paleta de herramientas por familia**, en el orden PDF, imágenes, audio y video,
documentos, y después archivos y recetas (`PaginaCatalogo.qml` sobre `herramientas.paleta`, `familias.ORDEN_PALETA`);
a la derecha, la **cola con su barra de avance** (`PanelCola.qml`, la cola entera sin el filtro de grupo; la barra va
indeterminada mientras el motor no diga cuánto lleva). Lo que cambia y por qué:

- Las **entradas viven en la zona de arriba** en todas las vistas menos la Cola: salen de la barra del estudio y de la
  columna izquierda de la herramienta, que las repetían. Elegir una en la zona la muestra en el monitor de la
  herramienta. La zona se marca con el resaltado del tema mientras algo se arrastra encima; soltar sigue funcionando en
  toda la ventana.
- La **paleta agrupa por familia, no por área**: la familia es el tipo de archivo con que trabaja la persona (lo que
  pidió la maqueta) y cada herramienta tiene una sola, así que nada sale dos veces. Las ocho áreas siguen como filtro
  en la barra, con la búsqueda y «Solo las que sirven»; con entradas, lo que no sirve para ellas queda tenue en vez de
  marcar lo que sirve (que en un grupo entero repetía la misma etiqueta). Si las entradas se vacían, «Solo las que
  sirven» se apaga solo: dejaba la paleta vacía.
- La **fila del último trabajo** al pie de la herramienta se retira: su avance, Detener e «Ir a la cola» están en el
  panel de la derecha. La vista Cola (Ctrl+3) sigue para el detalle (resultado, salidas, registro, repetir) y en ella
  el panel se oculta.
- **Color**: nada propio (ya no había hex; ahora lo vigilan también `Qt.rgba`, `lighter`, `darker` y los avisos
  flotantes). Los estados del panel, con `positive/negative/neutral/activeTextColor`; el violeta de la marca queda solo
  en el lanzador y «Acerca de» (D2 de gui-comun). El cambio de claro a oscuro con la ventana abierta se probó aislado
  (bus propio, `HOME` y `kdeglobals` temporales).
- **Avisos**: todos pasaban ya por `Mensajes` sin acciones, así que van a las notificaciones de KDE (gui-comun 4.1),
  también el fin de un trabajo con la ventana sin foco. En la ventana quedan solo los `InlineMessage` de estado (lo que
  le falta a la herramienta).

Se pierde la navegación con flechas de la cuadrícula: las piezas de la paleta se recorren con Tab y se abren con
Espacio (anotado en `estado.md`).

### 2026-11-11 · R13: la rueda de soltar, otra cara del motor para Dolphin, Krusader y KDE

> **2026-11-11, más tarde: la rueda se muda a Muyu** (repo privado `muyu`, su decisión M1). El autor pidió que fuera la
> aplicación predeterminada de casi todos los archivos y que reuniera Filesystem, Git, LaTeX, Quarto y Huella Studio y
> KDE-Services: eso ya no es una cara de Raphi, y Raphi es público. Se queda aquí lo del motor y el corredor como API
> de proceso de Muyu (`docs/arquitectura.md` §El corredor como API de Muyu); la carpeta escritorio/rueda se fue entero.

Encargo del autor: una rueda al estilo de las herramientas de macOS que convierten soltando un archivo sobre un
sector («y superarla»). Se hace como cara nueva del motor (la carpeta escritorio/rueda), no como herramienta aparte: los
sectores salen de `formatos_de` y `opciones_para`, las opciones de la ficha, y la rueda no nombra operaciones (lo
vigila `tests/test_rueda.py`). Lo que la supera: dos anillos (formatos y herramientas) con «Más» en vez de un menú
fijo de cuatro formatos; cualquier tipo que el motor conozca (PDF, ofimática, imagen, audio, vídeo, subtítulos,
comprimidos, carpetas); varios archivos a la vez; vista previa en vivo de la operación de verdad; encadenar sin soltar
el resultado, con deshacer a la papelera; teclado completo; y tres maneras de llamarla en KDE. Lo nuevo del motor que
pide: «Poner fondo» (`fondo_imagen`), `opciones_para` y la pista de edición `vista` de un parámetro, que deja a una
interfaz poner un editor a la vista sin nombrar la operación (el recorte; la web puede adoptarla después). En Wayland
la rueda no puede aparecer sola al empezar un arrastre en otro programa: por eso el menú, el atajo y la franja del
borde, con layer-shell si está. Se prefirió eso a un plasmoide del panel: no ata la rueda a Plasma ni a un panel, y
el mismo proceso sirve a las tres entradas.

Adenda del mismo día, tras probarla en la sesión real (encargo del autor: «superar» Video Downloader, Metadata
Cleaner y KDE-Services, e integrarse con Okular y LibreOffice): lo que esas aplicaciones hacen y cae en el dominio de
Raphi (documentos, PDF, imágenes, audio, vídeo, archivos) entra **al motor**, no a la rueda, para que la CLI, la web,
Raphi Studio y Qillqa lo tengan a la vez: 13 operaciones nuevas, la limpieza de metadatos con mat2 y su comprobación,
las descargas con avance real, cookies del navegador y listas. Lo de KDE-Services que no es de ese dominio
(administración del sistema, Android, Dropbox, MEGA, SSH, Samba, ISO, kernel, búsquedas, borrado seguro, renombrar en
masa) queda fuera a propósito: no es de un estudio de documentos y medios, y renombrar o destruir originales choca con
el principio de no tocar la entrada. Okular y LibreOffice se complementan por fuera (D-Bus, una macro), sin depender de
ellos.

### 2026-11-02 · R12: Raphi Studio es un estudio multimedia sobre gui-comun 3.0; revisa R11

Encargo del autor (reingeniería de los diez studios, `reingenieria.md`): Raphi no debe parecerse a Dolphin. La ventana
pasa de la distribución navegación · tabla · detalles · consola a `VentanaBase` con tres vistas: el **catálogo** de
herramientas en cuadrícula por las ocho áreas del encargo (calculadas de la ficha en `familias.py`, el único archivo
que nombra operaciones; R4/R9 siguen), el **espacio de trabajo** de cada herramienta (entradas · vista previa de
imagen, PDF, audio, vídeo y texto · opciones de la ficha) y la **cola** como vista propia, con repetir. Procesar
(Ctrl+Intro) lo confirma la base (`operacion="escritura"` con sus consecuencias); abrir y mostrar en Dolphin son de
`escritorio` de la base; elegir archivos y carpetas, `ElegirArchivos`/`ElegirCarpeta` (el diálogo de KDE, comprobado
en la sesión real). El motor, el corredor, las fichas, los trabajos y la regla de no escribir pantallas a mano no
cambian. Se conserva todo en la rama `respaldo/antes-reingenieria-2026-11-02`.

### 2026-11-02 · R11: Raphi Studio es un espacio de trabajo QML + Kirigami sobre gui-comun 2.7; revisa R9

Fase 5 de la modernización de la familia de studios (piloto Git Studio, aprobado por Edison el 2026-11-01). El diseño
y sus once decisiones (S1–S11) están en [`rediseno.md`](rediseno.md) §8: la ventana es un espacio de trabajo al estilo
Dolphin/Kate (herramientas por familia o trabajos por estado, los archivos en una sola lista, la herramienta con su
Resumen, Opciones generadas de la ficha con `PaginaFormulario` del marco, Resultado y Registro); **F5 simula y
Ctrl+Intro aplica tras confirmar**; **la ventana corre con el Python del sistema y el motor como proceso con el `.venv`
del repo** (`escritorio/studio/corredor.py`): el `.venv` trae un PySide6 6.12 con QtWebEngine para la ventana web que
no carga Kirigami, y el del sistema sí; no se crea otro entorno. La cola de trabajos es de la ventana (persistida en su
caché), no la de la API. R9 sigue en lo esencial (ninguna pantalla a mano; `familias.py` es el único que nombra
operaciones; la ventana web se conserva, D7 de la arquitectura QML) y queda revisada en cómo corre el motor (antes, un
`FunctionWorker` en el proceso de la ventana) y en la ventana misma (Widgets, retirada: se lee en la historia de git).
Fuera: la bandeja del sistema con su zona para soltar (sigue en la ventana web; `QSystemTrayIcon` es de QtWidgets) y la
Mesa de trabajo (solo en la web). `gui_comun` se localiza instalado o por `GUI_COMUN_DIR`, nunca subiendo carpetas.

### 2026-10-31 · R9: Raphi Studio, el escritorio nativo de la familia de los studios; revisa R4

Propuesta aprobada por Edison: `meta/programa/08-mantenimiento/familia-studios-2026-10-31.md` del espacio de trabajo.
`raphi` abre **Raphi Studio** (`escritorio/studio/`), de la misma familia visual que Filesystem, Git, Quarto y LaTeX
Studio (el marco común `gui_comun`: barra lateral, paleta Ctrl+K, avisos, consola, tema con acento violeta). R4 había
retirado la GUI nativa por duplicar la web; Raphi Studio no la duplica: **sus páginas se arman de las fichas del
motor**, como los formularios de la web (lo vigila `tests/test_studio.py`: el código del Studio no nombra
operaciones salvo en el mapa de familias). Ordena por el tipo de archivo (Documentos · PDF · Imágenes · Audio y video
· Archivos) en vez de por categoría, y corre el motor en su propio proceso (sin servidor local). La ventana web sigue:
`raphi --web`, y es la que abre `raphi` cuando `gui_comun` no está (Raphi instalado fuera del espacio de trabajo).
La Mesa de trabajo sigue solo en la web.

### 2026-10-31 · R10: llegan las herramientas de medios de scripts-linux; un solo conversor de audio

`video-downloader`, `whisper-transcriber` y `photo-metadata` llegan con su historia a `backends/` y el motor las
expone: `descargar`, `transcribir`, `ajustar_subtitulos`, `auditar_fechas_fotos` (solo lee) y
`ordenar_fotos_por_fecha` (trabaja sobre una copia: el backend renombra en su sitio y aquí el original no se toca).
`audio-converter` llegó y se retiró en el mismo cambio: `convertir_audio` gana `tasa` y conserva las etiquetas del
original, y la CLI acepta carpetas (`-r`). Las tres CLI siguen completas en `backends/`; buscan `core/` subiendo
carpetas para su logger; fuera del espacio de trabajo usan uno mínimo con los mismos nombres (resuelto el mismo día).
Raphi Studio usa el paquete público `gui-comun` (`install.sh`: el repo de al lado o el de GitHub), así que también
corre con Raphi instalado solo; su acceso directo en el menú lo escribe `gui_comun.lanzador`.

### 2026-10-27 · R6: Raphi en Qillqa; Raphi no firma

Publicada el 2026-10-27 (propuesta §8 y §8.1 en el repo de Qillqa). Dos decisiones de Edison:

- **Raphi no firma** (§9.4): la firma digital oficial la hace el sistema del Estado (Firma Perú, ReFirma). Raphi
  verifica firmas (pyHanko) y estampa la firma visible como imagen; no guarda ni usa certificados.
- **Lo que vuelve a la Mesa de Partes es una versión** (§9.6): el PDF recibido es la constancia de lo que llegó y no se
  toca; lo que Raphi le hace (OCR, sello, foliado) queda junto a él como versión.

Dentro de Qillqa, su base y su carpeta las da el anfitrión (`qillqa_raphi`, `~/.cache/qillqa/raphi`): Raphi no sabe de
Qillqa y sus valores por omisión siguen siendo los del escritorio.

### 2026-10-27 · R8: se retiran pdf-suite y page-counter

El motor de Raphi hace todo lo que hacían (las 22 operaciones de pdf-suite, con las mismas opciones de compresión, y
el Excel de page-counter con su fuente «blogs del hub» y la receta `paginas-de-los-blogs`), con pruebas que ellos no
tenían. Se retiran con la etiqueta `antes-retirar-backends-2026-10-27`; su referencia pasa a
`docs/referencia-operaciones.md`, que genera `python -m raphi referencia --aplicar` desde el registro. docflow se
queda entero: es el motor de «a Markdown» y tiene sus tests y su CI; su `docflow pdf` sigue en su CLI, duplicado
con el motor, y no se usa desde Raphi. Los pendientes de los dos backends retirados quedan resueltos por el retiro.

### 2026-10-27 · R4: la ventana nueva y el retiro de la GUI nativa (revisada por R9, 2026-10-31)

La GUI PySide6 nativa (`studio/`) se retira: sus seis páginas las cubre la web (Conversión y PDF por las
herramientas, Metadatos por «editar» y «quitar metadatos», Reportes por «Inventario de páginas» y Trabajos,
Vigilancia por las carpetas vigiladas del escritorio, Sistema por su pantalla). Lo único que no pasa a la web son
la configuración y la caché de docflow, que siguen en su CLI. La versión de la aplicación vive ahora en
`raphi/__init__.py` (`VERSION`). El entorno se crea con el Python del sistema: el de Anaconda carga su libbrotli
1.0.x y QtWebEngine no abre. Se conserva todo en la etiqueta `antes-retirar-studio-2026-10-27`.

### 2026-10-27 · DocFlow Studio se convierte en Raphi, escritorio y web con una sola interfaz

Edison decide que el repo no se separa: la carpeta y el repositorio de GitHub pasan a llamarse `raphi`, la
aplicación también, y Raphi será a la vez la aplicación de escritorio y un módulo de la plataforma Qillqa
(contrato Tiqsi) que funciona solo. Escritorio y web son la misma aplicación: hay una sola interfaz, la
web, y el escritorio la muestra en PySide6 con QtWebEngine más un puente nativo (archivos del disco,
bandeja del sistema, menús de Dolphin, carpetas vigiladas). `page-counter` no se pierde: pasa al motor como
«Inventario de páginas» y la lista de los blogs, como una fuente que solo existe en el espacio de trabajo.
La licencia pasa a AGPL-3.0 (Edison es el único autor; lo publicado antes sigue siendo MIT) y el repo sigue
público, con la guarda del escáner de Tiqsi en cada envío (`scripts/escanear.py`). Supera a la entrada
del 2026-07-13 en lo que dice de la plataforma («no una plataforma») y al plan de `gui-suites` de absorber
el studio. La propuesta completa, con sus fases R0–R8, vive en el repo de Qillqa
(`qillqa/docs/plataforma/propuesta-raphi.md`); R0 es este renombre.

### 2026-07-13 · Una GUI sobre tres backends intactos, no una plataforma

Superada en parte por «2026-10-27 · DocFlow Studio se convierte en Raphi»: Raphi será también un módulo de
plataforma con su web; lo de no adoptar el núcleo propio de la visión de producto sigue en pie.

DocFlow Studio se construye como una aplicación PySide6 que **orquesta** `docflow`, `pdf-suite` y
`page-counter` sin reescribirlos: los dos primeros se invocan como procesos y `page-counter` se importa
como módulo. Cada backend sigue siendo una CLI completa con su instalador, y docflow con sus tests y CI.

La visión de producto escrita ese día proponía otra cosa y **no se adoptó**: un núcleo propio con
`Workspace`, `Document Model`, gestor de plugins y buses de eventos y de comandos, explorador por
consultas, panel de métricas, búsqueda por campos, etiquetas, varios motores de OCR comparables, análisis
con IA, compilación LaTeX desde la GUI, plantillas y una suite común con Quarto Studio sobre un mismo
núcleo. Si alguna vuelve, se decide aquí como entrada nueva.

### 2026-07-13 · Deduplicación: el PDF pasa por pdf-suite; docflow conserva solo PDF/A

`docflow pdf` y `pdf-suite` implementan las mismas operaciones (unir, dividir, rotar, extraer, comprimir,
cifrar, marca de agua, OCR, información). En la app toda operación PDF pasa por pdf-suite, que es
superconjunto; docflow queda como motor de conversión documental y conserva **PDF/A**, que pdf-suite no
implementa. El código sigue duplicado en los backends (ambos son CLIs completas); lo que no se duplica es
la puerta de entrada. Consecuencia: una operación PDF nueva se añade en pdf-suite y en
studio/services/pdfsuite.py (retirado el 2026-10-27), nunca en `docflow pdf`.

### 2026-07-10 · docflow sustituye a script_doc_suite

docflow v3 reemplaza a `script_doc_suite` (v2) y a los scripts sueltos anteriores. Pandoc no lee pptx ni
xlsx: docflow trae parsers OOXML propios en Python stdlib, y aísla LibreOffice en un perfil temporal por
invocación para poder paralelizar.

## Estructura del repo

### 2026-09-07 · Contrato de suites del ecosistema

Cuatro `suite.yml` (`document_studio` en la raíz, uno por backend) con bloques de README generados por
`core/suites.py`; patrón `main` + `config` + `lib` en cada suite; núcleo compartido de `core/`. Dos
excepciones declaradas: docflow conserva su logger propio (niveles, `--quiet`, stdout reservado para
datos) y `page-counter` resuelve la raíz de los blogs con `Path.home()` (los pendientes, en `estado.md`).

### 2026-09-20 · La arquitectura vive en `docs/`, no en el backend

Los principios de diseño de docflow (errores por archivo, Bash orquesta y Python parsea, nada destructivo
sin verificación) valen para las cuatro suites: el documento de arquitectura sube a `docs/arquitectura.md`
y el README de docflow lo enlaza. El CI se dispara solo con cambios en `backends/docflow/`.

### 2026-10-04 · Las puertas de backend son breves; la referencia de cada CLI va a `docs/`

Los README de docflow y pdf-suite habían crecido hasta ser manuales de cientos de líneas con instalación,
referencia, changelog y bitácora de bugs mezclados. Cada backend conserva una puerta corta (qué es, uso,
estructura, límite honesto); la referencia completa va a `docs/referencia-docflow.md` y
docs/referencia-pdf-suite.md (retirado el 2026-10-27), el «cómo extender» a `docs/arquitectura.md`, y la historia de versiones y
correcciones a `CHANGELOG.md`. page-counter cabe en su README y no tiene referencia aparte.

### 2026-10-04 · CHANGELOG.md se conserva aunque la versión viva en el código

Desviación del perfil del ecosistema (NORMATIVA §15.11 pide un manifiesto que declare versión y alguien
que la consuma): aquí ningún `suite.yml` declara versión y no hay etiquetas. Se conserva porque las
cuatro herramientas muestran su versión al usuario (`--version` y la ventana de la app) y el repo es
público. La versión se declara en `backends/docflow/lib/core/constants.sh`, backends/pdf-suite/config.sh (retirado el 2026-10-27),
backends/page-counter/config.py (retirado el 2026-10-27) y studio/__init__.py (hoy `raphi/__init__.py`); `CHANGELOG.md` la sigue por herramienta y no
registra fases internas del ecosistema, que quedan en el `git log`.

### 2026-10-04 · La visión de producto sale del repo

La visión de producto (docs/vision.md, llegada del vault el 2026-09-20 como plan cumplido) era la
transcripción de una conversación con un asistente. Contra la regla de que un documento `hecho` no se
edita, manda la de no dejar rastro de conversaciones con asistentes en un repo público: se eliminó y git
conserva el original. Lo que tenía de decisión está en la primera entrada de este registro.

### 2026-11-03 · Los pendientes pasan a `estado.md`; las alertas de Dependabot

**`estado.md`** (RQ-DOC-02 del validador): la regla 10 de la guía raíz pide que lo pendiente viva en `estado.md`
§Por hacer, con fecha y dueño, y una guía de repo concreta la raíz, no la contradice. La tabla de §Pendientes de este
documento pasó entera a `estado.md` (lo resuelto, a §Hecho); este registro vuelve a ser solo de decisiones.

**Dependabot** (87 alertas abiertas, todas de pip; npm sin ninguna, `npm audit`): las cinco de yt-dlp se cierran
con 2026.10.26 en `backends/whisper-transcriber/requirements.txt` (versión por fecha: no hay mayor que cruzar; las
opciones que pasan `video-downloader` y `whisper-transcriber` existen en ella, y `--user-agent`, que no sale en su
ayuda, se sigue aceptando como antes). Las 82 de Pillow piden 13.0.0: es un cambio de mayor y la versión es la de
Qillqa (Raphi corre en su proceso), así que no se cambia aquí sola. Se probó sin tocar el `.venv`: Pillow 13.0.0
instalado aparte y antepuesto en `PYTHONPATH` (con `pillow-heif` 1.8.1 registrándose bien), la suite del motor
(`.venv/bin/python -m pytest -q tests`) da el mismo resultado que con 12.3.0. Queda al autor subirla a la vez en los
dos proyectos (`estado.md`).
