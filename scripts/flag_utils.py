#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
flag_utils.py  —  Generación y envío de FLAGS para Secure The Box
==================================================================
Uso desde un script de check:

    from flag_utils import generar_y_enviar_flag

    exito, mensaje = generar_y_enviar_flag(
        maquina_slug="ssh_inseguro",
        api_url="https://securethebox.cat/api/v1/flags/registrar/",
        flag_secret="el-mismo-secreto-que-en-el-servidor",
    )
    if exito:
        print(f"FLAG: {mensaje}")   # Mostrar al usuario
    else:
        print(f"Error: {mensaje}")

El FLAG_SECRET debe coincidir exactamente con el valor de FLAG_SECRET
definido en el .env del servidor web.
"""

import hmac
import hashlib
import time
import urllib.request
import urllib.error
import json


def _generar_token(maquina_slug: str, flag_secret: str) -> str:
    """
    Genera un token con formato:  STB-<maquina_slug>-<timestamp_unix>-<hmac_sha256>

    - maquina_slug: nombre corto de la máquina, sin espacios (ej. 'ssh_inseguro')
    - flag_secret:  secreto compartido con el servidor web
    """
    ts = str(int(time.time()))
    mensaje = f"{maquina_slug}-{ts}".encode()
    firma = hmac.new(flag_secret.encode(), mensaje, hashlib.sha256).hexdigest()
    return f"STB-{maquina_slug}-{ts}-{firma}"


def generar_y_enviar_flag(
    maquina_slug: str,
    api_url: str,
    flag_secret: str,
    timeout: int = 10,
) -> tuple[bool, str]:
    """
    Genera una FLAG firmada, la registra en el servidor y devuelve
    (True, token) si todo fue bien, o (False, mensaje_error) si algo falló.

    Parámetros
    ----------
    maquina_slug : str
        Nombre exacto de la máquina tal como está registrada en la BD web.
    api_url : str
        URL completa del endpoint de registro, ej:
        'https://securethebox.cat/api/v1/flags/registrar/'
    flag_secret : str
        Secreto compartido con el servidor (valor de FLAG_SECRET en .env).
    timeout : int
        Segundos de espera máxima para la petición HTTP.
    """
    token = _generar_token(maquina_slug, flag_secret)

    payload = json.dumps({
        "flag":    token,
        "maquina": maquina_slug,
    }).encode("utf-8")

    req = urllib.request.Request(
        api_url,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = json.loads(resp.read().decode())
            if body.get("status") == "success":
                return True, token
            return False, body.get("message", "Respuesta inesperada del servidor")

    except urllib.error.HTTPError as e:
        try:
            body = json.loads(e.read().decode())
            return False, body.get("message", f"HTTP {e.code}")
        except Exception:
            return False, f"HTTP {e.code}"

    except urllib.error.URLError as e:
        return False, f"No se pudo conectar con el servidor: {e.reason}"

    except Exception as e:
        return False, f"Error inesperado: {e}"
