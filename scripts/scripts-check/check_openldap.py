#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import subprocess
import os
import sys

# --- Configuración del sistema de FLAGS ---
FLAG_SECRET  = "c603f4cf6c4f5598a9c3593044e5aa513604d040237814fcf79d65214f6f7eca"
API_URL      = "https://securethebox.cat/api/v1/flags/registrar/"
MACHINE_SLUG = "openldap"

# Importar el módulo de generación de FLAGS (está en la carpeta padre de scripts-check)
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from flag_utils import generar_y_enviar_flag


def check_security():
    try:
        # Intentamos hacer una conexión anónima al servidor LDAP (-x indica bind simple sin credenciales)
        result = subprocess.run(
            ["ldapwhoami", "-x", "-H", "ldap://localhost"],
            capture_output=True,
            text=True,
            timeout=5
        )

        # Si el comando tiene éxito y el servidor acepta la conexión
        if result.returncode == 0 and "anonymous" in result.stdout.lower():
            print("VULNERABLE: El servidor permite conexiones anónimas (Anonymous Bind). Fuga de datos activa.")
            sys.exit(1)

        # Si el servidor rechaza la conexión exigiendo autenticación
        elif "inappropriate authentication" in result.stderr.lower() or result.returncode != 0:
            print("SEGURO: Conexiones anónimas bloqueadas. El directorio exige autenticación.")
        else:
            # Fallback de seguridad si responde otra cosa rara tras securizar
            print("SEGURO: Las conexiones anónimas parecen estar bloqueadas.")

    except Exception as e:
        print(f"ERROR CRÍTICO: No se pudo ejecutar el test de LDAP: {e}")
        sys.exit(1)

    # ¡Máquina asegurada! Generar y enviar FLAG al servidor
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
