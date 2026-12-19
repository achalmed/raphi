/**
 * Elegir archivos con el aire de los sitios de herramientas en línea (2026-12-19): un botón grande del tono de la
 * herramienta, toda la pantalla como zona para soltar y los archivos elegidos en tarjetas con su miniatura, que se
 * quitan o se mueven (el orden es el del resultado en «Unir» o «Crear GIF»). En el escritorio, además, «del disco» y
 * lo soltado sobre la ventana, que llega como ruta. `ElegirArchivos` (Archivos.tsx) sigue para las demás pantallas.
 */
import { useCallback, useEffect, useRef, useState, type ReactNode } from 'react'
import Badge from '@mui/material/Badge'
import Box from '@mui/material/Box'
import Button from '@mui/material/Button'
import IconButton from '@mui/material/IconButton'
import Stack from '@mui/material/Stack'
import Tooltip from '@mui/material/Tooltip'
import Typography from '@mui/material/Typography'
import AddIcon from '@mui/icons-material/Add'
import ChevronLeftIcon from '@mui/icons-material/ChevronLeft'
import ChevronRightIcon from '@mui/icons-material/ChevronRight'
import CloseIcon from '@mui/icons-material/Close'
import FolderOpenOutlinedIcon from '@mui/icons-material/FolderOpenOutlined'
import { locales, subir, tamano, urlContenido, type Archivo } from '../lib/api'
import { EVENTO_RUTAS, hayEscritorio, puente } from '../lib/escritorio'
import { tinte } from '../lib/identidad'
import Miniatura, { urlLocal } from './Miniatura'

export interface Subida {
  /** Abre el diálogo del sistema para elegir archivos del equipo. */
  elegir: () => void
  /** En el escritorio: elegir del disco, sin copiar. */
  delDisco: () => void
  /** Lo soltado en el navegador (se sube). */
  soltar: (f: File[]) => void
  subiendo: boolean
  error: string
  /** El `<input type=file>` escondido: va en la página una vez. */
  entrada: ReactNode
}

const extension = (nombre: string) => nombre.toLowerCase().slice(nombre.lastIndexOf('.'))

/** La lógica de subir: valida extensiones, sube lo del navegador, toma las rutas del escritorio y oye lo soltado sobre la
 *  ventana mientras `activa`. Los nuevos se añaden a `archivos` (o lo reemplazan, si no es `multiple`). */
export function useSubida({ archivos, alCambiar, extensiones = [], multiple = true, activa = true }: {
  archivos: Archivo[]
  alCambiar: (a: Archivo[]) => void
  extensiones?: string[]
  multiple?: boolean
  activa?: boolean
}): Subida {
  const ref = useRef<HTMLInputElement>(null)
  const [subiendo, setSubiendo] = useState(false)
  const [error, setError] = useState('')
  const sirve = useCallback((n: string) => !extensiones.length || extensiones.includes(extension(n)), [extensiones])
  const agregar = useCallback((nuevos: Archivo[]) => alCambiar(multiple ? [...archivos, ...nuevos] : nuevos.slice(0, 1)),
    [archivos, alCambiar, multiple])

  const soltar = async (lista: File[]) => {
    const validos = lista.filter((f) => sirve(f.name))
    setError(validos.length < lista.length
      ? `Se dejaron fuera ${lista.length - validos.length}: esta herramienta acepta ${extensiones.map((e) => e.slice(1).toUpperCase()).join(', ')}.` : '')
    if (!validos.length) return
    setSubiendo(true)
    try { agregar(await subir(multiple ? validos : validos.slice(0, 1))) } catch (e) { setError((e as Error).message) } finally { setSubiendo(false) }
  }
  const desdeRutas = useCallback(async (rutas: string[]) => {
    const validas = rutas.filter(sirve)
    if (!validas.length) return
    try { agregar(await locales(validas)) } catch (e) { setError((e as Error).message) }
  }, [agregar, sirve])

  useEffect(() => {
    if (!activa || !hayEscritorio()) return
    // preventDefault: le dice al escritorio que esta pantalla los tomó (si nadie lo hace, abre Herramientas).
    const oir = (e: Event) => { e.preventDefault(); desdeRutas((e as CustomEvent<string[]>).detail) }
    window.addEventListener(EVENTO_RUTAS, oir)
    return () => window.removeEventListener(EVENTO_RUTAS, oir)
  }, [activa, desdeRutas])

  return {
    elegir: () => ref.current?.click(),
    delDisco: async () => {
      const rutas = await puente()?.elegirArchivos(extensiones.map((e) => `*${e}`).join(' '))
      if (rutas?.length) desdeRutas(rutas)
    },
    soltar, subiendo, error,
    entrada: <input ref={ref} type="file" hidden multiple={multiple} accept={extensiones.join(',') || undefined}
      onChange={(e) => { soltar(Array.from(e.target.files ?? [])); e.target.value = '' }} />,
  }
}

/** Toda un área como zona para soltar: mientras se arrastra encima, un velo del tono de la herramienta lo dice. */
export function AreaSoltar({ subida, acento, activa = true, children, sx }: {
  subida: Subida; acento: string; activa?: boolean; children: ReactNode; sx?: object
}) {
  const [encima, setEncima] = useState(0)
  return (
    <Box
      onDragEnter={(e) => { if (activa && e.dataTransfer.types.includes('Files')) setEncima((n) => n + 1) }}
      onDragLeave={() => setEncima((n) => Math.max(0, n - 1))}
      onDragOver={(e) => { if (activa) e.preventDefault() }}
      onDrop={(e) => {
        if (!activa) return
        e.preventDefault()
        setEncima(0)
        const f = Array.from(e.dataTransfer.files)
        if (f.length) subida.soltar(f)
      }}
      sx={{ position: 'relative', ...sx }}>
      {children}
      {encima > 0 && (
        <Box sx={{ position: 'absolute', inset: 8, zIndex: 5, borderRadius: '18px', border: `3px dashed ${acento}`, bgcolor: tinte(acento, 0.08),
                   display: 'grid', placeItems: 'center', pointerEvents: 'none' }}>
          <Typography sx={{ fontWeight: 700, fontSize: 24, color: acento }}>Suelte los archivos aquí</Typography>
        </Box>
      )}
    </Box>
  )
}

/** El botón grande de la portada de una herramienta, con los de nube de los sitios en línea cambiados por «del disco». */
export function BotonGrande({ subida, acento, texto, multiple }: { subida: Subida; acento: string; texto: string; multiple: boolean }) {
  return (
    <Stack alignItems="center" spacing={1.25}>
      <Stack direction="row" alignItems="center" spacing={1.5}>
        <Button onClick={subida.elegir} disabled={subida.subiendo} disableElevation
          sx={{ bgcolor: acento, color: '#fff', textTransform: 'none', fontWeight: 600, fontSize: { xs: 18, sm: 22 }, minHeight: { xs: 64, sm: 80 },
                px: { xs: 4, sm: 6 }, borderRadius: '12px', boxShadow: `0 6px 18px ${tinte(acento, 0.35)}`,
                '&:hover': { bgcolor: acento, filter: 'brightness(0.93)', boxShadow: `0 8px 22px ${tinte(acento, 0.45)}` },
                '&.Mui-disabled': { bgcolor: tinte(acento, 0.5), color: '#fff' } }}>
          {subida.subiendo ? 'Subiendo…' : texto}
        </Button>
        {hayEscritorio() && (
          <Tooltip title="Elegir del disco, sin copiar">
            <IconButton onClick={subida.delDisco} sx={{ bgcolor: acento, color: '#fff', width: 40, height: 40, '&:hover': { bgcolor: acento, filter: 'brightness(0.93)' } }}>
              <FolderOpenOutlinedIcon fontSize="small" />
            </IconButton>
          </Tooltip>
        )}
      </Stack>
      <Typography variant="body2" color="text.secondary">o arrastre y suelte {multiple ? 'los archivos' : 'el archivo'} aquí</Typography>
      {subida.error && <Typography variant="body2" color="error">{subida.error}</Typography>}
    </Stack>
  )
}

/** La vista previa de un archivo: la primera página de un PDF, la imagen misma o su extensión en grande. */
function Vista({ archivo, acento }: { archivo: Archivo; acento: string }) {
  const ext = extension(archivo.nombre)
  const [src, setSrc] = useState<string | null>(null)
  const imagen = ['.jpg', '.jpeg', '.png', '.webp', '.gif', '.bmp', '.avif'].includes(ext)
  useEffect(() => {
    if (!imagen) return
    let vivo = true
    urlLocal(urlContenido(archivo.id)).then((u) => vivo && setSrc(u)).catch(() => undefined)
    return () => { vivo = false }
  }, [archivo.id, imagen])
  if (ext === '.pdf') return <Miniatura archivo={archivo.id} pagina={1} ancho={130} alto={170} />
  if (imagen && src) return <Box component="img" src={src} alt="" sx={{ maxWidth: 140, maxHeight: 170, objectFit: 'contain', boxShadow: 1, borderRadius: 0.5 }} />
  return (
    <Box sx={{ width: 110, height: 140, borderRadius: '8px', bgcolor: tinte(acento, 0.1), display: 'grid', placeItems: 'center', color: acento,
               fontWeight: 800, fontSize: 20, letterSpacing: 0.5 }}>
      {ext.slice(1).toUpperCase() || 'ARCHIVO'}
    </Box>
  )
}

/** Los archivos elegidos, en tarjetas sobre el gris de la mesa, con el botón redondo de añadir más. */
export function RejillaArchivos({ archivos, alCambiar, subida, acento, ordenable, multiple }: {
  archivos: Archivo[]; alCambiar: (a: Archivo[]) => void; subida: Subida; acento: string; ordenable: boolean; multiple: boolean
}) {
  const mover = (i: number, d: number) => {
    const j = i + d
    if (j < 0 || j >= archivos.length) return
    const copia = [...archivos]
    ;[copia[i], copia[j]] = [copia[j], copia[i]]
    alCambiar(copia)
  }
  return (
    <Box sx={{ position: 'relative' }}>
      {multiple && (
        <Box sx={{ position: 'absolute', top: -8, right: 0, zIndex: 2 }}>
          <Tooltip title="Añadir más archivos" placement="left">
            <Badge badgeContent={archivos.length} color="default" overlap="circular"
              sx={{ '& .MuiBadge-badge': { bgcolor: '#33333b', color: '#fff', fontWeight: 700 } }}>
              <IconButton onClick={subida.elegir} aria-label="Añadir más archivos"
                sx={{ bgcolor: acento, color: '#fff', width: 52, height: 52, boxShadow: `0 4px 12px ${tinte(acento, 0.4)}`,
                      '&:hover': { bgcolor: acento, filter: 'brightness(0.93)' } }}>
                <AddIcon sx={{ fontSize: 30 }} />
              </IconButton>
            </Badge>
          </Tooltip>
        </Box>
      )}
      <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 2.5, justifyContent: 'center', pt: multiple ? 6 : 0 }}>
        {archivos.map((a, i) => (
          <Box key={`${a.id}-${i}`}
            sx={{ position: 'relative', width: 190, p: 1.5, pt: 2, borderRadius: '12px', bgcolor: 'background.paper',
                  boxShadow: '0 1px 4px rgba(0,0,0,.08)', textAlign: 'center', transition: 'box-shadow .15s ease',
                  '&:hover': { boxShadow: '0 6px 20px rgba(0,0,0,.12)' }, '&:hover .raphi-acciones': { opacity: 1 } }}>
            <Stack className="raphi-acciones" direction="row" spacing={0.5}
              sx={{ position: 'absolute', top: 6, right: 6, opacity: { xs: 1, md: 0 }, transition: 'opacity .15s ease', zIndex: 1 }}>
              {ordenable && archivos.length > 1 && (
                <>
                  <IconButton size="small" aria-label="Mover antes" disabled={i === 0} onClick={() => mover(i, -1)} sx={{ bgcolor: 'background.paper', boxShadow: 1 }}>
                    <ChevronLeftIcon fontSize="small" />
                  </IconButton>
                  <IconButton size="small" aria-label="Mover después" disabled={i === archivos.length - 1} onClick={() => mover(i, 1)} sx={{ bgcolor: 'background.paper', boxShadow: 1 }}>
                    <ChevronRightIcon fontSize="small" />
                  </IconButton>
                </>
              )}
              <IconButton size="small" aria-label="Quitar" onClick={() => alCambiar(archivos.filter((_, j) => j !== i))}
                sx={{ bgcolor: acento, color: '#fff', '&:hover': { bgcolor: acento, filter: 'brightness(0.9)' } }}>
                <CloseIcon fontSize="small" />
              </IconButton>
            </Stack>
            <Box sx={{ height: 180, display: 'grid', placeItems: 'center' }}><Vista archivo={a} acento={acento} /></Box>
            <Typography noWrap title={a.ruta ?? a.nombre} sx={{ mt: 1, fontSize: 13, fontWeight: 600 }}>{a.nombre}</Typography>
            <Typography variant="caption" color="text.secondary">
              {tamano(a.bytes)}{a.paginas ? ` · ${a.paginas} pág.` : ''}{a.local ? ' · en el disco' : ''}
            </Typography>
          </Box>
        ))}
      </Box>
      {subida.error && <Typography variant="body2" color="error" sx={{ mt: 2, textAlign: 'center' }}>{subida.error}</Typography>}
    </Box>
  )
}
