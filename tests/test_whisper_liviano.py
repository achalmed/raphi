"""El motor liviano de transcripción (faster-whisper en su entorno aparte, 2026-12-21). Sin red ni modelo: se comprueba
cuándo se elige, que escribe lo mismo que la CLI `whisper` y que cancelar detiene también al programa que lanzó el backend."""
from __future__ import annotations

import importlib.util
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

import pytest

from raphi.motor import base, utiles
from raphi.motor.audio_video import TRANSCRIPTOR

ARCHIVO = TRANSCRIPTOR.parent / "lib" / "motor_liviano.py"
SEGMENTOS = [{"id": 0, "start": 0.0, "end": 2.5, "text": " Buenos días."},
             {"id": 1, "start": 3661.0, "end": 3662.04, "text": " Empezamos --> ya."}]


@pytest.fixture
def liviano():
    espec = importlib.util.spec_from_file_location("motor_liviano", ARCHIVO)
    modulo = importlib.util.module_from_spec(espec)
    espec.loader.exec_module(modulo)
    return modulo


def _entorno_falso(carpeta: Path) -> Path:
    (carpeta / "bin").mkdir(parents=True)
    (carpeta / "bin" / "python").symlink_to(sys.executable)
    return carpeta


def test_el_motor_y_el_backend_eligen_lo_mismo(tmp_path, monkeypatch, liviano):
    monkeypatch.setenv("RAPHI_WHISPER_DIR", str(tmp_path / "w"))
    assert liviano.python_liviano() is None and base.whisper_liviano() is None
    carpeta = _entorno_falso(tmp_path / "w")
    assert liviano.python_liviano() is None and base.whisper_liviano() is None      # a medio instalar: no vale
    (carpeta / "lib" / "python3.14" / "site-packages" / "faster_whisper").mkdir(parents=True)
    assert liviano.python_liviano() == base.whisper_liviano() == carpeta / "bin" / "python"
    assert base.ruta_programa("whisper")                                            # la operación ya no dice que falta


def test_escribe_los_formatos_de_whisper(liviano):
    assert liviano.escribir(SEGMENTOS, "txt", "es") == "Buenos días.\nEmpezamos --> ya.\n"
    assert liviano.escribir(SEGMENTOS, "srt", "es").startswith("1\n00:00:00,000 --> 00:00:02,500\nBuenos días.\n\n2\n01:01:01,000 --> ")
    assert "Empezamos -> ya." in liviano.escribir(SEGMENTOS, "srt", "es")           # «-->» rompería el subtítulo
    assert "00:00.000 --> 00:02.500" in liviano.escribir(SEGMENTOS, "vtt", "es")
    assert liviano.escribir(SEGMENTOS, "tsv", "es").splitlines()[1] == "0\t2500\tBuenos días."
    assert json.loads(liviano.escribir(SEGMENTOS, "json", "es"))["segments"][1]["start"] == 3661.0


@pytest.mark.skipif(os.name == "nt", reason="grupos de procesos de POSIX")
def test_cancelar_detiene_tambien_al_nieto(tmp_path):
    testigo = tmp_path / "pid"
    guion = f"import subprocess,sys,time; p=subprocess.Popen(['sleep','60']); open({str(testigo)!r},'w').write(str(p.pid)); print('listo',flush=True); time.sleep(60)"

    def al_leer(linea):
        raise base.Cancelado("Cancelado.")

    with pytest.raises(base.Cancelado):
        utiles.correr_en_vivo([sys.executable, "-c", guion], al_leer)
    nieto = int(testigo.read_text())
    for _ in range(50):
        try:
            if Path(f"/proc/{nieto}/stat").read_text().rsplit(")", 1)[1].split()[0] == "Z":
                return
        except (FileNotFoundError, ProcessLookupError):       # ya no está: es lo que se quería
            return
        time.sleep(0.05)
    pytest.fail("El programa que lanzó el backend siguió corriendo.")


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="falta ffmpeg")
def test_lee_el_audio_con_ffmpeg_a_16_khz(tmp_path, liviano):
    numpy = pytest.importorskip("numpy")
    ruta = tmp_path / "tono.m4a"
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "sine=440:duration=2:sample_rate=48000", "-ac", "2", str(ruta)], check=True)
    muestras = liviano.leer_audio(ruta)
    assert muestras.dtype == numpy.float32 and abs(len(muestras) - 32_000) < 2_000 and 0.05 < abs(muestras).max() <= 1
    (tmp_path / "roto.m4a").write_bytes(b"nada")
    with pytest.raises(subprocess.CalledProcessError):
        liviano.leer_audio(tmp_path / "roto.m4a")
