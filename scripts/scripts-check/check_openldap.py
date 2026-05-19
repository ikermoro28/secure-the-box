#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import subprocess
import os
import sys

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
            sys.exit(1)

    except Exception:
        sys.exit(1)

    sys.exit(0)

if __name__ == "__main__":
    check_security()
