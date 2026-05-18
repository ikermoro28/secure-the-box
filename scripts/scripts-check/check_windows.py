#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys

# --- Configuración del sistema de FLAGS ---
FLAG_SECRET  = "c603f4cf6c4f5598a9c3593044e5aa513604d040237814fcf79d65214f6f7eca"
API_URL      = "https://securethebox.cat/api/v1/flags/registrar/"
MACHINE_SLUG = "windows"

# Importar el módulo de generación de FLAGS (está en la carpeta padre de scripts-check)
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from flag_utils import generar_y_enviar_flag

vulnerabilidades_encontradas = 0

# Comprobación 1: ¿Sigue existiendo el archivo malicioso base?
ruta_malware = "/ProgramData/sysupdate.exe"

if os.path.exists(ruta_malware):
    vulnerabilidades_encontradas += 1

# Comprobación 2: ¿Sigue existiendo la persistencia?
ruta_persistencia = "/etc/cron.d/Windows_Task_Scheduler"

if os.path.exists(ruta_persistencia):
    vulnerabilidades_encontradas += 1

# Evaluar resultado final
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
