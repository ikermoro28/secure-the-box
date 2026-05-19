#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import urllib.request
import urllib.parse
import os
import sys

def check_security():
    url = 'http://localhost/index.php'

    # TEST 1: Comprobar que la web funciona (Funcionalidad legítima)
    try:
        data_normal = urllib.parse.urlencode({'q': 'Juan'}).encode('utf-8')
        req_normal = urllib.request.Request(url, data=data_normal)
        res_normal = urllib.request.urlopen(req_normal)
        html_normal = res_normal.read().decode('utf-8')

        # Comprobamos que la consulta normal sigue generando salida en el HTML
        if "Juan Pérez" not in html_normal or "Recursos Humanos" not in html_normal:
            sys.exit(1)

    except Exception:
        sys.exit(1)

    # TEST 2: Comprobar la vulnerabilidad de SQL Injection
    try:
        # Enviamos un payload UNION para extraer la contraseña de admin
        payload = "' UNION SELECT password, '2', '3', 4, '5' FROM employees WHERE username='admin"
        data_vuln = urllib.parse.urlencode({'q': payload}).encode('utf-8')
        req_vuln = urllib.request.Request(url, data=data_vuln)
        res_vuln = urllib.request.urlopen(req_vuln)
        html_vuln = res_vuln.read().decode('utf-8')

        # Si encontramos la contraseña del administrador en los resultados, la inyección sigue activa
        if "stbAdminPassword2026!" in html_vuln:
            sys.exit(1)

    except Exception:
        pass

    sys.exit(0)

if __name__ == "__main__":
    check_security()
