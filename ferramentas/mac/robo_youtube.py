#!/usr/bin/env python3
"""Corte City foi encerrado (02/12/2026). Esta versão final do robô se desinstala do Mac:
tira o agendamento do launchd, apaga a pasta do robô (~/.corte-city), a pasta de trabalho dele no SSD
e a chave do GitHub guardada no Keychain. Não mexe em mais nada."""
import os
import re
import shutil
import subprocess
from pathlib import Path

VERSAO = "2026-12-02-fim"
CASA = Path.home() / ".corte-city"
PLIST = Path.home() / "Library/LaunchAgents/com.cortecity.robo-youtube.plist"


def pasta_do_ssd() -> Path | None:
    """Pasta de trabalho do robô no SSD (CC_BASE do plist). Só apaga se for uma subpasta, nunca o SSD inteiro."""
    caminho = os.environ.get("CC_BASE", "")
    if not caminho and PLIST.exists():
        m = re.search(r"<key>CC_BASE</key>\s*<string>([^<]+)</string>", PLIST.read_text())
        caminho = m.group(1) if m else ""
    if not caminho:
        return None
    p = Path(caminho).resolve()
    if len(p.parts) < 4 or p.parent == Path("/Volumes") or p == Path.home():  # /Volumes/SSD/pasta no mínimo
        return None
    return p


def main():
    ssd = pasta_do_ssd()
    if ssd and ssd.is_dir():
        shutil.rmtree(ssd, ignore_errors=True)
    subprocess.run(["security", "delete-generic-password", "-s", "corte-city-github"],
                   capture_output=True)
    plist = str(PLIST)
    # descarregar o launchd mata este processo, então a limpeza final roda separada, depois de 5 s
    subprocess.Popen(["/bin/sh", "-c", f"sleep 5; launchctl unload '{plist}' 2>/dev/null; rm -f '{plist}'; "
                      f"rm -rf '{CASA}'"], start_new_session=True,
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


if __name__ == "__main__":
    main()
