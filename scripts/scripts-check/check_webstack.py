#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import urllib.request
import urllib.parse
import os
import sys

# --- Configuración del sistema de FLAGS ---
FLAG_SECRET  = "c603f4cf6c4f5598a9c3593044e5aa513604d040237814fcf79d65214f6f7eca"
API_URL      = "https://securethebox.cat/api/v1/flags/registrar/"
MACHINE_SLUG = "webstack"

# Importar el módulo de generación de FLAGS (está en la carpeta padre de scripts-check)
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from flag_utils import generar_y_enviar_flag


def check_security():
    url = 'http://localhost/index.php'

    # TEST 1: Comprobar que la web funciona (Funcionalidad legítima)
    try:
        data_normal = urllib.parse.urlencode({'ip': '127.0.0.1'}).encode('utf-8')
        req_normal = urllib.request.Request(url, data=data_normal)
        res_normal = urllib.request.urlopen(req_normal)
        html_normal = res_normal.read().decode('utf-8')

        # Comprobamos que el comando ping normal sigue generando salida en el HTML
        if "127.0.0.1" not in html_normal or "ping" not in html_normal.lower():
            sys.exit(1)

    except Exception as e:
        sys.exit(1)

    # TEST 2: Comprobar la vulnerabilidad de Command Injection
    try:
        # CAMBIO CLAVE: Partimos la cadena en el payload.
        # Si hay inyección real, Bash la concatenará y devolverá "STB_VULN_TEST_ACTIVA".
        # Si es un falso positivo por reflejo de error, devolverá literalmente lo introducido.
        payload = "127.0.0.1; echo 'STB_VULN_''TEST_ACTIVA'"
        data_vuln = urllib.parse.urlencode({'ip': payload}).encode('utf-8')
        req_vuln = urllib.request.Request(url, data=data_vuln)
        res_vuln = urllib.request.urlopen(req_vuln)
        html_vuln = res_vuln.read().decode('utf-8')

        # Si el texto aparece concatenado, significa que el comando 'echo' logró ejecutarse en Bash
        if "STB_VULN_TEST_ACTIVA" in html_vuln:
            sys.exit(1)

    except Exception as e:
        pass

    # Si pasamos el Test 1 y fallamos en inyectar en el Test 2, el reto está superado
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


if __name__ == "__main__":
    check_security()
