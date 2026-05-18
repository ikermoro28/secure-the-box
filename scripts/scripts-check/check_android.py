#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
import re

# --- Configuración del sistema de FLAGS ---
FLAG_SECRET  = "c603f4cf6c4f5598a9c3593044e5aa513604d040237814fcf79d65214f6f7eca"
API_URL      = "https://securethebox.cat/api/v1/flags/registrar/"
MACHINE_SLUG = "android"

# Importar el módulo de generación de FLAGS (está en la carpeta padre de scripts-check)
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from flag_utils import generar_y_enviar_flag

vulnerabilidades_encontradas = 0

# =========================================================
# COMPROBACIÓN 1
# ¿ADB sigue habilitado?
# =========================================================

settings_file = "/opt/case/filesystem/settings_global.xml"

try:
    with open(settings_file, "r") as f:
        contenido = f.read().lower()

    if 'name="adb_enabled" value="1"' in contenido:
        vulnerabilidades_encontradas += 1

    if 'name="adb_wifi_enabled" value="1"' in contenido:
        vulnerabilidades_encontradas += 1

except Exception:
    vulnerabilidades_encontradas += 1

# =========================================================
# COMPROBACIÓN 2
# ¿Sigue existiendo el malware?
# =========================================================

malware_path = "/opt/case/filesystem/data/app/com.system.update"

if os.path.exists(malware_path):
    vulnerabilidades_encontradas += 1

# =========================================================
# COMPROBACIÓN 3
# IOC REPORT
# =========================================================

usuarios_home = [
    d for d in os.listdir("/home")
    if os.path.isdir(os.path.join("/home", d))
]

ioc_ok = False

for usuario in usuarios_home:

    report_path = f"/home/{usuario}/ioc-report.txt"

    if not os.path.exists(report_path):
        continue

    try:
        with open(report_path, "r") as f:
            contenido = f.read().lower()

        ip_ok = "185.220.101.44" in contenido
        dominio_ok = "api.sync-cloud.com" in contenido
        paquete_ok = "com.system.update" in contenido

        if ip_ok and dominio_ok and paquete_ok:
            ioc_ok = True
            break

    except Exception:
        pass

if not ioc_ok:
    vulnerabilidades_encontradas += 1

# =========================================================
# RESULTADO FINAL
# =========================================================

if vulnerabilidades_encontradas > 0:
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
