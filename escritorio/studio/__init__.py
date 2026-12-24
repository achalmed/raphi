"""Raphi Studio: el escritorio nativo de Raphi en la familia de los studios (QML + Kirigami sobre gui-comun 4.6 o posterior).

Revisa R4 sin volver a la duplicación (`docs/decisiones.md`, R9 del 2026-10-31 y la entrada del 2026-11-02): sus
pantallas no se escriben a mano; las opciones de cada herramienta se arman de la ficha del motor (`PaginaFormulario`
del marco), como los formularios de la web. La ventana corre con el Python del sistema (el PySide6 y el Kirigami de
apt) y el motor corre como proceso con el `.venv` del repo (`corredor.py`), que ya tiene pikepdf, PyMuPDF, Pillow y lo
demás (`docs/rediseno.md` S1).

`gui_comun` se localiza instalado (pip) o por `GUI_COMUN_DIR` (la carpeta del repo `gui-comun`, que `run.sh` y
`escritorio/__main__.py` ponen cuando está): nunca subiendo carpetas, porque Raphi corre fuera del espacio de trabajo.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

APP_NAME = "Raphi Studio"
ORG_NAME = "achalma"
VARIABLE_GUI_COMUN = "GUI_COMUN_DIR"
# La versión más vieja de gui-comun con la que carga el QML: SelectorSegmentado, BotonPrincipal y BotonCierre son de la
# 4.2, FondoSeleccion de la 4.4 y las medidas con nombre (`GuiComun.Diseno`) y `entorno_de_captura` de la 4.6. `install.sh` no puede instalar una etiqueta anterior (tests/test_studio.py).
GUI_COMUN_MINIMA = (4, 6)


def hay_gui_comun() -> bool:
    """¿Está `gui_comun`? Instalado, o en la carpeta que diga `GUI_COMUN_DIR` (se añade al final del `sys.path`)."""
    try:
        import gui_comun  # noqa: F401
        return True
    except ImportError:
        pass
    carpeta = os.environ.get(VARIABLE_GUI_COMUN, "").strip()
    if carpeta and (Path(carpeta) / "gui_comun").is_dir():
        sys.path.append(carpeta)
        return True
    return False


def _numeros(version: str) -> tuple[int, ...]:
    """«4.5.1» → (4, 5, 1); lo que no sea número corta («4.6.0.dev1» → (4, 6, 0))."""
    partes = []
    for trozo in str(version).lstrip("v").split("."):
        if not trozo.isdigit():
            break
        partes.append(int(trozo))
    return tuple(partes)


def version_gui_comun() -> str:
    """La versión del `gui_comun` que se cargaría, o "" si no está."""
    if not hay_gui_comun():
        return ""
    import gui_comun
    return str(getattr(gui_comun, "__version__", ""))


def motivo_gui_comun() -> str:
    """Por qué no se puede abrir la ventana con el `gui_comun` que hay ("" si sirve): falta, o es anterior a la mínima."""
    version = version_gui_comun()
    minima = ".".join(str(n) for n in GUI_COMUN_MINIMA)
    if not hay_gui_comun():
        return f"falta gui_comun (hace falta la {minima} o posterior): pip install gui-comun, o GUI_COMUN_DIR con la carpeta del repo gui-comun"
    if _numeros(version) < GUI_COMUN_MINIMA:
        return (f"gui_comun {version or 'sin versión'} es anterior a la {minima} que necesita Raphi Studio: actualízalo "
                "(install.sh instala la que corresponde) o abre la ventana web con «raphi --web»")
    return ""
