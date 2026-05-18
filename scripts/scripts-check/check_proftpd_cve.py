#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import socket
import os

# --- Configuración del sistema de FLAGS ---
FLAG_SECRET  = "c603f4cf6c4f5598a9c3593044e5aa513604d040237814fcf79d65214f6f7eca"
API_URL      = "https://securethebox.cat/api/v1/flags/registrar/"
MACHINE_SLUG = "proftpd_cve"

# Importar el módulo de generación de FLAGS (está en la carpeta padre de scripts-check)
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from flag_utils import generar_y_enviar_flag

vulnerabilidades_encontradas = 0

# Comprobación: Banner de ProFTPD y Explotación
sock_21 = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
sock_21.settimeout(2)
try:
    if sock_21.connect_ex(('127.0.0.1', 21)) == 0:
        banner = sock_21.recv(1024).decode()

        # ¿Sigue el banner de la versión 1.3.5 vulnerable?
        if "ProFTPD 1.3.5" in banner:
            vulnerabilidades_encontradas += 1

            # Intentamos explotar la vulnerabilidad de copia
            sock_21.send(b"SITE CPFR /etc/passwd\r\n")
            resp1 = sock_21.recv(1024).decode()
            sock_21.send(b"SITE CPTO /var/www/html/shell.php\r\n")
            resp2 = sock_21.recv(1024).decode()

            if "250 Copy successful" in resp2:
                vulnerabilidades_encontradas += 1
    else:
        vulnerabilidades_encontradas += 1
except Exception:
    vulnerabilidades_encontradas += 1
finally:
    sock_21.close()

# Evaluación final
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
