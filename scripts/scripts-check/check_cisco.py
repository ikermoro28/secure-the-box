#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import subprocess
import os
import sys

vulnerabilidades = 0

try:
    # Extraemos el "running-config" actual del router emulado en memoria
    frr_proc = subprocess.run(["vtysh", "-c", "show running-config"], capture_output=True, text=True)
    config = frr_proc.stdout

    # Comprobación 1: Contraseñas en texto claro ("cisco")
    if "password cisco" in config or "enable password cisco" in config:
        vulnerabilidades += 1

    # Comprobación 2: ¿Se configuró un "enable secret"? (Contraseña fuerte)
    if "enable secret" not in config:
        vulnerabilidades += 1

    # Comprobación 3: Ruta estática maliciosa a una IP desconocida (192.168.66.6)
    if "ip route 0.0.0.0/0 192.168.66.6" in config:
        vulnerabilidades += 1

except Exception:
    vulnerabilidades += 1

# Decisión final
if vulnerabilidades > 0:
    sys.exit(1)
else:
    sys.exit(0)
