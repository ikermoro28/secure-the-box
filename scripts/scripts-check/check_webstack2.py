#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import urllib.request
import urllib.parse
import os
import sys

def check_security():
    url = 'http://localhost/index.php'

    # TEST 1: Comprobar que la web funciona (Funcionalidad legítima - Login correcto)
    try:
        data_normal = urllib.parse.urlencode({
            'username': 'juan.perez',
            'password': 'juanperez123'
        }).encode('utf-8')
        req_normal = urllib.request.Request(url, data=data_normal)
        res_normal = urllib.request.urlopen(req_normal)
        html_normal = res_normal.read().decode('utf-8')

        # Comprobamos que el login exitoso redirige o carga el perfil correcto
        if "Juan Pérez" not in html_normal or "Recursos Humanos" not in html_normal:
            sys.exit(1)

    except Exception:
        sys.exit(1)

    # TEST 2: Comprobar la vulnerabilidad de SQL Injection (Bypass de Login)
    try:
        # Intentamos bypass de login usando inyección SQL en el campo de usuario
        data_vuln = urllib.parse.urlencode({
            'username': "admin' --",
            'password': 'any'
        }).encode('utf-8')
        req_vuln = urllib.request.Request(url, data=data_vuln)
        res_vuln = urllib.request.urlopen(req_vuln)
        html_vuln = res_vuln.read().decode('utf-8')

        # Si el bypass funciona, se habrá iniciado sesión como admin y saldrá su contraseña en pantalla
        if "stbAdminPassword2026!" in html_vuln or "Administrador" in html_vuln:
            sys.exit(1)

    except Exception:
        pass

    sys.exit(0)

if __name__ == "__main__":
    check_security()
