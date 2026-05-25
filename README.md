# Secure The Box — Plataforma CTF Defensiva

**Secure The Box** es una plataforma de entrenamiento en ciberseguridad defensiva. Mediante contenedores Docker, despliega entornos Linux intencionalmente vulnerables que el usuario debe asegurar para obtener puntos y banderas criptográficamente firmadas.

Desarrollado como **Trabajo de Fin de Máster (TFM)** por **Iker Moro** y **Guillermo Jaume**.

---

## Índice

- [Descripción](#descripción)
- [Requisitos](#requisitos)
- [Instalación](#instalación)
- [Ejecución](#ejecución)
- [Estructura del proyecto](#estructura-del-proyecto)
- [Retos disponibles](#retos-disponibles)
- [Flujo de un reto](#flujo-de-un-reto)
- [Sistema de flags](#sistema-de-flags)
- [Arquitectura técnica](#arquitectura-técnica)
- [Autores](#autores)

---

## Descripción

Secure The Box proporciona una interfaz gráfica que permite:

1. Seleccionar un reto de endurecimiento de seguridad.
2. Desplegar automáticamente un contenedor Docker con el sistema vulnerable.
3. Conectarse al contenedor mediante una terminal interactiva y corregir las vulnerabilidades.
4. Validar la corrección con un script de auditoría automatizado.
5. Recibir una bandera (FLAG) firmada con HMAC-SHA256 y registrarla en la plataforma.

Los retos cubren servicios reales: SSH, FTP, aplicaciones web PHP, LDAP, Android, Windows y routers Cisco.

---

## Requisitos

| Requisito | Versión mínima |
|-----------|---------------|
| Sistema operativo | Debian 12 / Ubuntu 22.04 o superior |
| Python | 3.10+ |
| Docker | 20.10+ |
| Docker Buildx | cualquiera |
| Conexión a internet | para el registro de flags |

El script de instalación gestiona todas las dependencias de sistema de forma automática.

---

## Instalación

Clona el repositorio y ejecuta el script de instalación con privilegios de administrador:

```bash
git clone https://github.com/gjaum/secure-the-box.git
cd secure-the-box
sudo bash setup.sh
```

El script realiza las siguientes acciones:

- Actualiza el sistema e instala dependencias APT (`python3-tk`, `python3-venv`, `docker.io`, `docker-buildx`, `openssh-server`, `nano`, `curl`).
- Crea un entorno virtual Python en `venv/` e instala las dependencias de `requirements.txt`.
- Configura los permisos de Docker para el usuario actual (`usermod`, `setfacl`).
- Crea un lanzador de escritorio (`.desktop`) para entornos GNOME/KDE.

También lo puedes descargar desde nuestra página web https://securethebox.cat, donde podrás crearte una cuenta para acceder al ranking de usuarios y ver tu progreso.

---

## Ejecución

### Desde el lanzador de escritorio

Busca el icono **Secure The Box** en el menú de aplicaciones de tu escritorio e inícialo normalmente.

### Desde la terminal

```bash
cd secure-the-box
source venv/bin/activate
python3 app.py
```

Usa esta opción para ver la salida de consola completa durante el desarrollo o la depuración.

---

## Estructura del proyecto

```
secure-the-box/
├── app.py                      # Aplicación principal (GUI CustomTkinter)
├── setup.sh                    # Script de instalación
├── requirements.txt            # Dependencias Python
├── sqlite-scripts.db           # Base de datos de retos
├── challenge_data.json         # Configuración de retos
├── logo.png                    # Icono de la aplicación
│
├── dockerfiles/                # Imágenes Docker base
│   ├── Dockerfile.debian       # Debian 13 Trixie
│   ├── Dockerfile.ubuntu       # Ubuntu 24.04
│   ├── Dockerfile.android      # Simulación Android (Ubuntu 24.04)
│   ├── Dockerfile.cisco        # Simulación router Cisco (Ubuntu 24.04)
│   ├── Dockerfile.openldap     # Servidor OpenLDAP (Ubuntu 24.04)
│   └── Dockerfile.windows      # Simulación Windows (Ubuntu 24.04)
│
├── scripts/
│   ├── flag_utils.py           # Generación y registro de flags HMAC
│   ├── scripts-config/         # Scripts de configuración de vulnerabilidades
│   │   ├── F_ssh_inseguro.sh
│   │   ├── D_ftp_ssl.sh
│   │   ├── F_proftpd_cve.sh
│   │   ├── M_webstack.sh
│   │   ├── M_webstack2.sh
│   │   ├── D_android.sh
│   │   ├── D_openldap.sh
│   │   └── D_cisco.sh
│   └── scripts-check/          # Scripts de validación de correcciones
│       ├── check_ssh_inseguro.py
│       ├── check_ftp_ssl.py
│       ├── check_proftpd_cve.py
│       ├── check_webstack.py
│       ├── check_android.py
│       ├── check_openldap.py
│       ├── check_cisco.py
│       └── check_windows.py
│
└── docs/                       # Guías educativas por reto
    ├── F_ssh_inseguro.txt
    ├── D_ftp_ssl.txt
    ├── F_proftpd_cve.txt
    ├── M_webstack.txt
    ├── D_android.txt
    ├── D_openldap.txt
    └── M_windows.txt
```

---

## Retos disponibles

Los retos se nombran con un prefijo que indica la dificultad:

- **F\_** — Fácil (1 vulnerabilidad, remediación directa)
- **M\_** — Medio (múltiples vectores o configuraciones)
- **D\_** — Difícil (servicios complejos, autenticación, CVEs reales)

| # | Nombre | Dificultad | Sistema | Vulnerabilidad |
|---|--------|-----------|---------|----------------|
| 1 | SSH Hardening | Fácil | Linux | `PermitRootLogin yes`, contraseñas vacías |
| 2 | FTP Patching | Fácil | Linux | SSL/TLS desactivado en vsFTPD |
| 3 | Web Securing | Medio | Linux | Inyección de comandos PHP (`shell_exec`) |
| 4 | FTP Securing (God Level) | Difícil | Linux | ProFTPD 1.3.5 RCE via CPFR/CPTO |
| 5 | Web Securing 2 | Medio | Linux | Vulnerabilidad web avanzada |
| 6 | Insecure Configuration | Difícil | Linux | Endurecimiento multi-servicio |
| 7 | Infected Android | Difícil | Android | Análisis de malware simulado |
| 8 | Compromised Windows | Medio | Windows | Seguridad en entorno Windows |
| 9 | Router Hardening | Difícil | Cisco | Configuración segura de router |

Cada reto incluye una guía educativa en `docs/` con los pasos de remediación recomendados.

---

## Flujo de un reto

```
1. Selección del reto en la interfaz gráfica
        |
2. [DESPLEGAR ESCENARIO]
        |
        ├─ docker build  (imagen base del Dockerfile correspondiente)
        ├─ docker run    (contenedor con el sistema vulnerable)
        └─ script-config (instala y configura la vulnerabilidad en el contenedor)
        |
3. Terminal interactiva → el usuario se conecta y aplica las correcciones
        |
4. [COMPROBAR SEGURIDAD]
        |
        └─ script-check  (audita la configuración dentro del contenedor)
                |
        ┌──────┴──────┐
      ÉXITO         FALLO
        |               |
   Genera FLAG    Mensaje de error
   Registra en   con pistas
   la plataforma
```

### Ejemplo práctico — Reto SSH

**Configuración vulnerable aplicada por `F_ssh_inseguro.sh`:**
```
PermitRootLogin yes
PermitEmptyPasswords yes
```

**Corrección esperada por el usuario:**
```bash
sudo nano /etc/ssh/sshd_config
# Cambiar PermitRootLogin yes → no
# Cambiar PermitEmptyPasswords yes → no
sudo systemctl restart sshd
```

**Validación realizada por `check_ssh_inseguro.py`:**
1. Verifica que root no tenga contraseña vacía (`passwd -S root`).
2. Extrae configuración activa con `sshd -T` y comprueba las directivas.
3. Confirma que el proceso sshd está en ejecución.
4. Compara el `mtime` del archivo de configuración con el del proceso para asegurarse de que se recargó.

---

## Sistema de flags

Las banderas tienen el formato:

```
STB-<nombre_máquina>-<timestamp>-<firma_hmac>
```

La firma se genera con **HMAC-SHA256** usando una clave compartida entre la aplicación y el servidor de la plataforma, lo que impide la falsificación de flags. Una vez generada, la flag se envía automáticamente al endpoint de registro:

```
POST https://securethebox.cat/api/v1/flags/registrar/
```

El módulo responsable es `scripts/flag_utils.py`.

---

## Arquitectura técnica

### Base de datos SQLite

La tabla `scripts` almacena la configuración de cada reto:

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `nombre_script` | TEXT | Nombre del reto |
| `nivel_dificultad` | INTEGER (1-3) | Dificultad |
| `descripcion` | TEXT | Descripción mostrada en la GUI |
| `sistema_operativo` | TEXT | SO del contenedor |
| `ruta_script` | TEXT | Script de configuración de vulnerabilidad |
| `ruta_check` | TEXT | Script de validación |
| `puntos_base` | INTEGER | Puntuación del reto |
| `ruta_dockerfile` | TEXT | Dockerfile de la imagen base |

### Gestión de contenedores

La aplicación gestiona el ciclo de vida completo de cada contenedor desde `app.py`:

- **Build:** `docker buildx build -t <imagen> -f <Dockerfile> .`
- **Run:** `docker run -d --name <contenedor> <opciones> <imagen>`
- **Exec:** `docker exec` para ejecutar los scripts de configuración y validación
- **Limpieza:** Los contenedores se eliminan automáticamente al cerrar la aplicación.

### Dependencias Python

```
customtkinter>=5.2.0   # Interfaz gráfica
requests>=2.25.1       # Comunicación con la API
```

---

## Autores

| Autor | Rol |
|-------|-----|
| **Iker Moro** | Co-autor, TFM |
| **Guillermo Jaume** | Co-autor, TFM |

Proyecto desarrollado con fines exclusivamente educativos como Trabajo de Fin de Máster.
