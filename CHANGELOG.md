---
tipo: changelog
estado: activo
---
# CHANGELOG — raphi (antes DocFlow Studio; repo `achalmed/raphi`, antes `scripts_for_libreoffice`)

Versiones de las herramientas del repo, cada una con su número, según
[Keep a Changelog 1.1.0](https://keepachangelog.com/es-ES/1.1.0/) y [SemVer 2.0.0](https://semver.org/lang/es/).
La versión vigente se declara en el código: `version` de `pyproject.toml` (Raphi: motor, CLI, API, web y
escritorio) y `DOCFLOW_VERSION` (`backends/docflow/lib/core/constants.sh`). pdf-suite y page-counter se
retiraron el 2026-10-27; su historia queda abajo. Sin etiquetas de versión: por qué se lleva igualmente, en
`docs/decisiones.md`.

<!-- Mantén «Sin publicar» arriba en cada herramienta; al subir su versión en el código, sus entradas pasan a la versión nueva con fecha ISO. -->

## Raphi (motor, CLI y recetas)

### Sin publicar

#### Añadido (2026-12-21, transcribir en una laptop sin tarjeta gráfica)

- **El motor liviano de Whisper** (`backends/whisper-transcriber/lib/motor_liviano.py`): si está instalado
  `faster-whisper` en su entorno aparte (`~/.local/share/raphi/whisper` o `RAPHI_WHISPER_DIR`), `transcribir` lo usa en
  lugar del CLI `whisper`, con las mismas salidas. Dice cuánto lleva mientras trabaja, con la mitad de los hilos y
  prioridad baja. Sin él, todo sigue como antes.
- **`contrato.ejecutar` acepta `progreso` y `cancelado`**, para que quien monta Raphi muestre el avance o lo detenga.

#### Corregido (2026-12-24)

- **Un audio sin voz ya no cuenta como fallo de escritura.** Whisper deja el `.srt` y el `.txt` en cero bytes cuando no
  reconoce nada, y `transcribir` terminaba en «La salida no se escribió: reunion.srt». Ahora los vacíos se quitan: con
  «Todos» quedan los que sí traen algo (el JSON y el VTT), y si se pidió solo texto o subtítulos el mensaje es «No se
  reconoció ninguna voz en el audio». Igual al transcribir lo descargado.

#### Corregido (2026-12-21)

- **Cancelar detiene también lo que lanzó el backend.** Se mataba solo al primer programa, y Whisper o ffmpeg podían
  seguir horas sin dueño (`raphi/motor/utiles.py`).

#### Añadido (2026-12-19, el aire de iLovePDF e iLoveIMG)

- **La web se ve y se usa como los sitios de herramientas en línea.** La portada lleva el título grande al centro,
  las categorías en píldoras (con «Recetas» como una más) y cada herramienta en una tarjeta grande con su ícono,
  nombre y qué hace; las nuevas llevan «¡Nuevo!». Cada herramienta va en tres pasos: la portada con el botón grande
  «Seleccionar archivos…» (toda la página recibe lo soltado), la mesa con los archivos en tarjetas con miniatura
  (quitar, mover, «+» para añadir) y las opciones a la derecha con el botón grande que la corre, y «¡Listo!» con la
  descarga grande y «Seguir con…». El tono sale de lo que recibe la herramienta: rojo los PDF, azul las imágenes,
  violeta audio y video, verde los demás archivos (`web/src/lib/identidad.ts`, `web/src/componentes/Subida.tsx`).
- **Doce herramientas que tenían esos sitios y Raphi no** (`raphi/motor/imagen_editar.py`, todas locales): girar
  imagen, editor de fotos (brillo, contraste, saturación, nitidez, filtros y marco), marca de agua en imagen, crear
  meme, crear GIF animado, ampliar imagen (2×, 3×, 4×), eliminar fondo (el fondo liso unido a los bordes, a PNG
  transparente), pixelar o desenfocar una zona, recortar PDF (al contenido o por márgenes), PDF a PowerPoint (pide
  `python-pptx`), HTML a PDF y HTML a imagen (con Chrome sin ventana). Pruebas en `tests/test_imagen_editar.py`.

#### Corregido (2026-12-18, el video de Facebook que se congelaba)

- **Un video bajado se ve entero aunque la grabación cambie de tamaño a mitad.** Edison bajó una grabación de un
  vivo de Facebook (RSM Digital, 10 min) y al reproducirla el audio seguía y la imagen se quedaba quieta. El archivo
  traía la imagen a cuatro tamaños alternados (1280×720, 640×360, 768×432 y 1024×576: el emisor bajó la calidad
  cuando flaqueó su señal) y el MP4 solo declaraba el primero, así que los reproductores se pegaban en el primer
  cambio, a los 6,85 s. `backends/video-downloader/lib/tamano_unico.py` revisa cada video ya bajado (solo los
  cuadros clave, rápido) y, si tiene más de un tamaño, rehace la imagen al mayor, sin deformar y a un ritmo de cuadros
  fijo, con el audio copiado; si tiene uno solo, no lo toca. yt-dlp lo corre con `--exec` en los modos con video
  (`lib/options.sh`), así que entra sin reiniciar la API. Un tramo (`--clip`) ya salía con un solo tamaño. Prueba:
  un video armado con dos tamaños sale con uno, con su duración y su audio.

#### Cambiado (2026-12-13, la portada de la web)

- **La portada de herramientas toma las superficies del mosaico** (el lenguaje del Inicio de Qillqa): la franja con el
  título y lo que hay, y los estados vacíos en su ficha (solo la web; el escritorio no cambia).

#### Añadido (2026-12-08, Transcribir un enlace)

- «Descargar video o audio» puede transcribir lo que baja con Whisper (Más opciones: idioma y formato). La rueda de un
  enlace, en Muyu y en Raphi Studio, ofrece «Transcribir», que baja el audio y entrega los subtítulos en SRT. Sin Whisper,
  la opción sale con lo que falta, y la descarga lo dice antes de bajar nada.

#### Corregido (2026-12-07, la descarga desde la nota de un diario)

- «Descargar video o audio» baja el video de la nota cuando el enlace es de un sitio que yt-dlp no conoce (canaln.pe,
  por ejemplo). Antes, su extractor genérico tomaba el primer iframe de la página, que podía ser el promocional de
  `<noscript>`. Ahora Raphi lee el video que la página declara en sus datos estructurados (JSON-LD `VideoObject`) y
  baja ese. La consulta previa de la web y de Raphi Studio muestra ese mismo video, con el sitio de la nota.

#### Corregido (2026-11-19, lo que vio el autor en Raphi Studio)

- En un directo, el «ahora» de la barra (y el inicio, cuando la ventana ya está llena) corre con el reloj.
- La Ficha de Raphi Studio llena su diálogo (antes, una caja chica y el resto en blanco).
- La cola dice «1 archivo listo» (no «0 archivos») y la salida sin archivos de entrada es la carpeta de Descargas.
- La página de una herramienta cabe en una ventana angosta; las marcas de la barra del tramo, hacia adentro.

#### Añadido (2026-11-19, la descarga guiada en la web, en Qillqa y en Raphi Studio)

- «Descargar video o audio» sin terminal: al pegar el enlace se ve qué video es (miniatura, título, canal, duración,
  vertical, calidad máxima; si es una lista; si está EN VIVO y de qué hora a qué hora se puede bajar); el tramo se elige
  con una barra y dos horas («Todo el video» o «Solo un tramo»; en vivo, siempre por la hora, con «los últimos 5, 15 o
  30 min»); la calidad y el formato del audio aparecen según lo que se baje; lo demás, plegado en «Más opciones»; el
  botón dice «Descargar» y la barra de avance cuenta las partes del tramo y el recorte.
- Lo que lo hace posible es genérico y está en la ficha: `Parametro.si`, `Parametro.grupo`, las vistas «enlace» y
  «tramo», `Operacion.accion`; `consultar_enlace` y `leer_tramo` en el motor; `GET /api/raphi/enlace`;
  `corredor.py enlace`. La web (`CampoEnlace`, `EditorTramo`) llega sola a Qillqa, que monta el módulo web.
- La calidad cuenta el lado corto (`-S res:` de yt-dlp): un reel vertical de 720×1280 sale entero con «1080p».
- El tramo de un directo sale exacto: un segmento de margen a cada lado y, con el archivo ya en disco, el corte busca
  después de leer (antes, el video empezaba hasta 2 s tarde y la verificación lo rechazaba).

#### Añadido (2026-11-19, tramos de transmisiones en vivo)

- `descargar` y `backends/video-downloader` recortan un tramo **de un directo** (YouTube y otros sitios HLS) mientras
  sigue en vivo: desde el comienzo (`1:02:00-1:05:30`), hacia atrás desde el vivo (`-16:30--14:08`) o por la hora del
  reloj (`@11:20-@11:22:35`). Se bajan solo los segmentos del tramo, uno tras otro y renovando la lista cuando YouTube
  responde 403 (`lib/hls_tramo.py`, `lib/clipper_hls.sh`); el clip se rotula con su hora real.
- El tramo va suelto tras el enlace: `main.sh <url> 1:20-2:30` (sin `--clip`); separadores `-`, `..` o ` a `.
- Los títulos de Facebook salen sin vistas ni reacciones («4.2K views · 387 reactions | … on Reels»).

#### Cambiado (2026-11-12, la escala de diseño de Qillqa)

- Tres títulos de 15 y 17 px a 16 y un peso 500 a 400, según `qillqa/frontend/src/diseno.ts`.

#### Añadido (2026-11-11, la rueda de soltar)

- **`fondo_imagen` («Poner fondo»)**: la imagen sobre un fondo de color o degradado diagonal, con margen, esquinas
  redondeadas, sombra y la proporción del lienzo (1:1, 4:5, 9:16, 16:9, 4:3, 3:2); los tamaños son porcentajes del lado
  menor, así que el mismo ajuste sirve para una captura y para una foto grande. Está en el menú de formatos de toda imagen.
- **`motor.medios.opciones_para(rutas)`**: lo que se ofrece para varios archivos juntos (lo común de `formatos_de`
  más unir y comparar PDF), con `junta` en cada opción (una salida con todos o una por archivo).
- **La pista de edición `vista` de un parámetro** (`Parametro(..., vista="caja")`, `base.VISTAS`): la interfaz que la
  conoce pone un editor a la vista (la rueda, el rectángulo de recorte sobre la imagen); las demás, el control de su tipo.

#### Añadido (2026-11-11, la rueda ampliada: KDE-Services, Metadata Cleaner y Video Downloader dentro del motor)

- **Archivos** (`raphi/motor/archivos.py`): `ver_metadatos` (todo lo que exiftool lee, por grupo, con «lo que te
  delata» aparte y lo que mat2 quitaría), `suma_verificacion` (MD5, SHA-1, SHA-256, SHA-512 o todas, y el `.sha256` al
  lado), `verificar_suma` (archivos de sha256sum o del estilo BSD) y `verificar_comprimido` (`7z t`).
- **Audio y vídeo** (`raphi/motor/multimedia.py`): `info_medio` (ffprobe: contenedor, duración, pistas, etiquetas),
  `extraer_subtitulos`, `incrustar_subtitulos` (como pista o quemados), `normalizar_audio` (loudnorm: podcast,
  plataformas, EBU R128), `rotar_video` (90°, 180°, 270°, espejo), `unir_medios` (sin recodificar si se puede),
  `portada_audio` (carátula de MP3, M4A o FLAC) y `dividir_medio` (partes de N minutos).
- **Imágenes**: `foto_documento` (pasaporte o visa 35×45 mm, visa de EE. UU. 2×2 pulgadas, carnés, a 300 ppp), ICO con
  todos sus tamaños en `convertir_imagen`, y medidas listas en `redimensionar_imagen` (iconos, VGA a 8K, Instagram,
  historias, enlaces).
- **`descargar`**: avance real de yt-dlp (porcentaje, velocidad, lo que falta, elemento n de N), cookies del navegador
  para lo privado o con sesión, solo el vídeo o la lista entera, qué elementos de la lista, subtítulos automáticos,
  carátula y SponsorBlock; `opciones_para_enlaces` (lo que la rueda ofrece para un enlace) y `utiles.correr_en_vivo`.
- **Valores actuales** (`Operacion.actuales`, `base.actuales`, `corredor.py actuales`): lo que un archivo ya tiene en
  los parámetros de una operación; «Editar metadatos» llega con el título y el autor del PDF.
- `formatos_de` y `opciones_para` ofrecen todo lo anterior (transcribir a SRT o TXT desde el audio y el vídeo; vídeo +
  SRT para incrustar; audios + una imagen para la carátula; varios audios o vídeos para unir).

#### Cambiado (2026-11-11)

- `quitar_metadatos_archivo`: con mat2 si está (más a fondo que exiftool; `--lightweight` a pedido), sobre una copia,
  y comprueba después cuántos campos quedan (antes y después, y cuáles). Los PDF siguen sin rasterizarse.
- `recortar_imagen`: el rectángulo (`caja`) manda sobre la proporción si se da (antes solo contaba con «libre»).
- `formatos_de`: las herramientas de un PDF en el orden de uso (comprimir, OCR, tachar, nota, marca de agua…) y con
  nota, marca de agua, metadatos y resaltar; las de una imagen, con «Poner fondo».

- **Nada de nubes de pastillas** (web, 2026-11-08, Edison; `../qillqa/docs/decisiones.md` §Nada de nubes de pastillas): las recetas de Herramientas son una lista con su descripción (`ListaCatalogo` de Tiqsi web).

#### Corregido (auditoría de las 62 operaciones, 2026-11-08)

- La CLI con Python 3.14: `raphi comprimir …`, `raphi ayuda comprimir` y `raphi accion comprimir` (los menús de
  Dolphin) reventaban por el «%» de «Ganancia mínima (%)» en la ayuda de argparse; la ayuda escapa el «%».
- `numerar` simulado reventaba («document closed»); `numerar`, `sello` y `nota` con una página que no existe
  decían «document closed» en vez de «El documento tiene N páginas».
- `tachar` no encontraba un celular escrito con espacios («987 654 321») ni un dato pegado a una coma: los patrones
  se buscan sobre el texto corrido de la página y cada hallazgo se localiza con `search_for`.
- `quitar_metadatos_archivo` fallaba con docx, xlsx, pptx, odt, ods y odp («exiftool: Can't write DOCX files»): se
  reescribe el ZIP con las propiedades vacías y sin la miniatura; un PDF va por `quitar_metadatos` (exiftool deja lo
  viejo recuperable dentro del PDF).
- `auditar_fechas_fotos` decía «solo lee» pero el backend dejaba `date_audit.csv` dentro de la carpeta auditada y
  la operación no mostraba nada (el backend escribe en stderr): el CSV sale como salida junto a la carpeta (o al
  destino) y el resumen se ve; `ordenar_fotos_por_fecha` muestra los renombrados.
- `reparar` y `pdfa` dejaban un PDF a medias cuando Ghostscript fallaba; ya no.
- `descifrar` simulado decía que descifraría aunque la clave fuera otra; comprueba la clave también al simular.
  `miniatura` simulada con una página inexistente ya avisa. `info` de un PDF cifrado decía «None páginas · PDF ?».
  `comparar_compresion` mostraba la ganancia con «+».
- Web: «Seguir con…» dejaba en la herramienta nueva los paneles de trabajos de la anterior.
- README: son 62 operaciones, no 48; `web/dist` reconstruido (estaba desfasado del 31 de octubre).

#### Añadido

- 2026-10-31: `descargar` (yt-dlp), `transcribir` (Whisper local), `ajustar_subtitulos`, `auditar_fechas_fotos` y
  `ordenar_fotos_por_fecha`, sobre los backends de medios llegados de scripts-linux con su historia.
- 2026-10-31: `convertir_audio` con `tasa` fija y las etiquetas del original; la CLI acepta carpetas (`-r`).

- El motor `raphi/motor/`: 48 operaciones en un solo registro (organizar, optimizar, convertir, editar, seguridad,
  información, medios y archivos), con simular, verificar la salida y el error por archivo en el núcleo.
- Lo nuevo frente a pdf-suite y docflow: comprimir hasta un tamaño, componer páginas de varios PDF, foliar
  expedientes (correlativo o de atrás hacia adelante), sello de recepción, ver firmas digitales, ¿necesita OCR?,
  PDF a HTML y a Word, imágenes (también HEIC) a PDF, conversión de imágenes, audio, video y subtítulos, archivos
  comprimidos y quitar metadatos de cualquier archivo; el menú «a qué se puede convertir» (`raphi formatos`).
- «Inventario de páginas» con el Excel de page-counter y la fuente «blogs del hub» (solo en el espacio de trabajo).
- Recetas (`raphi recetas`, `raphi receta`): cuatro de serie y las del usuario en `~/.config/raphi/recetas/`.
- La CLI `raphi <operación>` (`-n`, `-o`, `--json`; salida 0 · 1 · 2 · 130) y `raphi doctor`.
- 37 pruebas con un corpus generado en cada corrida y la prueba de fronteras del motor.
- La API `/api/raphi` (operaciones, formatos, archivos con miniaturas, trabajos, recetas), la cola de trabajos con
  avance, cancelación, reanudación y purga, la base propia (SQLite o PostgreSQL) y el módulo de Tiqsi (`MANIFIESTO`,
  «pdf.v1», «conversion.v1»); los modos `sola` y `escritorio` (servidor local con ficha de un solo uso).
- Lo avanzado (R7, `raphi/motor/pdf_avanzado.py`): tachar de verdad (términos, DNI, RUC, correos, celulares; se
  comprueba que no quede nada legible), resaltar, notas, estampar una firma o un sello en imagen, rellenar y listar
  formularios, aplanar, comparar dos PDF con un informe HTML, verificar firmas digitales con pyHanko (integridad,
  firmante, fecha y la cadena si hay raíces en `RAPHI_RAICES`), tablas a Excel y leer comprobantes (RUC, serie,
  número, fecha, total).
- La web (`web/`, `@qillqa/raphi`): Herramientas con buscador y «soltar y convertir», cada herramienta con su formulario
  generado de la ficha, simular y aplicar, «Seguir con…» para encadenar; la Mesa de trabajo (miniaturas de varios PDF,
  ordenar, girar, duplicar, página en blanco, deshacer); Trabajos, Recetas (con su editor) y Sistema.
- La pieza «raphi.Acciones» (`@qillqa/raphi/publico`): «Raphi ▸» junto a un archivo de otro módulo, con sus
  sugeridas, «Convertir a», las herramientas y «Guardar aquí» de vuelta por la API de ese módulo.
- Herramientas con otra cara: cada herramienta con su ícono y el tono de su categoría, qué acepta («PDF», «Dos o
  más PDF», «JPG, PNG y 5 más») y **soltarle un archivo encima la abre con él**; categorías con su resumen, filtros con
  su color (en el celular, una fila que se desliza), la zona para soltar en franja y las recetas con su título. El
  mismo ícono en la cabecera de cada herramienta y en Trabajos (`web/src/lib/identidad.ts`, `componentes/Icono.tsx`).
  En el tema oscuro, cada tono sube de luz para que su ícono se lea (`tonoDe`).
- Sistema muestra docflow: su versión, dónde está su configuración y su caché, que un administrador compacta o vacía
  (`POST /api/raphi/sistema/docflow/cache`); antes solo con `docflow cache` en la terminal.

## Raphi escritorio (GUI; antes DocFlow Studio)

### Sin publicar

#### Cambiado (2026-12-24, segunda ronda: menos texto)

- **La tarjeta del catálogo, con su nombre y una línea.** Antes llevaba dos líneas de descripción, lo que acepta y una
  etiqueta; ahora la primera frase, y lo demás en la pista al pasar el ratón. La etiqueta solo sale si falta algo en la
  máquina. Cada grupo, su nombre y cuántas.
- **Sin instrucciones ni repeticiones.** Los estados vacíos son una línea; la zona de soltar dice «Suelta archivos o
  carpetas» y, con una herramienta abierta, qué acepta; la cabecera de la herramienta, su nombre y su descripción; las
  cifras de la cola, solo en su filtro (ya no en su cabecera ni en la barra de estado); «Dónde dejar el resultado» es
  «Salida». Los diálogos de Herramientas y los Ajustes, en una o dos líneas.
- **La ayuda de cada opción está en la Ficha**, no bajo el campo; la de un campo de texto, si es corta, queda de
  marcador.
- **gui-comun 4.6 o posterior** (`install.sh` instala la `v4.6.0`): las medidas con nombre de `GuiComun.Diseno` y el
  entorno común de captura.

#### Añadido (2026-12-24, segunda ronda)

- **El ancho del panel de la cola se recuerda** entre sesiones.

#### Corregido (2026-12-24, segunda ronda)

- Los motivos de «Simular» y «Procesar» apagados hablaban de pestañas («Archivos», «Opciones») que ya no existen.

#### Cambiado (2026-12-24, modernización de Raphi Studio)

- **La cola está una sola vez.** Había dos listas del mismo modelo (el panel de la derecha y la vista Cola). Ahora la
  lista es solo el panel, acoplado: se pliega con F9 (o con el botón «Cola» de la barra, que dice cuánto hay
  pendiente), se ensancha por su borde y trae el filtro por grupo. La vista Cola (Ctrl+3) es el trabajo elegido —su
  resultado, sus salidas, su registro— con la lista siempre al lado. `PaginaCola.qml` pasa a ser `PaginaTrabajo.qml`.
  En una ventana angosta la cola ocupa el centro: primero la lista y, al elegir, el detalle con «Cola» para volver.
- **La salida del motor (F4) es un panel al pie**, no un diálogo que tapa el taller: se lee mientras se cambia una
  opción. F4 otra vez la cierra.
- **El estado vacío de la cola** son dos líneas, no un dibujo que ocupa el panel.
- Las tarjetas y la zona para soltar usan el radio de la base (antes, el doble).

#### Añadido (2026-12-24)

- **Favoritas y Recientes** en la portada del catálogo, antes de las 92: una herramienta se marca con Ctrl+D (la abierta
  o la que tiene el foco) o con la estrella de su tarjeta; «Recientes» son las seis últimas que se simularon o
  procesaron. Se recuerdan entre sesiones; «Ver › Olvidar las recientes» las vacía. Con un área o una búsqueda no
  aparecen.
- **El catálogo se recorre con las flechas.** La paleta es una sola parada del tabulador (antes, una por tarjeta: 92);
  dentro, flechas, Inicio, Fin, e Intro o Espacio para abrir. Desde la búsqueda, la flecha abajo pasa a la paleta e
  Intro abre la primera herramienta. Con Ctrl+3 el foco queda en la lista de la cola (flechas e Intro).
- Nombres accesibles donde faltaban (la zona de soltar de la ventana, las barras de avance, el botón de la cola con lo
  pendiente, la estrella de cada tarjeta); el foco del teclado se ve con un borde de dos píxeles.

#### Corregido (2026-12-24)

- **`install.sh` instalaba gui-comun 3.0.0** cuando no está el repo de al lado, y la ventana necesita la 4.4
  (`FondoSeleccion`): no cargaba. Instala la 4.5.1, y `escritorio/studio` declara su mínima (`GUI_COMUN_MINIMA`) y, con
  una anterior, dice cuál hay y cuál hace falta en vez de fallar al cargar el QML.
- **Las tarjetas del catálogo perdían el borde en un esquema oscuro** (mezclaba un 8 % del texto): usa el contraste de
  marco del tema, como las tarjetas de Kirigami.
- **Las secciones de la cola salían repetidas** («Hechos», «Con error», «Hechos»): los terminados se ordenan por
  sección y, dentro, por fecha; primero lo que tiene error.
- **`tests/run.sh` no corría con el Python del sistema** (no trae pytest): elige el primer intérprete que lo tenga
  (`RAPHI_PYTEST_PYTHON`, `python3`, el del `.venv`) y, desde un árbol de trabajo de git, encuentra el `.venv` y
  gui-comun junto a la copia principal.

#### Cambiado (2026-11-19, el acabado de la familia: gui-comun 4.2)

- **El catálogo**: cada herramienta con su icono de acción (`familias.ICONO_POR_ID`), monocromo sobre una pastilla del
  color de su familia (`familias.ROLES`, un rol de la paleta de gui-comun, igual en claro y en oscuro); tarjetas con
  estado al pasar el ratón y la descripción en dos líneas; «tarda» y lo que falta, etiquetas de su nivel.
- **Procesar**, la acción principal con el relleno del acento (`BotonPrincipal`), una sola vez: arriba, junto a Simular
  (se retiran del pie de las opciones). La sección «Dónde dejar el resultado», solo si la herramienta escribe.
- **La cola**: lo elegido teñido con su marca (en Lliphi Oscuro un trabajo hecho pintado de rojo parecía un error) y el
  estado como etiqueta de su nivel; sin el bloque «Nada en curso» cuando no hay nada; en una ventana angosta, solo en
  su vista.
- **El monitor**: Entrada · Resultado y las salidas del resultado en una sola fila de selectores (eran cuatro cabeceras
  apiladas); la cabecera de la herramienta con su pastilla y sus áreas como etiquetas.
- **La zona para soltar**: un pozo de borde punteado que se tiñe al arrastrar encima, cada entrada como una ficha con
  su X neutra, «Añadir archivos» con su propio icono.
- Las áreas del catálogo, los grupos de la cola y las pestañas del trabajo, selectores segmentados con su cifra; la
  ficha de la herramienta sin la × roja ni el título repetido.
- Concordancia: «1 trabajo: 1 hecho» (solo las cifras que no son cero), «2 correctos», «plan de 1 elemento».

#### Cambiado (2026-11-18, el taller: rediseño visual aprobado, decisión R14)

- **Arriba, la zona para soltar** archivos y carpetas con lo que ya entró (miniatura o icono, tipo, tamaño, quitar),
  añadir, «Solo las que sirven» y vaciar; elegir una entrada la muestra en el monitor. Las entradas salen de la barra
  del estudio y de la columna izquierda de la herramienta.
- **La paleta de herramientas por familia** (PDF, imágenes, audio y video, documentos, archivos, recetas) en lugar de
  la cuadrícula de tarjetas; las áreas, la búsqueda y «Solo las que sirven» siguen filtrando; con entradas, lo que no
  sirve para ellas queda tenue.
- **A la derecha, la cola** entera con su barra de avance (indeterminada si el motor no avisa), Detener, limpiar los
  terminados y el estado de cada trabajo en color de estado; un clic lo abre en la vista Cola. Se retira la fila del
  último trabajo al pie de la herramienta.
- Sin entradas, «Solo las que sirven» se apaga solo (dejaba la paleta vacía).
- Pruebas nuevas: la paleta del taller, la cola entera del panel, la barra en reposo, la composición de la ventana y
  ningún `Qt.rgba`/`lighter`/`darker` ni aviso flotante propio. Figuras de `docs/figuras/raphi-studio-*.png`
  regeneradas con la muestra.

#### Añadido (2026-11-11)

- **La rueda de soltar** (decisión R13; **desde el 2026-11-11 es Muyu**, repo `muyu`: lo de abajo vive allí y aquí queda el corredor como su API): un círculo que aparece bajo el puntero
  con lo soltado en el centro, el anillo interior «Convertir a» (los destinos de `formatos_de`, los más pedidos
  primero) y el exterior «Herramientas»; «Más» abre el resto en el mismo anillo (también pasando encima con un
  arrastre). Clic o soltar encima corre; clic derecho, o una herramienta que pide algo (un texto, una clave, un color),
  abre el panel de opciones generado de la ficha con la **vista previa en vivo** (la operación de verdad sobre una
  copia reducida en la caché: imágenes, y PDF en Editar, Seguridad y Organizar) o, con la pista `caja`, el **editor
  del recorte** sobre la imagen. El resultado queda en el centro: **se arrastra fuera** (a Dolphin, al escritorio, a
  otra aplicación) o **sigue** con los anillos ya rehechos para su tipo; Deshacer lo manda a la papelera y Volver
  regresa al archivo anterior. Varios archivos a la vez (lo común a todos, y lo que los junta). Teclado completo.
  Aparece desde el menú «Raphi ▸ Rueda de Raphi…» de **Dolphin y Krusader** (Krusader lee los menús de servicio de KDE),
  con el **atajo global Meta+Ctrl+R** en medio de un arrastre o, `--residente`, con una franja en el borde de la
  pantalla que la abre al llegar un arrastre. En Wayland es una capa de superposición de layer-shell (org.kde.layershell);
  sin él, una ventana sin marco a pantalla completa. Instancia única: las llamadas siguientes le pasan los archivos.
  `raphi rueda --instalar [--residente] [-n]` pone el acceso, el atajo y el inicio con la sesión (simula con `-n`).
- El corredor del motor (`escritorio/studio/corredor.py`) responde `rueda <archivos o enlaces…>`, `vista <trabajo.json>`
  (deja la salida misma: un PDF entero, una imagen, un texto) y `actuales <operación> <archivo>`.
- 2026-11-11, tras probarla en la sesión: la **vista previa** de un PDF es el visor de gui-comun (desplazar, zoom,
  miniaturas, seleccionar y copiar texto, buscar), una imagen se amplía y se arrastra, un texto se lee; «Ver el
  original» compara; si a la operación le falta algo, se ve el original con un aviso (no un recuadro vacío en rojo).
  El panel de opciones tiene tamaño acotado, los botones siempre a la vista, las opciones con desplazamiento y
  **Ampliar** (F11): casi toda la pantalla, con la vista a la izquierda. El **cerrar** de los paneles es el de las
  ventanas de la sesión: un punto rojo en el lado que dice la decoración de KWin (`ButtonsOnLeft`).
- **Enlaces**: soltados desde el navegador o pegados con Ctrl+V, abren la rueda de descargas (Mejor, 4K, 1080p, 720p,
  480p, MP3, M4A, Opus, FLAC; con subtítulos, sin patrocinios, solo este vídeo, un tramo, con tu sesión, todas las
  opciones), con el avance real; el resultado sigue en la rueda (transcribirlo, convertirlo, recortarlo).
- **Informes**: lo que dice una herramienta de información (metadatos, información de un PDF o un vídeo, sumas) se ve
  en un panel con buscador y «Copiar todo».
- **Okular**: la rueda vacía ofrece lo que Okular está mostrando; lo que trabaja en una página (sello, nota) llega con
  la página que se está leyendo; un PDF se abre en Okular con un botón. **LibreOffice**: la macro «Rueda de Raphi»
  (`raphi rueda --instalar`) manda el documento abierto a la rueda. **Correo** (xdg-email) y **copiar el archivo** al
  portapapeles, desde la tarjeta del resultado.
- Iconos propios para las herramientas más usadas en `familias.py` (también en el catálogo de Raphi Studio).

#### Cambiado

- 2026-11-02: **reingeniería** (`docs/reingenieria.md`, decisión R12): Raphi Studio deja la distribución de Dolphin por
  un estudio multimedia sobre `VentanaBase` de `gui-comun` 3.0 — catálogo de herramientas en cuadrícula por áreas
  (Documentos y PDF, Imágenes, Audio, Vídeo, Transcripción, Conversión, Procesamiento por lotes, Automatización y
  recetas) con búsqueda sin tildes y disponibilidad real; espacio de trabajo por herramienta con entradas, vista previa
  (imagen, PDF, audio y vídeo con QtMultimedia, texto) y opciones de la ficha; la cola como vista propia con repetir;
  Procesar con la confirmación de la base; el diálogo de archivos de KDE; abrir y mostrar en Dolphin de la base.
- 2026-11-02: Raphi Studio pasa a QML + Kirigami sobre `gui-comun` 2.7 (`docs/rediseno.md`): espacio de trabajo con la
  tabla de herramientas por familia o la de trabajos por estado, los archivos de entrada en una sola lista, las
  opciones generadas de la ficha con `PaginaFormulario`, el resultado con vista previa y el registro; F5 simula y
  Ctrl+Intro aplica tras confirmar; la ventana corre con el Python del sistema y el motor como proceso con el `.venv`
  (`escritorio/studio/corredor.py`); `escritorio/__main__.py` relanza al Python del sistema; pruebas `tests/run.sh`.
  Se retira la ventana de Widgets (`app.py`, `ventana.py`, `paginas.py`, `herramienta.py`, `formulario.py`,
  `motor_local.py`). Fuera: la bandeja del sistema (sigue en la ventana web).

#### Añadido

- 2026-10-31: **Raphi Studio** (`escritorio/studio/`), el escritorio nativo de la familia de los studios: barra lateral
  por familias, páginas armadas de las fichas del motor, paleta Ctrl+K, avisos, soltar archivos, carpetas vigiladas y
  menús de Dolphin. `raphi` lo abre; la ventana web, con `raphi --web` (decisiones R9).

#### Cambiado

- **La ventana es nueva** (`escritorio/`, R4): PySide6 con QtWebEngine que muestra la web de Raphi, servida en
  127.0.0.1 con una ficha de un solo uso; puente nativo (archivos del disco por su ruta, «Mostrar» en la carpeta,
  guardar donde se elija, carpetas vigiladas, menús de Dolphin), lo soltado desde Dolphin llega como ruta, bandeja
  del sistema con su zona para soltar y una sola instancia. `raphi` sin argumentos la abre; con argumentos es la CLI.
- `install.sh` crea el entorno con el Python del sistema (el de conda carga una libbrotli que rompe QtWebEngine) y
  rehace un `.venv` de conda.

#### Retirado

- `studio/`, la GUI nativa con sus seis páginas: las cubre la web (etiqueta `antes-retirar-studio-2026-10-27`).

#### Añadido

- `raphi accion <operación>`: la usan los menús de Dolphin; escribe junto al original y avisa al terminar.
- Soltar con teclas: **Shift** abre la Mesa de trabajo con los archivos y **Alt**, Herramientas con su menú «a qué se
  puede convertir»; sin tecla los toma la pantalla abierta y, si no tiene zona para soltar (Trabajos, Recetas,
  Sistema), se abren Herramientas en vez de perderlos. Herramientas acepta `?archivos=`.
- Soltar sobre una herramienta también en la ventana: la tarjeta bajo el puntero se resalta mientras se arrastra y, al
  soltar, abre esa herramienta con los archivos que acepta (o avisa que no los acepta).


- La aplicación se llama **Raphi** (ventana, lanzador `raphi`, entrada de escritorio `raphi.desktop`); el
  instalador retira el lanzador y la entrada de `docflow-studio`.
- Los ajustes pasan a `~/.config/achalma/raphi.conf` y el registro a `~/.local/state/raphi/`; los del nombre
  anterior se migran solos la primera vez.
- Licencia AGPL-3.0 (antes MIT) en todo el repositorio, docflow incluido.

#### Añadido

- `scripts/escanear.py`: la guarda pre-push del repositorio público, con el escáner de Tiqsi.

### [1.0.0] - 2026-07-13

#### Añadido

- Aplicación de escritorio PySide6 que orquesta docflow, pdf-suite y page-counter sin reescribirlos, por
  dominios: Conversión, PDF, Metadatos, Reportes, Vigilancia y Sistema.
- Explorador acoplable, consola en vivo con el comando exacto, panel de tareas cancelables, visor de
  logs y ajustes persistentes.
- `install.sh` (entorno `.venv`, lanzador `docflow-studio` y entrada de escritorio) y `run.sh`.
- Toda operación PDF pasa por pdf-suite; de docflow solo se usa PDF/A.

## docflow

### Sin publicar

#### Cambiado

- El frontmatter que escribe `to-md` usa las claves en español del ecosistema (`tipo: original`,
  `titulo`, `origen`, `convertidor`, `convertido`…) en lugar de `source`, `converter` y `converted`
  (2026-09-15).
- Markdown y LaTeX → PDF con **LuaLaTeX**, el motor del ecosistema (antes XeLaTeX); `doctor` y el instalador
  piden `texlive-luatex` (2026-10-27).

#### Corregido

- El CI (ShellCheck y Bats en Ubuntu y Arch) vuelve a dispararse: sus rutas apuntaban a una carpeta que
  ya no existía (2026-09-20).
- `index` informaba «índice generado» y salía con 0 aunque el script de Python fallara; ahora sale con 1.
- El CI pasa de nuevo: ShellCheck ya no avisa de las variables que comparten los archivos de `lib/` (se
  declara en cada uno por qué), la prueba de `to-md` busca `titulo:` y no `title:`, y en Arch el paquete se
  llama `bats` (2026-10-27).

### [3.0.0] - 2026-07-10

Reescritura completa: de suite de scripts (`script_doc_suite`, v2) a herramienta CLI.

#### Añadido

- Arquitectura por motores (Markdown, PDF, ODF, Office, Media, Metadata, OCR, Validation, Reporting,
  Watch) sobre un registro de formatos: añadir un formato o un comando no toca el núcleo.
- Parsers OOXML propios para pptx (notas del presentador, tablas, imágenes, orden real de las
  diapositivas) y xlsx (todas las hojas, fechas y números con formato), que pandoc no lee.
- Operaciones PDF: unir, dividir, rotar, extraer, comprimir, PDF/A, cifrar y descifrar (AES-256), marca
  de agua, OCR e información.
- Caché SHA-256 para pasadas incrementales sobre colecciones grandes; `--resume`.
- Verificación posterior a la conversión como requisito para tocar originales; detección de documentos
  protegidos con estado propio.
- Reportes HTML, CSV, JSON y Markdown con estadísticas por formato; salida `--json` y modo `--quiet`.
- Frontmatter YAML con los metadatos reales del documento.
- Conversión, redimensionado y optimización de imágenes.
- Configuración TOML, códigos de salida documentados, hooks antes y después, barra de progreso,
  autocompletado bash y fish, pruebas Bats e instalador para varias distribuciones.

#### Corregido

- pptx → Markdown funciona (v2 intentaba pandoc sobre odp, que no tiene lector).
- LibreOffice en paralelo ya no corrompe el perfil de usuario (perfil aislado por invocación) ni puede
  colgar el lote (tiempo límite).
- Un fallo de conversión ya no deja salidas parciales que bloqueen el reintento.
- soffice devolviendo 0 sin convertir (documentos protegidos) ya no cuenta como éxito.

### [2.0.0] - 2026-06-22

- `script_doc_suite`: los scripts de conversión se consolidan en una suite modular (`to-odf`, `to-pdf`,
  `to-md`).

### [1.0.0] - 2026-06-18

- `convert_ms_to_odf.sh`: un script único MS Office → ODF.

## pdf-suite

### Retirado - 2026-10-27

- La herramienta se retira (R8 de Raphi): todo lo que hacía está en el motor de Raphi (`raphi lista`); etiqueta
  `antes-retirar-backends-2026-10-27`.

### [3.0.0] - 2026-06

Une tres scripts previos: `compress_pdf.sh` 2.0 (hoy `lib/compress.sh`),
`arch_pdf_metadata_commands.sh` (hoy `lib/metadata.sh`) y `test_compression.sh` (hoy la operación `test`).

#### Añadido

- Arquitectura modular en `lib/`; operaciones merge, split, extract, rotate, reorder, delete, convert,
  ocr, protect, watermark, repair, validate y optimize.
- Menú interactivo, `--dry-run` global, registro con niveles e instalador para apt y pacman.

#### Corregido

- Los errores de Ghostscript y ocrmypdf ya no se descartan (`2>/dev/null` silenciaba la causa).
- Las estadísticas del lote ya no se pierden en subshells.
- `qpdf --show-object`, que no existe, sustituido por opciones reales.
- Metadatos: se distinguen DocInfo y XMP (`mutool show trailer/Info` no leía XMP).
- Los bucles sobre `find` usan `IFS= read -r` y admiten nombres con espacios.

### [2.0.0] - 2026-01

#### Corregido

- La compresión reduce el tamaño (en 1.0.0 lo aumentaba); modo recursivo, estadísticas y umbral
  configurable.

### [1.0.0] - 2026-01

- Primera versión: compresión y metadatos.

## page-counter

### Retirado - 2026-10-27

- La herramienta se retira (R8 de Raphi): todo lo que hacía está en el motor de Raphi (`raphi lista`); etiqueta
  `antes-retirar-backends-2026-10-27`.

### Sin publicar

#### Cambiado

- Los blogs se localizan en `04 index/_pubs/pub_*` (submódulos del hub) y las secciones `blog` y
  `teching` en el `_site/` del hub (`DIR_HUB`, `SUBDIR_PUBS` en `config.py`) (2026-09-06).

### [2.0.0] - 2026-07-13

#### Cambiado

- Arquitectura `main.py` + `config.py` + `lib/`; lectura con `pypdf` (PyPDF2 queda como alternativa);
  `--verbose` y `--version`.

#### Corregido

- La ruta base apuntaba a una carpeta que ya no existía: la herramienta no funcionaba.
- La causa de un PDF ilegible ya no se descarta: `--verbose` la muestra.
- Códigos de salida: 0 éxito, 1 error (incluye PDF ilegibles), 2 uso, 3 ruta o blog no encontrados,
  5 dependencia ausente (antes terminaba siempre en 0).
- Un nombre de blog desconocido aborta con error y sugiere `--listar` (antes se ignoraba en silencio).
- Los PDF de 0 páginas (`VACÍO`) ya no cuentan como éxito en el resumen.
- `--listar` y `--help` funcionan sin la biblioteca PDF instalada (importación diferida).
- Un fallo al guardar el Excel (sin permisos, archivo abierto) da un mensaje claro y salida 1.
