"""escritorio/studio/servicios/fichas.py — las fichas de las herramientas (las operaciones del motor y las recetas),
tal como las devuelve el corredor (`corredor.py fichas`, en el intérprete del motor: `faltan` se calcula donde se va a
correr), guardadas en la caché del studio para abrir al instante y releídas en segundo plano. Sin Qt.

Una receta se vuelve una ficha más (`es_receta`), sin parámetros, con la entrada y las extensiones de su primer paso;
la ventana la simula y la aplica como una herramienta (`docs/rediseno.md` S6)."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

from escritorio.studio import familias
from escritorio.studio.servicios import rutas

LARGOS = ("whisper", "yt-dlp", "ocrmypdf")            # programas que tardan: aplicar avisa y el trabajo muestra su progreso


def leer_cache(archivo: Path) -> dict | None:
    try:
        return json.loads(Path(archivo).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def guardar_cache(archivo: Path, datos: dict) -> None:
    try:
        Path(archivo).parent.mkdir(parents=True, exist_ok=True)
        Path(archivo).write_text(json.dumps(datos, ensure_ascii=False), encoding="utf-8")
    except OSError:
        pass


def pedir(interprete: str | None = None, plazo: int = 120) -> dict:
    """Las fichas desde el corredor (un proceso del intérprete del motor). Lanza si el corredor falla."""
    r = subprocess.run([interprete or rutas.interprete_motor(), str(rutas.CORREDOR), "fichas"], capture_output=True, text=True, timeout=plazo,
                       cwd=str(rutas.REPO))
    if r.returncode != 0:
        raise RuntimeError(r.stderr.strip().splitlines()[-1] if r.stderr.strip() else f"el corredor salió con {r.returncode}")
    return json.loads(r.stdout)


def consultar_enlace(url: str, cookies: str = "", interprete: str | None = None, plazo: int = 150) -> dict:
    """Qué hay detrás de un enlace (corredor `enlace`): {titulo, miniatura, en_vivo, ventana…} o {error}."""
    orden = [interprete or rutas.interprete_motor(), str(rutas.CORREDOR), "enlace", url] + ([cookies] if cookies else [])
    try:
        r = subprocess.run(orden, capture_output=True, text=True, timeout=plazo, cwd=str(rutas.REPO))
    except subprocess.TimeoutExpired:
        return {"error": "El sitio tardó demasiado en responder."}
    if r.returncode != 0 or not r.stdout.strip():
        return {"error": (r.stderr.strip().splitlines() or ["El motor no respondió."])[-1]}
    return json.loads(r.stdout)


def herramientas(datos: dict) -> list[dict]:
    """Las fichas de la ventana: cada operación con su familia e icono, y cada receta como herramienta de Recetas."""
    salida = []
    for f in datos.get("operaciones", []):
        areas = familias.areas_de(f)
        salida.append(dict(f, es_receta=False, familia=familias.familia_de(f), icono=familias.icono_de(f), ref=f["id"],
                           larga=any(r in LARGOS for r in f.get("requiere", [])), areas=areas, area=areas[0],
                           formatos=familias.formatos_texto(f)))
    for r in datos.get("recetas", []):
        salida.append({"id": r["id"], "ref": f"receta:{r['id']}", "titulo": r["nombre"], "descripcion": r.get("descripcion") or "Receta: " + " → ".join(p["titulo"] for p in r["pasos"]),
                       "categoria": "Recetas", "entrada": r["entrada"], "lote": True, "parametros": [], "requiere": [], "faltan": r.get("faltan", []),
                       "extensiones": r.get("extensiones", []), "minimo_entradas": r.get("minimo_entradas", 1), "palabras": [p["titulo"] for p in r["pasos"]],
                       "es_receta": True, "familia": "recetas", "icono": "view-list-tree", "pasos": r["pasos"], "origen": r.get("origen", ""),
                       "larga": False, "areas": ["recetas"], "area": "recetas",
                       "formatos": familias.formatos_texto({"entrada": r["entrada"], "extensiones": r.get("extensiones", []),
                                                            "minimo_entradas": r.get("minimo_entradas", 1), "id": r["id"]})})
    return salida


def _marcador(tipo: str, ayuda: str) -> str:
    """La ayuda de un campo no va debajo de él (está en la Ficha): si es de texto y corta, queda de marcador."""
    return ayuda.rstrip(".") if tipo in ("texto", "multilinea") and 0 < len(ayuda) <= TOPE_MARCADOR else ""


def acepta_texto(f: dict) -> str:
    """Qué acepta la herramienta, para la tabla: las extensiones, o «carpetas», «cualquier archivo» o «ninguno»."""
    if f.get("entrada") == "ninguna" or f.get("minimo_entradas", 1) == 0:
        return "ninguno (trabaja sin archivos)"
    ext = f.get("extensiones") or []
    if not ext:
        return "carpetas" if familias.trabaja_con_carpetas(f) else "cualquier archivo"
    return " ".join(e.lstrip(".").upper() for e in ext[:6]) + (" …" if len(ext) > 6 else "")


def entrada_texto(f: dict) -> str:
    if f.get("entrada") == "ninguna":
        return "sin archivos"
    n = f.get("minimo_entradas", 1)
    base = f"{n} o más" if n > 1 else "uno o más"
    return base + (" (cada uno por su lado)" if f.get("lote") else " (todos juntos)")


def resumen_markdown(f: dict) -> str:
    """El Resumen de una herramienta en Markdown: qué hace, qué recibe, qué produce, qué necesita y sus opciones."""
    partes = [f"# {f['titulo']}", f.get("descripcion", "")]
    datos = [f"**Familia**: {familias.nombre_de(f.get('familia', ''))}", f"**Categoría**: {f.get('categoria', '')}",
             f"**Recibe**: {entrada_texto(f)} · {acepta_texto(f)}"]
    if f.get("es_receta"):
        datos.append("**Pasos**: " + " → ".join(p["titulo"] for p in f.get("pasos", [])))
        datos.append(f"**Origen**: {f.get('origen') or 'de serie'}")
    if f.get("requiere"):
        datos.append("**Necesita**: " + ", ".join(r.removeprefix("py:") + (" (Python)" if r.startswith("py:") else "") for r in f["requiere"]))
    if f.get("faltan"):
        datos.append("**Falta en esta máquina**: " + ", ".join(x.removeprefix("py:") for x in f["faltan"]))
    if f.get("larga"):
        datos.append("**Tarda**: el trabajo muestra su progreso y se cancela con Esc")
    partes.append("  \n".join(datos))
    if f.get("parametros"):
        partes.append("## Opciones\n\n" + "\n".join(f"- **{p['etiqueta']}** (`{p['clave']}`, {p['tipo']}" + (f", por omisión `{p['defecto']}`" if p.get("defecto") not in (None, "") else "") + ")"
                                                     + (f": {p['ayuda']}" if p.get("ayuda") else "") for p in f["parametros"]))
    elif f.get("es_receta"):
        partes.append("Una receta no tiene opciones: cada paso lleva las suyas guardadas.")
    else:
        partes.append("Esta herramienta no tiene opciones.")
    if f.get("palabras"):
        partes.append("*También*: " + ", ".join(f["palabras"]))
    return "\n\n".join(p for p in partes if p) + "\n"


VISTAS_PROPIAS = ("enlace", "tramo")     # las dibuja el studio con su componente (EditorEnlace, EditorTramo)


def aplica(p: dict, valores: dict) -> bool:
    """¿Se muestra este parámetro con estos valores? (`si` de la ficha: otro parámetro debe valer eso)."""
    si = p.get("si") or []
    if not si:
        return True
    return valores.get(si[0]) in si[1:]


def valores_con_defectos(f: dict, valores: dict) -> dict:
    return {**{p["clave"]: p.get("defecto") for p in f.get("parametros", [])}, **(valores or {})}


def parametro_con_vista(f: dict, vista: str) -> dict:
    return next((p for p in f.get("parametros", []) if p.get("vista") == vista), {})


def grupos(f: dict, valores: dict | None = None) -> list[str]:
    v = valores_con_defectos(f, valores or {})
    return list(dict.fromkeys(p.get("grupo") for p in f.get("parametros", []) if p.get("grupo") and aplica(p, v)))


TOPE_MARCADOR = 40      # una ayuda más larga no cabe como marcador de un campo: se lee en la Ficha


def una_linea(texto: str) -> str:
    """La primera frase de una descripción, sin su inciso ni su punto: lo que cabe en la línea de una tarjeta. La
    descripción entera sigue en la pista de la tarjeta, en la cabecera de la herramienta y en su Ficha."""
    t = " ".join(str(texto).split())
    for corte in (". ", ": ", "; ", " ("):
        if corte in t:
            t = t.split(corte, 1)[0]
    return t.rstrip(". ")


def campos_formulario(f: dict, valores: dict | None = None, grupo: str = "") -> list[dict]:
    """Los campos de `PaginaFormulario` desde los parámetros de la ficha: los tipos del motor que el marco no tiene se
    traducen (paginas y tamano a texto con su marcador; json a multilínea). Solo los de `grupo` ("" los de a la vista),
    los que aplican con estos `valores` (`si`) y no los que dibuja el studio con su componente (vistas «enlace» y «tramo»)."""
    v = valores_con_defectos(f, valores or {})
    salida = []
    for p in f.get("parametros", []):
        if (p.get("grupo") or "") != grupo or not aplica(p, v) or p.get("vista") in VISTAS_PROPIAS:
            continue
        tipo = p["tipo"]
        marcador = ""
        if tipo == "paginas":
            tipo, marcador = "texto", "todas · 1-3,5 · último"
        elif tipo == "tamano":
            tipo, marcador = "texto", "p. ej. 10 MB"
        elif tipo == "json":
            tipo, marcador = "multilinea", "JSON"
        salida.append({"clave": p["clave"], "etiqueta": p["etiqueta"], "tipo": tipo, "defecto": p.get("defecto"), "opciones": p.get("opciones") or [],
                       "minimo": p.get("minimo"), "maximo": p.get("maximo"), "ayuda": "", "obligatorio": bool(p.get("obligatorio")),
                       "marcador": marcador or _marcador(tipo, p.get("ayuda") or "")})
    return salida
