/**
 * Una herramienta (o una receta), en tres pasos como en los sitios de herramientas en línea (2026-12-19):
 *
 * 1. la portada: el título grande, qué hace y el botón grande «Seleccionar archivos…» (o soltarlos en cualquier lugar);
 * 2. la mesa: los archivos en tarjetas sobre gris y, a la derecha, las opciones (el formulario sale de la ficha) con el
 *    botón grande que la corre; «Simular» enseña qué haría sin escribir nada;
 * 3. el resultado: «¡Listo!» con la descarga grande, el detalle de cada archivo y «Seguir con…» otra herramienta.
 *
 * El tono (rojo PDF, azul imagen…) es el de la familia de la herramienta (`lib/identidad.ts`). En el escritorio, además,
 * dónde escribir: en la carpeta de Raphi, junto al original o en una elegida.
 */
import { useEffect, useMemo, useState } from 'react'
import { useNavigate, useParams, useSearchParams } from 'react-router'
import Alert from '@mui/material/Alert'
import Box from '@mui/material/Box'
import Button from '@mui/material/Button'
import LinearProgress from '@mui/material/LinearProgress'
import MenuItem from '@mui/material/MenuItem'
import Stack from '@mui/material/Stack'
import TextField from '@mui/material/TextField'
import Typography from '@mui/material/Typography'
import ArrowBackIcon from '@mui/icons-material/ArrowBack'
import ArrowCircleRightIcon from '@mui/icons-material/ArrowCircleRight'
import CheckCircleIcon from '@mui/icons-material/CheckCircle'
import DownloadIcon from '@mui/icons-material/Download'
import FolderOpenOutlinedIcon from '@mui/icons-material/FolderOpenOutlined'
import ReplayIcon from '@mui/icons-material/Replay'
import VisibilityOutlinedIcon from '@mui/icons-material/VisibilityOutlined'
import { Marco, api, modo } from '@qillqa/tiqsi'
import IconoOperacion from '../componentes/Icono'
import Formulario, { cambiados, iniciales, type Valores } from '../componentes/Formulario'
import PanelTrabajo, { useTrabajo } from '../componentes/PanelTrabajo'
import { AreaSoltar, BotonGrande, RejillaArchivos, useSubida } from '../componentes/Subida'
import { BASE, TERMINADOS, cargarCatalogo, crearTrabajo, descargarSalida, descargarTodo, type Archivo, type Catalogo,
  type Trabajo } from '../lib/api'
import { hayEscritorio, puente } from '../lib/escritorio'
import { ACENTO, acentoDe, textoSeleccionar, tinte } from '../lib/identidad'

/** El gris de la mesa (donde van las tarjetas de los archivos); en oscuro, el fondo del anfitrión. */
const GRIS_MESA = '#F3F3F8'

/** Un botón lleno del tono de la herramienta. */
const lleno = (acento: string) => ({
  bgcolor: acento, color: '#fff', textTransform: 'none', fontWeight: 700, borderRadius: '10px', boxShadow: `0 4px 14px ${tinte(acento, 0.3)}`,
  '&:hover': { bgcolor: acento, filter: 'brightness(0.93)' }, '&.Mui-disabled': { bgcolor: tinte(acento, 0.35), color: '#fff', boxShadow: 'none' },
})

/** El paso 3: lo que pasó, con la descarga grande. */
function Resultado({ trabajo, acento, alVolver, alEmpezar }: { trabajo: Trabajo; acento: string; alVolver: () => void; alEmpezar: () => void }) {
  const t = useTrabajo(trabajo) ?? trabajo
  const terminado = TERMINADOS.has(t.estado)
  const bien = t.estado === 'hecho' || t.estado === 'parcial'
  const unaSalida = t.salidas.length === 1 ? t.salidas[0] : null
  const enDisco = hayEscritorio() && unaSalida?.ruta
  return (
    <Stack alignItems="center" sx={{ flex: 1, px: 2, pt: { xs: 5, md: 8 }, pb: 6, textAlign: 'center' }}>
      {!terminado ? (
        <>
          <Typography component="h1" sx={{ fontWeight: 700, fontSize: { xs: 28, md: 38 } }}>Procesando…</Typography>
          <Box sx={{ width: '100%', maxWidth: 520, mt: 4 }}>
            <LinearProgress variant={t.estado === 'pendiente' ? 'indeterminate' : 'determinate'} value={Math.round(t.progreso * 100)}
              sx={{ height: 10, borderRadius: 5, bgcolor: tinte(acento, 0.15), '& .MuiLinearProgress-bar': { bgcolor: acento, borderRadius: 5 } }} />
            <Typography color="text.secondary" sx={{ mt: 1.5 }}>
              {t.estado === 'pendiente' ? 'Esperando turno…' : `${Math.round(t.progreso * 100)} % ${t.mensaje}`}
            </Typography>
          </Box>
        </>
      ) : bien && t.salidas.length > 0 ? (
        <>
          <CheckCircleIcon sx={{ fontSize: 56, color: acento, mb: 1.5 }} />
          <Typography component="h1" sx={{ fontWeight: 700, fontSize: { xs: 28, md: 38 } }}>
            {t.salidas.length === 1 ? '¡Su archivo está listo!' : `¡Sus ${t.salidas.length} archivos están listos!`}
          </Typography>
          <Stack direction="row" alignItems="center" spacing={1.5} sx={{ mt: 4 }}>
            <Button startIcon={<ArrowBackIcon />} onClick={alVolver} aria-label="Volver a las opciones"
              sx={{ minWidth: 0, width: 48, height: 48, borderRadius: '50%', bgcolor: '#33333b', color: '#fff', '& .MuiButton-startIcon': { m: 0 },
                    '&:hover': { bgcolor: '#33333b', filter: 'brightness(1.2)' } }} />
            <Button size="large" startIcon={enDisco ? <FolderOpenOutlinedIcon /> : <DownloadIcon />}
              onClick={() => enDisco ? puente()?.abrirCarpeta(unaSalida!.ruta!) : unaSalida ? descargarSalida(t, unaSalida) : descargarTodo(t)}
              sx={{ ...lleno(acento), fontSize: { xs: 18, sm: 22 }, minHeight: { xs: 64, sm: 76 }, px: { xs: 4, sm: 6 }, borderRadius: '12px' }}>
              {enDisco ? 'Mostrar en la carpeta' : unaSalida ? `Descargar ${unaSalida.nombre.slice(unaSalida.nombre.lastIndexOf('.') + 1).toUpperCase()}` : 'Descargar todo (ZIP)'}
            </Button>
          </Stack>
          {unaSalida && <Typography variant="body2" color="text.secondary" sx={{ mt: 1.5 }}>{unaSalida.nombre}</Typography>}
        </>
      ) : (
        <>
          <Typography component="h1" sx={{ fontWeight: 700, fontSize: { xs: 26, md: 34 } }}>
            {t.estado === 'cancelado' ? 'Se canceló' : bien ? 'Terminó sin archivos nuevos' : 'No se pudo'}
          </Typography>
          <Button startIcon={<ArrowBackIcon />} onClick={alVolver} sx={{ mt: 3 }}>Volver a las opciones</Button>
        </>
      )}
      <Box sx={{ width: '100%', maxWidth: 760, mt: 5, textAlign: 'left' }}><PanelTrabajo trabajo={t} seguido /></Box>
      {terminado && <Button startIcon={<ReplayIcon />} onClick={alEmpezar} sx={{ mt: 2, color: 'text.secondary' }}>Empezar de nuevo con otros archivos</Button>}
    </Stack>
  )
}

export default function Herramienta() {
  const { id = '' } = useParams()
  const [consulta] = useSearchParams()
  const navegar = useNavigate()
  const [cat, setCat] = useState<Catalogo | null>(null)
  const [archivos, setArchivos] = useState<Archivo[]>([])
  const [valores, setValores] = useState<Valores>({})
  const [simulaciones, setSimulaciones] = useState<Trabajo[]>([])
  const [resultado, setResultado] = useState<Trabajo | null>(null)
  const [error, setError] = useState('')
  const [destino, setDestino] = useState('')
  const [carpeta, setCarpeta] = useState('')
  const esReceta = id.startsWith('receta:')
  const op = useMemo(() => cat?.operaciones.find((o) => o.id === id), [cat, id])
  const receta = useMemo(() => cat?.recetas.find((r) => `receta:${r.id}` === id), [cat, id])
  const multiple = op ? op.lote || op.minimo_entradas !== 1 || op.entrada !== 'pdf' : true
  const acento = op ? acentoDe(op) : ACENTO.pdf
  const subida = useSubida({ archivos, alCambiar: setArchivos, extensiones: op?.extensiones ?? [], multiple, activa: !resultado })

  useEffect(() => { cargarCatalogo().then(setCat).catch((e) => setError(e.message)) }, [])
  useEffect(() => { if (op) setValores(iniciales(op.parametros)) }, [op])
  // «Seguir con…» cambia de herramienta sin salir de esta pantalla: lo de la anterior (sus trabajos, su error) no se queda.
  useEffect(() => { setSimulaciones([]); setResultado(null); setError('') }, [id])
  useEffect(() => {
    const ids = (consulta.get('archivos') ?? '').split(',').filter(Boolean)
    if (ids.length) Promise.all(ids.map((a) => api<Archivo>(`${BASE}/archivos/${a}`))).then(setArchivos).catch(() => undefined)
  }, [consulta])

  if (cat && !op && !receta) return <Marco modulo="raphi" titulo="Raphi" volver="/raphi"><Alert severity="warning" sx={{ m: 2 }}>No hay una herramienta «{id}».</Alert></Marco>
  const titulo = op?.titulo ?? receta?.nombre ?? ''
  const descripcion = op?.descripcion ?? receta?.descripcion ?? ''
  const sinEntradas = op ? op.minimo_entradas === 0 : Boolean(receta?.sin_entradas)
  const faltan = op?.faltan ?? []
  const listo = (sinEntradas || archivos.length >= (op?.minimo_entradas ?? 1)) && !faltan.length
  const oscuro = modo() === 'oscuro'
  const portada = !sinEntradas && !archivos.length && !resultado

  const correr = async (simular: boolean) => {
    setError('')
    try {
      const t = await crearTrabajo({
        operacion: id, archivos: archivos.map((a) => a.id), simular,
        params: op ? cambiados(op.parametros, valores) : {},
        destino: destino === 'carpeta' ? carpeta : destino,
      })
      if (simular) setSimulaciones([t, ...simulaciones])
      else setResultado(t)
    } catch (e) { setError((e as Error).message) }
  }
  const pasos = receta && (
    <Typography variant="body2" color="text.secondary">
      Pasos: {receta.pasos.map((p) => cat?.operaciones.find((o) => o.id === p.operacion)?.titulo ?? p.operacion).join(' → ')}
    </Typography>
  )

  return (
    <Marco modulo="raphi" titulo={titulo} volver="/raphi" fondo={portada || resultado || oscuro ? undefined : GRIS_MESA}>
      {subida.entrada}
      {resultado ? (
        <Resultado trabajo={resultado} acento={acento} alVolver={() => setResultado(null)}
          alEmpezar={() => { setResultado(null); setArchivos([]); setSimulaciones([]); navegar(`/raphi/h/${id}`, { replace: true }) }} />
      ) : portada ? (
        // 1. La portada: toda la página recibe lo soltado.
        <AreaSoltar subida={subida} acento={acento} sx={{ flex: 1, display: 'flex', flexDirection: 'column', alignItems: 'center', textAlign: 'center',
                                                          px: 2, pt: { xs: 5, md: 9 }, pb: 6 }}>
          <Typography component="h1" sx={{ fontWeight: 700, fontSize: { xs: 30, md: 44 }, lineHeight: 1.15, letterSpacing: -0.5 }}>{titulo}</Typography>
          <Typography sx={{ fontSize: { xs: 17, md: 21 }, color: 'text.secondary', maxWidth: '44ch', mt: 1.5, mb: 4.5, lineHeight: 1.45 }}>{descripcion}</Typography>
          {faltan.length > 0 && <Alert severity="warning" sx={{ mb: 3 }}>Esta máquina no tiene {faltan.map((f) => f.replace('py:', '')).join(', ')}.</Alert>}
          {op || receta ? <BotonGrande subida={subida} acento={acento} multiple={multiple}
                            texto={op ? textoSeleccionar(op, multiple) : 'Seleccionar archivos'} /> : null}
          {pasos && <Box sx={{ mt: 4 }}>{pasos}</Box>}
        </AreaSoltar>
      ) : (
        // 2. La mesa: los archivos a la izquierda, las opciones a la derecha.
        <Box sx={{ flex: 1, display: 'flex', flexDirection: { xs: 'column', md: 'row' }, minHeight: 0 }}>
          <AreaSoltar subida={subida} acento={acento} activa={!sinEntradas}
            sx={{ flex: 1, minWidth: 0, p: { xs: 2, md: 4 } }}>
            {sinEntradas ? (
              <Stack alignItems="center" spacing={2} sx={{ textAlign: 'center', pt: { xs: 2, md: 6 } }}>
                {op && <IconoOperacion id={op.id} categoria={op.categoria} tamano={88} />}
                <Typography component="h1" sx={{ fontWeight: 700, fontSize: { xs: 26, md: 36 } }}>{titulo}</Typography>
                <Typography sx={{ fontSize: 18, color: 'text.secondary', maxWidth: '46ch' }}>{descripcion}</Typography>
                {pasos}
              </Stack>
            ) : (
              <RejillaArchivos archivos={archivos} alCambiar={setArchivos} subida={subida} acento={acento} multiple={multiple}
                ordenable={Boolean(op && !op.lote) || esReceta} />
            )}
            {simulaciones.length > 0 && (
              <Stack spacing={1.5} sx={{ maxWidth: 760, mx: 'auto', mt: 4 }}>
                {simulaciones.map((t) => <PanelTrabajo key={t.id} trabajo={t} />)}
              </Stack>
            )}
          </AreaSoltar>
          <Box component="aside"
            sx={{ width: { md: 380 }, flexShrink: 0, bgcolor: 'background.paper', borderLeft: { md: 1 }, borderTop: { xs: 1, md: 0 }, borderColor: 'divider',
                  display: 'flex', flexDirection: 'column', position: { md: 'sticky' }, top: { md: 0 }, height: { md: 'calc(100dvh - 96px)' } }}>
            <Typography component="h2" sx={{ fontWeight: 700, fontSize: 24, textAlign: 'center', px: 3, py: 2.5, borderBottom: 1, borderColor: 'divider' }}>
              {titulo}
            </Typography>
            <Stack spacing={2.5} sx={{ flex: 1, overflowY: 'auto', px: 3, py: 2.5 }}>
              {!sinEntradas && (
                <Box sx={{ p: 1.75, borderRadius: '10px', bgcolor: tinte(acento, 0.08), color: 'text.primary', fontSize: 14, lineHeight: 1.45 }}>
                  {descripcion}
                </Box>
              )}
              {!sinEntradas && pasos}
              {faltan.length > 0 && <Alert severity="warning">Esta máquina no tiene {faltan.map((f) => f.replace('py:', '')).join(', ')}.</Alert>}
              {op && <Formulario parametros={op.parametros} valores={valores} alCambiar={setValores} />}
              {hayEscritorio() && (
                <Stack spacing={1}>
                  <TextField select size="small" label="Dónde guardar" value={destino} onChange={(e) => setDestino(e.target.value)} fullWidth>
                    <MenuItem value="">En la carpeta de trabajos de Raphi</MenuItem>
                    <MenuItem value="junto" disabled={!archivos.every((a) => a.local)}>Junto a cada original</MenuItem>
                    <MenuItem value="carpeta">En una carpeta que elijo…</MenuItem>
                  </TextField>
                  {destino === 'carpeta' && (
                    <Button onClick={async () => setCarpeta((await puente()?.elegirCarpeta()) ?? '')}>{carpeta || 'Elegir carpeta'}</Button>
                  )}
                </Stack>
              )}
              {error && <Alert severity="error">{error}</Alert>}
            </Stack>
            <Stack spacing={1} sx={{ p: 2.5, borderTop: 1, borderColor: 'divider' }}>
              <Button size="small" startIcon={<VisibilityOutlinedIcon />} disabled={!listo} onClick={() => correr(true)}
                sx={{ alignSelf: 'center', color: 'text.secondary', textTransform: 'none' }}>
                Simular primero (no escribe nada)
              </Button>
              <Button fullWidth endIcon={<ArrowCircleRightIcon sx={{ fontSize: '28px !important' }} />} disabled={!listo || (destino === 'carpeta' && !carpeta)}
                onClick={() => correr(false)} sx={{ ...lleno(acento), fontSize: 20, minHeight: 64 }}>
                {op?.accion || titulo}
              </Button>
              {!listo && !faltan.length && !sinEntradas && (op?.minimo_entradas ?? 1) > archivos.length && (
                <Typography variant="caption" color="text.secondary" textAlign="center">
                  Faltan archivos: esta herramienta necesita al menos {op?.minimo_entradas ?? 1}.
                </Typography>
              )}
            </Stack>
          </Box>
        </Box>
      )}
    </Marco>
  )
}
