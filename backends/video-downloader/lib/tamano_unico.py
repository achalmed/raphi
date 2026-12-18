#!/usr/bin/env python3
"""lib/tamano_unico.py — un video bajado con UN solo tamaño de imagen, para que se reproduzca entero.

Algunos videos (la grabación de un vivo de Facebook, por ejemplo) traen la imagen a varios tamaños dentro del mismo
archivo: el emisor bajó la calidad cuando su señal flaqueó y Facebook guardó cada tramo como llegó (medido el
2026-12-18 en un video de RSM Digital: 1280×720, 640×360, 768×432 y 1024×576 alternados en diez minutos). El MP4 solo
declara el primero, así que el reproductor del celular, el del navegador, WhatsApp o un editor siguen con el audio y
dejan la imagen congelada en el primer cambio (a los 6,85 s en ese video), aunque ffmpeg lo lea bien.

Este paso mira los cuadros clave (donde puede cambiar el tamaño; leerlos es rápido) y, si hay más de un tamaño,
rehace la imagen al mayor, con cada tramo escalado sin deformar y a un ritmo de cuadros fijo, y copia el audio tal
cual. Si el video tiene un solo tamaño no toca nada. Nunca hace fallar la descarga: si algo sale mal, deja el
archivo como vino y lo dice.

Uso:  tamano_unico.py ARCHIVO [--simular]       (main.sh lo llama con --exec de yt-dlp tras mover cada archivo)
"""
import json
import os
import subprocess
import sys
from pathlib import Path

VIDEO = {".mp4", ".mkv", ".webm", ".mov", ".m4v"}
RITMOS = (15, 24, 25, 30, 50, 60)


def tamanos(ruta: Path) -> list[tuple[int, int]]:
    """Los tamaños de imagen del video, en el orden en que aparecen (solo los cuadros clave)."""
    salida = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-skip_frame", "nokey",
         "-show_entries", "frame=width,height", "-of", "csv=p=0", str(ruta)],
        capture_output=True, text=True, timeout=1800).stdout
    vistos: list[tuple[int, int]] = []
    for linea in salida.splitlines():
        partes = [p for p in linea.strip().split(",") if p]
        if len(partes) >= 2 and partes[0].isdigit() and partes[1].isdigit():
            t = (int(partes[0]), int(partes[1]))
            if t not in vistos:
                vistos.append(t)
    return vistos


def ritmo(ruta: Path) -> int | None:
    """El ritmo de cuadros fijo más cercano al promedio del video (15 si promedia 14,9); None si no se sabe."""
    datos = json.loads(subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=avg_frame_rate",
         "-of", "json", str(ruta)], capture_output=True, text=True, timeout=120).stdout or "{}")
    try:
        num, den = (datos["streams"][0]["avg_frame_rate"] or "0/0").split("/")
        promedio = float(num) / float(den)
    except (KeyError, IndexError, ValueError, ZeroDivisionError):
        return None
    if not 5 < promedio < 121:
        return None
    return min(RITMOS, key=lambda r: abs(r - promedio))


def orden(ruta: Path, destino: Path, ancho: int, alto: int, fps: int | None) -> list[str]:
    """La orden de ffmpeg: cada tramo escalado al tamaño mayor sin deformar (con franjas si hiciera falta)."""
    filtro = (f"scale={ancho}:{alto}:force_original_aspect_ratio=decrease,"
              f"pad={ancho}:{alto}:(ow-iw)/2:(oh-ih)/2,setsar=1,format=yuv420p")
    o = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(ruta), "-map", "0:v:0", "-map", "0:a?",
         "-vf", filtro, "-c:v", "libx264", "-crf", "23", "-preset", "veryfast"]
    o += ["-fps_mode", "cfr", "-r", str(fps)] if fps else ["-fps_mode", "vfr"]
    o += ["-c:a", "copy", "-map_metadata", "0"]
    if destino.suffix.lower() in (".mp4", ".m4v", ".mov"):
        o += ["-movflags", "+faststart"]
    return o + [str(destino)]


def unificar(ruta: Path, simular: bool = False) -> str:
    """Deja el video con un solo tamaño. Devuelve qué hizo (una línea para el registro)."""
    if ruta.suffix.lower() not in VIDEO or not ruta.is_file():
        return ""
    vistos = tamanos(ruta)
    if len(vistos) <= 1:
        return ""
    ancho, alto = max(vistos, key=lambda t: t[0] * t[1])
    ancho, alto = ancho - ancho % 2, alto - alto % 2
    lista = ", ".join(f"{a}×{h}" for a, h in vistos)
    if simular:
        return f"[ffmpeg] Se rehará a {ancho}×{alto}: la imagen cambia de tamaño ({lista})"
    print(f"[ffmpeg] La imagen cambia de tamaño a mitad del video ({lista}): se rehace a {ancho}×{alto} "
          "para que se reproduzca entera…", flush=True)
    temporal = ruta.with_name(ruta.stem + ".tamano-unico" + ruta.suffix)
    hecho = subprocess.run(orden(ruta, temporal, ancho, alto, ritmo(ruta)), capture_output=True, text=True)
    if hecho.returncode != 0 or not temporal.is_file() or len(tamanos(temporal)) != 1:
        temporal.unlink(missing_ok=True)
        return (f"[aviso] No se pudo rehacer la imagen a un solo tamaño; queda como vino ({lista}). "
                + hecho.stderr.strip()[-300:])
    os.replace(temporal, ruta)
    return f"[ffmpeg] Imagen rehecha a {ancho}×{alto} (venía en {lista})"


def main(argv: list[str]) -> int:
    simular = "--simular" in argv
    for a in (a for a in argv if a != "--simular"):
        try:
            linea = unificar(Path(a), simular)
        except Exception as e:  # noqa: BLE001 — este paso nunca tumba la descarga
            linea = f"[aviso] No se revisó el tamaño de la imagen de {Path(a).name}: {e}"
        if linea:
            print(linea, flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
