"""El motor liviano de transcripción: faster-whisper (CTranslate2) en su propio entorno, sin PyTorch.

Por qué (2026-12-21, grabar reuniones desde Qillqa): `openai-whisper` arrastra PyTorch (varios GB) y en una laptop sin
tarjeta gráfica es más lento que el audio. faster-whisper usa los mismos modelos con números de 8 bits: ocupa cerca de
1 GB con el modelo «small». Vive en un entorno aparte, `$XDG_DATA_HOME/raphi/whisper` (o `RAPHI_WHISPER_DIR`), para no
tocar el del sistema ni el de quien monta Raphi (la API de Qillqa corre con el suyo):

    python3 -m venv ~/.local/share/raphi/whisper
    ~/.local/share/raphi/whisper/bin/pip install faster-whisper

Dos usos del mismo archivo:

- importado por el resto del backend: `python_liviano()` dice con qué Python se corre, o None si no está instalado;
- ejecutado por ese Python con los mismos argumentos que la CLI `whisper`: transcribe y escribe los mismos archivos
  (txt, srt, vtt, tsv, json). Imprime «AVANCE 0.42» para que quien lo lanzó muestre cuánto falta.

El audio nunca sale de la máquina. La red solo se usa para bajar el modelo la primera vez (a `modelos/` del entorno).
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path


def carpeta() -> Path:
    base = os.environ.get("RAPHI_WHISPER_DIR")
    if base:
        return Path(base).expanduser()
    return Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local" / "share") / "raphi" / "whisper"


def python_liviano() -> Path | None:
    """El Python del entorno liviano, si está completo (con faster-whisper dentro)."""
    python = carpeta() / "bin" / "python"
    if python.exists() and any(carpeta().glob("lib/python*/site-packages/faster_whisper")):
        return python
    return None


# --- las salidas, con el formato de la CLI `whisper` -----------------------------------------------------------


def marca(segundos: float, coma: str = ",", horas: bool = True) -> str:
    ms = max(0, round(segundos * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return (f"{h:02d}:" if horas or h else "") + f"{m:02d}:{s:02d}{coma}{ms:03d}"


def escribir(segmentos: list[dict], formato: str, idioma: str) -> str:
    """El contenido de un formato. Pura."""
    if formato == "txt":
        return "".join(f"{s['text'].strip()}\n" for s in segmentos)
    if formato == "srt":
        return "".join(f"{i}\n{marca(s['start'])} --> {marca(s['end'])}\n{s['text'].strip().replace('-->', '->')}\n\n"
                       for i, s in enumerate(segmentos, 1))
    if formato == "vtt":
        return "WEBVTT\n\n" + "".join(f"{marca(s['start'], '.', False)} --> {marca(s['end'], '.', False)}\n"
                                       f"{s['text'].strip().replace('-->', '->')}\n\n" for s in segmentos)
    if formato == "tsv":
        return "start\tend\ttext\n" + "".join(f"{round(1000 * s['start'])}\t{round(1000 * s['end'])}\t"
                                               f"{s['text'].strip().replace(chr(9), ' ')}\n" for s in segmentos)
    if formato == "json":
        return json.dumps({"text": "".join(s["text"] for s in segmentos), "segments": segmentos, "language": idioma},
                          ensure_ascii=False)
    raise ValueError(formato)


FORMATOS = ("txt", "vtt", "srt", "tsv", "json")
MUESTREO = 16_000


def leer_audio(ruta: Path):
    """El audio en mono a 16 kHz, con el ffmpeg que Raphi ya usa. faster-whisper lo leería con PyAV, que cambia su API entre
    versiones (la 19.1 ya no admite un argumento que él usa, y no abría ningún archivo): así no se depende de cuál se instaló."""
    import numpy

    crudo = subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-i", str(ruta), "-vn", "-ac", "1", "-ar", str(MUESTREO),
                            "-f", "s16le", "-"], stdout=subprocess.PIPE, check=True).stdout
    return numpy.frombuffer(crudo, numpy.int16).astype(numpy.float32) / 32768.0


def main(argumentos: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="faster-whisper con los argumentos de la CLI whisper")
    p.add_argument("audio", type=Path)
    p.add_argument("--model", default="small")
    p.add_argument("--task", default="transcribe", choices=("transcribe", "translate"))
    p.add_argument("--language")
    p.add_argument("--output_dir", type=Path, default=Path("."))
    p.add_argument("--output_format", default="all", choices=(*FORMATOS, "all"))
    a = p.parse_args(argumentos)

    os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")
    try:
        os.nice(10)          # la laptop es también el servidor: transcribir cede el paso a quien está trabajando
    except OSError:
        pass
    from faster_whisper import WhisperModel

    hilos = int(os.environ.get("RAPHI_WHISPER_HILOS") or max(1, (os.cpu_count() or 2) // 2))
    opciones = {"device": "cpu", "compute_type": "int8", "cpu_threads": hilos,
                "download_root": str(carpeta() / "modelos")}
    try:
        modelo = WhisperModel(a.model, local_files_only=True, **opciones)      # ya bajado: sin tocar la red
    except Exception:  # noqa: BLE001  el modelo no está: se baja una vez
        print(f"Bajando el modelo «{a.model}» (solo la primera vez)…", file=sys.stderr, flush=True)
        modelo = WhisperModel(a.model, **opciones)

    # vad_filter: se salta los silencios (una reunión tiene muchos, y ahí Whisper inventa frases).
    # condition_on_previous_text=False: un error no se arrastra ni se repite en bucle el resto del audio.
    partes, info = modelo.transcribe(leer_audio(a.audio), language=a.language, task=a.task, vad_filter=True,
                                     condition_on_previous_text=False)
    segmentos: list[dict] = []
    for s in partes:
        segmentos.append({"id": len(segmentos), "start": round(s.start, 3), "end": round(s.end, 3), "text": s.text,
                          "avg_logprob": round(s.avg_logprob, 4), "no_speech_prob": round(s.no_speech_prob, 4)})
        if info.duration:
            print(f"AVANCE {min(1.0, s.end / info.duration):.3f}", flush=True)
    a.output_dir.mkdir(parents=True, exist_ok=True)
    for formato in FORMATOS if a.output_format == "all" else (a.output_format,):
        (a.output_dir / f"{a.audio.stem}.{formato}").write_text(escribir(segmentos, formato, info.language), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
