#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import subprocess
import os
import sys

# --- Configuración del sistema de FLAGS ---
FLAG_SECRET  = "c603f4cf6c4f5598a9c3593044e5aa513604d040237814fcf79d65214f6f7eca"
API_URL      = "https://securethebox.cat/api/v1/flags/registrar/"
MACHINE_SLUG = "cisco"

# Importar el módulo de generación de FLAGS (está en la carpeta padre de scripts-check)
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from flag_utils import generar_y_enviar_flag

vulnerabilidades = 0

try:
    # Extraemos el "running-config" actual del router emulado en memoria
    frr_proc = subprocess.run(["vtysh", "-c", "show running-config"], capture_output=True, text=True)
    config = frr_proc.stdout

    # Comprobación 1: Contraseñas en texto claro ("cisco")
    # Si el alumno no ha puesto "no password cisco" y "no enable password cisco", falla.
    if "password cisco" in config or "enable password cisco" in config:
        vulnerabilidades += 1

    # Comprobación 2: ¿Se configuró un "enable secret"? (Contraseña fuerte)
    # Si el alumno no ha añadido una clave cifrada de enable, falla.
    if "enable secret" not in config:
        vulnerabilidades += 1

    # Comprobación 3: Ruta estática maliciosa a una IP desconocida (192.168.66.6)
    # Si el alumno no ha hecho "no ip route 0.0.0.0/0 192.168.66.6", falla.
    if "ip route 0.0.0.0/0 192.168.66.6" in config:
        vulnerabilidades += 1

except Exception:
    # Si hay un error al conectar con la CLI del router, se considera entorno vulnerable/roto
    vulnerabilidades += 1

# Decisión final que app.py leerá de forma interna mediante el código de salida
if vulnerabilidades > 0:
    sys.exit(1)
else:
    exito, resultado = generar_y_enviar_flag(
        maquina_slug=MACHINE_SLUG,
        api_url=API_URL,
        flag_secret=FLAG_SECRET,
    )
    if exito:
        print(f"\n🏁 ¡Máquina asegurada! Tu FLAG es:\n{resultado}")
        print("Introdúcela en tu panel de la web para obtener los puntos.")
    else:
        print(f"Advertencia: no se pudo registrar la FLAG en el servidor: {resultado}")
        print("Contacta con el administrador del sistema.")
    sys.exit(0)
