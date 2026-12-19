/**
 * La portada de Raphi, con el aire de los sitios de herramientas en línea (2026-12-19): el título grande, las categorías
 * en píldoras, un buscador y todas las herramientas en tarjetas grandes (ícono, nombre y qué hace). Al final, soltar
 * cualquier archivo para ver a qué se convierte (el menú de Tangerine). Lo que no se puede usar en esta máquina se ve,
 * con lo que le falta, en vez de esconderse.
 */
import { useEffect, useMemo, useState } from 'react'
import { useNavigate, useSearchParams } from 'react-router'
import Alert from '@mui/material/Alert'
import Box from '@mui/material/Box'
import ButtonBase from '@mui/material/ButtonBase'
import InputAdornment from '@mui/material/InputAdornment'
import Stack from '@mui/material/Stack'
import TextField from '@mui/material/TextField'
import Typography from '@mui/material/Typography'
import MenuBookOutlinedIcon from '@mui/icons-material/MenuBookOutlined'
import SearchIcon from '@mui/icons-material/Search'
import { Marco, PALETA, VacioFicha, api, modo } from '@qillqa/tiqsi'
import ElegirArchivos from '../componentes/Archivos'
import MenuFormatos from '../componentes/MenuFormatos'
import PanelTrabajo from '../componentes/PanelTrabajo'
import IconoOperacion from '../componentes/Icono'
import { NUEVAS, RESUMEN_CATEGORIA, acentoDe, acepta, tinte } from '../lib/identidad'
import { OPCIONES } from '../modulo'
import { BASE, cargarCatalogo, subir, type Archivo, type Catalogo, type Operacion, type Trabajo } from '../lib/api'
import { buscar } from '../lib/buscar'

const RECETAS = 'Recetas'

/** El estilo de una tarjeta del catálogo (herramienta o receta): blanca, borde fino, se levanta al pasar encima. */
const tarjeta = (acento: string, encima = false) => ({
  position: 'relative', display: 'flex', flexDirection: 'column', alignItems: 'flex-start', textAlign: 'left', gap: 1.5,
  p: { xs: 2.25, sm: 3 }, minHeight: { xs: 0, sm: 210 }, height: '100%', width: '100%', borderRadius: '14px',
  border: '1px solid', borderColor: encima ? acento : 'divider', bgcolor: encima ? tinte(acento, 0.06) : (PALETA.superficie ?? 'background.paper'),
  transition: 'border-color .15s ease, box-shadow .15s ease, transform .15s ease, background-color .15s ease',
  '&:hover': { borderColor: tinte(acento, 0.55), boxShadow: '0 10px 28px rgba(20, 20, 40, .08)', transform: 'translateY(-2px)' },
  '&:hover .raphi-icono': { transform: 'scale(1.06)' },
  '&[data-raphi-encima]': { borderColor: acento, bgcolor: tinte(acento, 0.06) },
  '&.Mui-focusVisible': { outline: `2px solid ${acento}`, outlineOffset: 2 },
  '@media (prefers-reduced-motion: reduce)': { transform: 'none !important', '&:hover .raphi-icono': { transform: 'none' } },
})

/**
 * Una herramienta: su ícono con el tono de su categoría, qué hace y qué acepta. Tocarla abre su formulario; soltarle un
 * archivo encima lo sube y la abre con él ya puesto (en el escritorio, lo soltado sobre la ventana lo atiende el puente).
 */
export function Tarjeta({ op, alPulsar, alSoltar }: { op: Operacion; alPulsar: () => void; alSoltar?: (f: File[]) => void }) {
  const ruta = op.id === 'componer' ? '/raphi/mesa' : `/raphi/h/${op.id}`
  const falta = op.faltan.length > 0
  const acento = acentoDe(op)
  const [encima, setEncima] = useState(false)
  const recibe = !falta && Boolean(alSoltar)
  return (
    // data-raphi-*: lo que la ventana del escritorio lee para saber qué herramienta quedó bajo lo soltado (y para resaltarla
    // mientras se arrastra: data-raphi-encima, que la ventana pone y quita).
    <ButtonBase onClick={alPulsar} disabled={falta} focusRipple
      {...(recibe ? { 'data-raphi-ruta': ruta, 'data-raphi-ext': op.extensiones.join(','), 'data-raphi-titulo': op.titulo } : {})}
      onDragOver={(e) => { if (recibe && e.dataTransfer.types.includes('Files')) { e.preventDefault(); setEncima(true) } }}
      onDragLeave={() => setEncima(false)}
      onDrop={(e) => { if (!recibe) return; e.preventDefault(); setEncima(false); const f = Array.from(e.dataTransfer.files); if (f.length) alSoltar!(f) }}
      sx={{ ...tarjeta(acento, encima), opacity: falta ? 0.55 : 1 }}>
      {NUEVAS.has(op.id) && !falta && (
        <Box component="span" sx={{ position: 'absolute', top: 12, right: 12, px: 1, py: 0.25, borderRadius: '6px', fontSize: 12, fontWeight: 700,
                                    bgcolor: tinte(acento, 0.12), color: acento }}>¡Nuevo!</Box>
      )}
      <IconoOperacion id={op.id} categoria={op.categoria} tamano={48} />
      <Typography component="h3" sx={{ fontWeight: 700, fontSize: { xs: 18, sm: 20 }, lineHeight: 1.25 }}>{op.titulo}</Typography>
      <Typography variant="body2" color="text.secondary"
        sx={{ lineHeight: 1.5, display: '-webkit-box', WebkitLineClamp: 3, WebkitBoxOrient: 'vertical', overflow: 'hidden', flex: 1 }}>
        {op.descripcion}
      </Typography>
      <Typography variant="caption" component="div" sx={{ color: falta ? 'warning.main' : encima ? acento : (PALETA.textoTenue ?? 'text.secondary'), fontWeight: encima ? 700 : 500 }}>
        {falta ? `Falta ${op.faltan.map((f) => f.replace('py:', '')).join(', ')}` : encima ? 'Suéltelo para abrirla con este archivo' : acepta(op)}
      </Typography>
    </ButtonBase>
  )
}

/** Una receta en la misma cuadrícula: varios pasos de una vez. */
function TarjetaReceta({ nombre, descripcion, alPulsar }: { nombre: string; descripcion: string; alPulsar: () => void }) {
  const acento = '#33333B'
  return (
    <ButtonBase onClick={alPulsar} focusRipple sx={tarjeta(acento)}>
      <Box className="raphi-icono" aria-hidden sx={{ width: 48, height: 48, borderRadius: '14px', display: 'grid', placeItems: 'center',
                                                      bgcolor: tinte(acento, 0.08), color: acento, transition: 'transform .18s ease' }}>
        <MenuBookOutlinedIcon sx={{ fontSize: 27 }} />
      </Box>
      <Typography component="h3" sx={{ fontWeight: 700, fontSize: { xs: 18, sm: 20 }, lineHeight: 1.25 }}>{nombre}</Typography>
      <Typography variant="body2" color="text.secondary" sx={{ lineHeight: 1.5, flex: 1 }}>{descripcion}</Typography>
      <Typography variant="caption" sx={{ color: PALETA.textoTenue ?? 'text.secondary', fontWeight: 500 }}>Receta · varios pasos</Typography>
    </ButtonBase>
  )
}

/** Una píldora de filtro: la elegida, llena y oscura. */
function Pildora({ texto, activa, alPulsar }: { texto: string; activa: boolean; alPulsar: () => void }) {
  return (
    <ButtonBase onClick={alPulsar} focusRipple aria-pressed={activa}
      sx={{ flexShrink: 0, px: 2.25, height: 42, borderRadius: '21px', fontSize: 16, fontWeight: activa ? 700 : 500,
            border: '1px solid', borderColor: activa ? '#33333B' : 'divider', bgcolor: activa ? '#33333B' : (PALETA.superficie ?? 'background.paper'),
            color: activa ? '#fff' : 'text.primary', transition: 'border-color .15s ease',
            '&:hover': { borderColor: activa ? '#33333B' : 'text.secondary' } }}>
      {texto}
    </ButtonBase>
  )
}

/** El título de una categoría: lo que agrupa y cuántas herramientas tiene. */
function Categoria({ nombre, cuantas }: { nombre: string; cuantas: number }) {
  return (
    <Stack direction="row" alignItems="baseline" spacing={1.25} sx={{ mb: 2 }}>
      <Typography component="h2" sx={{ fontWeight: 700, fontSize: 22 }}>{nombre}</Typography>
      <Typography color="text.secondary" sx={{ flex: 1 }} noWrap>{RESUMEN_CATEGORIA[nombre] ?? ''}</Typography>
      <Typography variant="body2" sx={{ color: PALETA.textoTenue ?? 'text.secondary' }}>{cuantas}</Typography>
    </Stack>
  )
}

export default function Herramientas() {
  const navegar = useNavigate()
  const [cat, setCat] = useState<Catalogo | null>(null)
  const [error, setError] = useState('')
  const [consulta, setConsulta] = useState('')
  const [categoria, setCategoria] = useState('')
  const [soltados, setSoltados] = useState<Archivo[]>([])
  const [parametros] = useSearchParams()
  useEffect(() => {        // lo soltado en el escritorio con Alt (o donde no había zona) y los enlaces llegan con ?archivos=
    const ids = (parametros.get('archivos') ?? '').split(',').filter(Boolean)
    if (ids.length) Promise.all(ids.map((a) => api<Archivo>(`${BASE}/archivos/${a}`))).then(setSoltados).catch(() => undefined)
  }, [parametros])
  const [rapidos, setRapidos] = useState<Trabajo[]>([])
  useEffect(() => { cargarCatalogo().then(setCat).catch((e) => setError(e.message)) }, [])
  const abrir = (o: Operacion, ids: string[] = []) => {
    const ruta = o.id === 'componer' ? '/raphi/mesa' : `/raphi/h/${o.id}`  // la misma que declara la tarjeta
    navegar(ids.length ? `${ruta}?archivos=${ids.join(',')}` : ruta)
  }
  const soltarEn = (o: Operacion) => async (f: File[]) => {
    const validos = o.extensiones.length ? f.filter((x) => o.extensiones.includes(x.name.toLowerCase().slice(x.name.lastIndexOf('.')))) : f
    if (!validos.length) { setError(`«${o.titulo}» acepta ${acepta(o)}; ese archivo no le sirve.`); return }
    try { abrir(o, (await subir(validos)).map((a) => a.id)) } catch (e) { setError((e as Error).message) }
  }
  const lista = useMemo(() => {
    if (!cat) return []
    const base = categoria ? cat.operaciones.filter((o) => o.categoria === categoria) : cat.operaciones
    return consulta ? buscar(base, consulta) : base
  }, [cat, consulta, categoria])

  const recetasVisibles = cat ? cat.recetas.filter((r) => !r.sin_entradas || cat.fuentes.includes('hub')) : []
  const grilla = { display: 'grid', gap: { xs: 1.5, sm: 2.5 }, gridTemplateColumns: { xs: '1fr', sm: 'repeat(auto-fill, minmax(245px, 1fr))' } }
  const oscuro = modo() === 'oscuro'

  return (
    <Marco modulo="raphi" titulo="Herramientas" opciones={OPCIONES('/raphi', navegar)} fondo={oscuro ? undefined : '#F7F7FB'}>
      <Stack spacing={4} sx={{ maxWidth: 1240, width: '100%', minWidth: 0, mx: 'auto', px: { xs: 1.5, sm: 3 }, pt: { xs: 4, md: 6 }, pb: 8 }}>
        {/* La cabecera: el título grande, qué hay y cuántas herramientas, al centro. */}
        <Box sx={{ textAlign: 'center' }}>
          <Typography component="h1" sx={{ fontWeight: 700, fontSize: { xs: 30, sm: 38, md: 46 }, lineHeight: 1.15, letterSpacing: -0.5 }}>
            Todas las herramientas para sus PDF e imágenes
          </Typography>
          <Typography sx={{ fontSize: { xs: 16, md: 20 }, color: 'text.secondary', maxWidth: '62ch', mx: 'auto', mt: 1.5, lineHeight: 1.5 }}>
            Unir, dividir, comprimir, convertir, editar y proteger PDF; recortar, girar, ampliar y quitar el fondo a sus fotos.
            {cat ? ` ${cat.operaciones.length} herramientas que trabajan en su equipo: ningún archivo sale a internet.` : ''}
          </Typography>
        </Box>

        {/* Las categorías en píldoras (en el celular, una fila que se desliza) y el buscador. */}
        <Stack spacing={2.5} alignItems="center">
          <Stack direction="row" spacing={1.25} useFlexGap justifyContent={{ md: 'center' }}
            sx={{ maxWidth: '100%', flexWrap: { xs: 'nowrap', md: 'wrap' }, overflowX: { xs: 'auto', md: 'visible' }, scrollbarWidth: 'none',
                  pb: { xs: 0.5, md: 0 }, alignSelf: { xs: 'stretch', md: 'center' } }}>
            <Pildora texto="Todas" activa={!categoria} alPulsar={() => setCategoria('')} />
            {cat?.categorias.map((c) => <Pildora key={c} texto={c} activa={categoria === c} alPulsar={() => setCategoria(categoria === c ? '' : c)} />)}
            {recetasVisibles.length > 0 && <Pildora texto={RECETAS} activa={categoria === RECETAS} alPulsar={() => setCategoria(categoria === RECETAS ? '' : RECETAS)} />}
          </Stack>
          <TextField size="small" placeholder="Buscar: unir, comprimir, meme, heic…" value={consulta}
            onChange={(e) => setConsulta(e.target.value)}
            sx={{ width: { xs: '100%', sm: 380 }, '& .MuiOutlinedInput-root': { borderRadius: '22px', height: 44, bgcolor: PALETA.superficie ?? 'background.paper' } }}
            inputProps={{ 'aria-label': 'Buscar una herramienta' }}
            InputProps={{ startAdornment: <InputAdornment position="start"><SearchIcon /></InputAdornment> }} />
        </Stack>
        {error && <Alert severity="error">{error}</Alert>}

        {categoria === RECETAS ? (
          <Box sx={grilla}>
            {recetasVisibles.map((r) => <TarjetaReceta key={r.id} nombre={r.nombre} descripcion={r.descripcion} alPulsar={() => navegar(`/raphi/h/receta:${r.id}`)} />)}
          </Box>
        ) : (consulta ? [''] : (categoria ? [categoria] : cat?.categorias ?? [])).map((c) => {
          const de = c ? lista.filter((o) => o.categoria === c) : lista
          if (!de.length) return null
          return (
            <Box key={c || 'resultados'}>
              {c && !categoria && <Categoria nombre={c} cuantas={de.length} />}
              <Box sx={grilla}>
                {de.map((o) => <Tarjeta key={o.id} op={o} alPulsar={() => abrir(o)} alSoltar={o.minimo_entradas > 0 ? soltarEn(o) : undefined} />)}
              </Box>
            </Box>
          )
        })}
        {cat && categoria !== RECETAS && !lista.length && <VacioFicha icono={<SearchIcon />} titulo={`Nada coincide con «${consulta}».`} />}

        {/* ¿No sabe cuál usar? Suelte el archivo y Raphi dice a qué se puede convertir. */}
        <Box sx={{ pt: 2 }}>
          <ElegirArchivos archivos={soltados} alCambiar={setSoltados} franja texto="¿No sabe cuál usar? Suelte un archivo y vea a qué se puede convertir"
            ayuda="PDF, Word, Excel, PowerPoint, fotos (también HEIC), audio, video y subtítulos. O suéltelo sobre una herramienta." />
          {soltados.length > 0 && <Box sx={{ mt: 2 }}><MenuFormatos archivos={soltados} alTrabajo={(t) => setRapidos([t, ...rapidos])} /></Box>}
          <Stack spacing={1} sx={{ mt: rapidos.length ? 2 : 0 }}>{rapidos.map((t) => <PanelTrabajo key={t.id} trabajo={t} />)}</Stack>
        </Box>
      </Stack>
    </Marco>
  )
}
