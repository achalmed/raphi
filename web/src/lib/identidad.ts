/**
 * La identidad de cada herramienta, sin React (se prueba con `npm run web:pruebas`): el color de su categoría, lo que
 * dice cada categoría y qué archivos acepta una herramienta, dicho para quien la va a usar. El marco es del anfitrión
 * (neutro); el color vive solo en el ícono de cada herramienta y en lo que pasa al tocarla o al soltarle un archivo.
 */

/** Un tono por categoría: se distinguen de un vistazo y se leen sobre fondo claro y oscuro. */
export const COLOR_CATEGORIA: Record<string, string> = {
  Organizar: '#2F6FDB',
  Optimizar: '#12968A',
  Convertir: '#7552D9',
  Editar: '#D27A1F',
  Seguridad: '#C23D5C',
  'Información': '#56708F',
  Medios: '#C9468F',
  Archivos: '#6E8B2A',
}

export const RESUMEN_CATEGORIA: Record<string, string> = {
  Organizar: 'Juntar, partir y ordenar páginas',
  Optimizar: 'Peso, estructura y conservación',
  Convertir: 'De un formato a otro',
  Editar: 'Marcar, numerar, sellar y anotar',
  Seguridad: 'Claves, firmas y lo que no debe salir',
  'Información': 'Lo que un archivo tiene dentro',
  Medios: 'Fotos, audio, video y subtítulos',
  Archivos: 'Comprimir y extraer carpetas',
}

export const colorDe = (categoria: string): string => COLOR_CATEGORIA[categoria] ?? '#56708F'

/** Un color con transparencia (`#rrggbb` + alfa de 0 a 1), para el fondo del ícono y lo resaltado. */
export function tinte(hex: string, alfa: number): string {
  const a = Math.round(Math.min(1, Math.max(0, alfa)) * 255).toString(16).padStart(2, '0')
  return `${hex}${a}`
}

/** Un tono mezclado con blanco (`cuanto` de 0 a 1): sobre el fondo oscuro, el mismo tono subido de luz para que se lea. */
export function aclarar(hex: string, cuanto: number): string {
  const c = [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16))
  return `#${c.map((v) => Math.round(v + (255 - v) * cuanto).toString(16).padStart(2, '0')).join('')}`.toUpperCase()
}

/** El tono de una categoría según el modo del anfitrión: en oscuro, más claro. */
export const tonoDe = (categoria: string, oscuro: boolean): string => (oscuro ? aclarar(colorDe(categoria), 0.38) : colorDe(categoria))

/** Dos extensiones del mismo formato se dicen con un solo nombre. */
const MISMO: Record<string, string> = { JPEG: 'JPG', HTM: 'HTML', TIF: 'TIFF', HEIF: 'HEIC' }

interface ConEntrada {
  entrada: string
  extensiones: string[]
  minimo_entradas: number
}

/** Qué acepta una herramienta, en pocas palabras: «PDF», «Dos o más PDF», «JPG, PNG, HEIC…», «Cualquier archivo». */
export function acepta(op: ConEntrada): string {
  if (op.entrada === 'ninguna') return 'Sin archivo: trabaja con una fuente'
  if (!op.extensiones.length) return 'Cualquier archivo'
  const formatos = [...new Set(op.extensiones.map((e) => { const f = e.replace(/^\./, '').toUpperCase(); return MISMO[f] ?? f }))]
  if (formatos.length === 1) return op.minimo_entradas >= 2 ? `Dos o más ${formatos[0]}` : formatos[0]
  return formatos.length <= 4 ? formatos.join(', ') : `${formatos.slice(0, 3).join(', ')} y ${formatos.length - 3} más`
}

// --- El aire de los sitios de herramientas en línea (2026-12-19) ----------------------------------------------------
// Cada herramienta pertenece a una familia visual, por lo que recibe: los PDF van en rojo, las imágenes en azul, el
// audio y el video en violeta y los demás archivos en verde. Ese tono pinta el botón grande de elegir archivos, el de
// procesar y lo que se resalta al soltar; el ícono conserva el de su categoría.

export type Familia = 'pdf' | 'imagen' | 'medio' | 'archivo'

export const ACENTO: Record<Familia, string> = { pdf: '#E5322D', imagen: '#2F7BF5', medio: '#8A4FD8', archivo: '#3E8E41' }

const EXT_IMAGEN = new Set(['.jpg', '.jpeg', '.png', '.webp', '.heic', '.heif', '.avif', '.tif', '.tiff', '.bmp', '.gif', '.svg'])
const EXT_MEDIO = new Set(['.mp3', '.m4a', '.aac', '.flac', '.opus', '.ogg', '.wav', '.mp4', '.mov', '.mkv', '.webm', '.avi', '.m4v', '.srt', '.vtt'])

interface ConFamilia extends ConEntrada {
  id: string
  categoria: string
}

/** La familia visual de una herramienta: por lo que recibe (y, sin archivos, por lo que entrega). */
export function familiaDe(op: ConFamilia): Familia {
  const ext = op.extensiones.map((e) => e.toLowerCase())
  if (op.entrada === 'pdf' || op.entrada === 'pdfs' || op.entrada === 'documentos' || (ext.length && ext.every((e) => e === '.pdf'))) return 'pdf'
  if (op.entrada === 'imagenes' || (ext.length && ext.every((e) => EXT_IMAGEN.has(e)))) return 'imagen'
  if (ext.length && ext.every((e) => EXT_MEDIO.has(e) || EXT_IMAGEN.has(e))) return 'medio'
  if (op.entrada === 'ninguna') return op.id.includes('imagen') ? 'imagen' : op.categoria === 'Medios' ? 'medio' : 'pdf'
  return op.categoria === 'Medios' ? 'medio' : op.categoria === 'Archivos' ? 'archivo' : 'pdf'
}

export const acentoDe = (op: ConFamilia): string => ACENTO[familiaDe(op)]

/** El texto del botón grande de la portada de una herramienta: «Seleccionar archivos PDF», «Seleccionar imagen»…
 *  `multiple`: si la página deja elegir varios (sin él, se deduce de lo que recibe). */
export function textoSeleccionar(op: ConFamilia, multiple?: boolean): string {
  const varios = multiple ?? (op.minimo_entradas !== 1 || op.entrada !== 'pdf')
  const familia = familiaDe(op)
  if (op.entrada === 'archivos' && !op.extensiones.length) return varios ? 'Seleccionar archivos' : 'Seleccionar archivo'
  if (familia === 'pdf') return op.extensiones.every((e) => e === '.pdf') ? (varios ? 'Seleccionar archivos PDF' : 'Seleccionar archivo PDF')
                                                                          : 'Seleccionar documentos'
  if (familia === 'imagen') return varios ? 'Seleccionar imágenes' : 'Seleccionar imagen'
  return varios ? 'Seleccionar archivos' : 'Seleccionar archivo'
}

/** Las herramientas que llegaron con el aire nuevo: llevan la etiqueta «¡Nuevo!» en su tarjeta. */
export const NUEVAS = new Set(['girar_imagen', 'editar_foto', 'marca_agua_imagen', 'crear_meme', 'gif_animado', 'ampliar_imagen',
  'quitar_fondo', 'pixelar', 'recortar_pdf', 'pdf_a_powerpoint', 'html_a_pdf', 'html_a_imagen'])
