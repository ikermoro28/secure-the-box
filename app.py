import customtkinter as ctk
import tkinter as tk
import os
import sys
import subprocess
import threading
import sqlite3
import json
import time
import uuid
import hmac
import hashlib
import requests

# Apariencia global
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# Colores etiquetas de dificultad
DIFICULTAD_COLORS = {
    '1': '#28a745',  # Fácil
    '2': '#fd7e14',  # Media
    '3': '#dc3545',  # Difícil
    'fácil': '#28a745',
    'media': '#fd7e14',
    'difícil': '#dc3545'
}

class CustomConfirmDialog(ctk.CTkToplevel):
    def __init__(self, parent, title, message, callback):
        super().__init__(parent)
        self.title(title)
        self.geometry("400x200")
        self.callback = callback
        self.transient(parent)
        self.grab_set()
        
        self.label = ctk.CTkLabel(self, text=message, wraplength=350, font=ctk.CTkFont(size=14))
        self.label.pack(pady=30)

        self.btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.btn_frame.pack(pady=10)

        self.btn_yes = ctk.CTkButton(self.btn_frame, text="Sí, salir", fg_color="#a51f1f", 
                                    hover_color="#701414", width=120, command=self.confirm)
        self.btn_yes.grid(row=0, column=0, padx=15)

        self.btn_no = ctk.CTkButton(self.btn_frame, text="Cancelar", width=120, command=self.destroy)
        self.btn_no.grid(row=0, column=1, padx=15)

    def confirm(self):
        self.callback()
        self.destroy()

class FlagPopupDialog(ctk.CTkToplevel):
    def __init__(self, parent, flag, callback):
        super().__init__(parent)
        self.title("🚩 ¡Reto Completado!")
        self.geometry("550x320")
        self.callback = callback
        self.transient(parent)
        self.grab_set()
        
        # Centrar la ventana respecto al padre
        self.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width() // 2) - (self.winfo_width() // 2)
        y = parent.winfo_y() + (parent.winfo_height() // 2) - (self.winfo_height() // 2)
        self.geometry(f"+{x}+{y}")

        self.protocol("WM_DELETE_WINDOW", self.on_close)

        # Contenedor principal
        main_frame = ctk.CTkFrame(self, fg_color="transparent")
        main_frame.pack(fill="both", expand=True, padx=25, pady=25)

        # Título
        self.title_label = ctk.CTkLabel(
            main_frame, 
            text="SISTEMA ASEGURADO CON ÉXITO", 
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color="#28a745"
        )
        self.title_label.pack(pady=(0, 15))

        # Mensaje descriptivo
        self.desc_label = ctk.CTkLabel(
            main_frame,
            text="Has corregido las vulnerabilidades del sistema.\nAquí tienes tu FLAG:",
            font=ctk.CTkFont(size=14),
            justify="center"
        )
        self.desc_label.pack(pady=(0, 10))

        self.flag_val = flag

        # Contenedor horizontal para la entrada de la FLAG y el botón de copiar
        flag_container = ctk.CTkFrame(main_frame, fg_color="transparent")
        flag_container.pack(pady=10)

        # Entrada para copiar la FLAG
        self.flag_entry = ctk.CTkEntry(
            flag_container,
            width=380,
            height=40,
            justify="center",
            font=ctk.CTkFont(family="Consolas", size=14, weight="bold"),
            text_color="#7FDE62",
            fg_color="#111111",
            border_color="#333333"
        )
        self.flag_entry.insert(0, flag)
        self.flag_entry.configure(state="readonly")
        self.flag_entry.pack(side="left", padx=(0, 10))

        # Botón de Copiar (Icono minimalista)
        self.btn_copy = ctk.CTkButton(
            flag_container,
            text="⧉",
            width=40,
            height=40,
            font=ctk.CTkFont(size=18),
            fg_color="transparent",
            text_color="white",
            hover_color="#333333",
            command=self.copy_flag
        )
        self.btn_copy.pack(side="left")

        # Instrucción sobre la web
        self.web_label = ctk.CTkLabel(
            main_frame,
            text="Copia la FLAG y valídala en tu dashbord de la página web.",
            font=ctk.CTkFont(size=12, slant="italic"),
            text_color="#aaa"
        )
        self.web_label.pack(pady=(0, 15))

        # Botón Aceptar
        self.btn_close = ctk.CTkButton(
            main_frame,
            text="Listo",
            width=200,
            height=35,
            font=ctk.CTkFont(weight="bold"),
            command=self.on_close
        )
        self.btn_close.pack()

    def copy_flag(self):
        self.clipboard_clear()
        self.clipboard_append(self.flag_val)
        self.update()
        
        self.btn_copy.configure(text="✓", text_color="#28a745")
        self.after(1500, lambda: self.btn_copy.configure(text="⧉", text_color="white"))

    def on_close(self):
        if hasattr(self, '_closed') and self._closed:
            return
        self._closed = True
        self.destroy()
        if self.callback:
            self.callback()

class SecureTheBoxApp(ctk.CTk):
    def __init__(self):
        super().__init__(className="Secure The Box") 
        self.puntuacion_base_actual = 0  
        self.start_time = 0             
        self.title("Secure The Box - Defensive CTF Trainer")
        self.geometry("850x800") 
        try:
            # Asegúrate de que logo.png esté en la misma carpeta que app.py
            icono = tk.PhotoImage(file="logo.png")
            # El "True" hace que el icono se aplique también a ventanas secundarias
            self.iconphoto(True, icono)
        except Exception as e:
            print(f"Error al cargar el icono: {e}")

        self.protocol("WM_DELETE_WINDOW", self.on_closing)

        # Variables de estado
        self.reto_seleccionado_id = ctk.IntVar(value=-1)
        self.datos_retos = {} 
        self.tarjetas_retos = {} 
        
        self.container_running = False
        self.nombre_contenedor = "maquina_reto"
        self.ruta_check_actual = None
        self.usuario_terminal_actual = "root"
        self._terminal_proc = None
        self._terminal_win_title = None

        self.setup_ui()

    def setup_ui(self):
        self.label_title = ctk.CTkLabel(self, text="🛡️ SECURE THE BOX", font=ctk.CTkFont(size=24, weight="bold"))
        self.label_title.pack(pady=15)

        self.frame_lista_container = ctk.CTkFrame(self)
        self.frame_lista_container.pack(pady=5, padx=20, fill="both", expand=True)
        
        ctk.CTkLabel(self.frame_lista_container, text="MÁQUINAS DISPONIBLES:", font=ctk.CTkFont(weight="bold")).pack(pady=5)
        
        self.frame_lista = ctk.CTkScrollableFrame(self.frame_lista_container)
        self.frame_lista.pack(pady=5, padx=10, fill="both", expand=True)
        
        # --- AHORA SON 3 COLUMNAS PARA QUE SEAN MÁS PEQUEÑAS ---
        self.frame_lista.grid_columnconfigure(0, weight=1, uniform="grupo1")
        self.frame_lista.grid_columnconfigure(1, weight=1, uniform="grupo1")
        self.frame_lista.grid_columnconfigure(2, weight=1, uniform="grupo1")

        self.cargar_lista_retos()

        # Frame exterior que simula el borde del terminal
        self.frame_log = ctk.CTkFrame(self, fg_color="#1d1e1e", corner_radius=6,
                                      border_width=2, border_color="#3d3d3d")
        self.frame_log.pack(pady=10, padx=20, fill="x")

        # Fila superior con etiqueta a la izquierda y botón limpiar a la derecha
        header_log = ctk.CTkFrame(self.frame_log, fg_color="transparent")
        header_log.pack(fill="x", padx=4, pady=(8, 0))
        ctk.CTkLabel(
            header_log, text="TERMINAL",
            text_color="#7FDE62", font=ctk.CTkFont(size=12, weight="bold")
        ).pack(side="left", padx=(6, 0))
        self.btn_limpiar = ctk.CTkButton(
            header_log, text="limpiar",
            fg_color="transparent", hover_color="#2e2e2e",
            text_color="white", font=ctk.CTkFont(size=12),
            width=60, height=18, command=self.limpiar_log
        )
        self.btn_limpiar.pack(side="right")

        self.textbox_log = ctk.CTkTextbox(self.frame_log, height=140, font=("Consolas", 12),
                                          fg_color="transparent", border_width=0)
        self.textbox_log.pack(fill="x", padx=4, pady=(0, 4))
        self.textbox_log.configure(state="disabled")
        self.log("Sistema iniciado. Selecciona una máquina y despliega el escenario...")

        self.progress_bar = ctk.CTkProgressBar(self, mode="determinate", height=8,
                                               progress_color="#7FDE62")
        self.progress_bar.set(0)
        self.progress_bar.pack(pady=(0, 5), padx=20, fill="x")
        self.progress_bar.pack_forget()
        self._progress_running = False

        self.frame_buttons = ctk.CTkFrame(self, fg_color="transparent")
        self.frame_buttons.pack(pady=15)

        self.btn_launch = ctk.CTkButton(self.frame_buttons, text="🚀 DESPLEGAR ESCENARIO", width=220,
                                        command=self.start_launch_thread, font=ctk.CTkFont(weight="bold", size=14))
        self.btn_launch.grid(row=0, column=0, padx=10)

        self.btn_stop = ctk.CTkButton(self.frame_buttons, text="⏹ DETENER RETO", width=220,
                                      command=self.show_inline_confirmation, fg_color="#a51f1f",
                                      hover_color="#701414", font=ctk.CTkFont(weight="bold", size=14), state="disabled")
        self.btn_stop.grid(row=0, column=1, padx=10)

        self.btn_check = ctk.CTkButton(self.frame_buttons, text="✅ COMPROBAR SEGURIDAD", width=220,
                                      command=self.start_check_thread, fg_color="#28a745",
                                      hover_color="#218838", text_color="white", font=ctk.CTkFont(weight="bold", size=14))

        self.btn_terminal = ctk.CTkButton(self.frame_buttons, text="ABRIR TERMINAL", width=220,
                                          command=self.abrir_terminal, fg_color="#1f538d",
                                          hover_color="#163d6b", font=ctk.CTkFont(weight="bold", size=14))

        self.btn_confirm_yes = ctk.CTkButton(self.frame_buttons, text="⚠️ SÍ, DESTRUIR", command=self.execute_stop,
                                             fg_color="#a51f1f", hover_color="#701414", font=ctk.CTkFont(weight="bold", size=14))
        self.btn_confirm_no = ctk.CTkButton(self.frame_buttons, text="Cancelar", command=self.hide_inline_confirmation, font=ctk.CTkFont(weight="bold", size=14))

    def cargar_lista_retos(self):
        try:
            conexion = sqlite3.connect('sqlite-scripts.db')
            cursor = conexion.cursor()

            cursor.execute("""
                SELECT rowid, nombre_script, nivel_dificultad, descripcion,
                       sistema_operativo, ruta_script, ruta_check,
                       puntos_base, ruta_dockerfile
                FROM scripts
            """)

            retos = cursor.fetchall()
            conexion.close()

            # Ordenar por dificultad y luego por puntos de menos a más
            def obtener_clave_ordenacion(reto):
                dif = str(reto[2]).lower()
                if dif in ['1', 'fácil', 'facil']:
                    peso_dif = 1
                elif dif in ['2', 'media', 'medio']:
                    peso_dif = 2
                elif dif in ['3', 'difícil', 'dificil']:
                    peso_dif = 3
                else:
                    peso_dif = 4
                puntos = reto[7] if reto[7] is not None else 0
                return (peso_dif, puntos)

            retos.sort(key=obtener_clave_ordenacion)

            for index, reto in enumerate(retos):
                r_id, nombre_s, dif, desc, sistema_operativo, r_script, r_check, puntos, r_docker = reto
                self.datos_retos[r_id] = reto
                
                dif = str(dif)
                texto_dif = "FÁCIL" if dif.lower() in ['1', 'fácil'] else "MEDIA" if dif.lower() in ['2', 'media'] else "DIFÍCIL" if dif.lower() in ['3', 'difícil'] else dif.upper()
                color_dif = DIFICULTAD_COLORS.get(dif.lower(), '#cccccc') 

                # TARJETA: Borde más grueso (border_width=2)
                card = ctk.CTkFrame(self.frame_lista, fg_color="#1a1a1a", corner_radius=10, border_width=3, border_color="#333333")
                
                fila = index // 3
                columna = index % 3
                card.grid(row=fila, column=columna, pady=8, padx=8, sticky="nsew")
                self.tarjetas_retos[r_id] = card 

                # Título con fuente un poco más grande y gruesa
                title_label = ctk.CTkLabel(card, text=nombre_s, anchor="w", font=ctk.CTkFont(size=16, weight="bold"))
                title_label.pack(fill="x", padx=12, pady=(15, 5))

                # Descripción
                desc_label = ctk.CTkLabel(
                    card,
                    text=desc,
                    anchor="nw",
                    justify="left",
                    text_color="#aaaaaa",
                    wraplength=210,
                    font=ctk.CTkFont(size=14)
                )
                desc_label.pack(fill="both", expand=True, padx=12, pady=(0, 5))

                # Sistema operativo debajo de la descripción
                so_label = ctk.CTkLabel(
                    card,
                    text=f"🖥️ {sistema_operativo}",
                    anchor="w",
                    justify="left",
                    text_color="#7FDE62",
                    font=ctk.CTkFont(size=13, weight="bold")
                )
                so_label.pack(fill="x", padx=12, pady=(0, 10))

                ctk.CTkFrame(card, height=1, fg_color="#333333").pack(fill="x", padx=12, pady=(0, 10))
                
                # FOOTER: Contendrá Dificultad a la Izquierda y Puntos a la Derecha
                footer_frame = ctk.CTkFrame(card, fg_color="transparent")
                footer_frame.pack(fill="x", padx=12, pady=(0, 12))
                
                # ETIQUETA DIFICULTAD
                diff_label_frame = ctk.CTkFrame(footer_frame, border_color=color_dif, border_width=0, fg_color="transparent", corner_radius=5)
                diff_label_frame.pack(side="left")

                ctk.CTkLabel(
                    diff_label_frame,
                    text=texto_dif,
                    text_color=color_dif,
                    font=ctk.CTkFont(size=13, weight="bold")
                ).pack(padx=0, pady=3)
                
                # PUNTOS
                ctk.CTkLabel(
                    footer_frame,
                    text=f"{puntos} PTS",
                    text_color=color_dif,
                    font=ctk.CTkFont(size=13, weight="bold")
                ).pack(side="right")

                self.bind_recursion(card, r_id)

        except Exception as e:
            self.log(f"Error al cargar retos: {e}")

    def bind_recursion(self, widget, r_id):
        widget.bind("<Button-1>", lambda event, rid=r_id: self.seleccionar_reto(rid))
        for child in widget.winfo_children():
            self.bind_recursion(child, r_id)

    def seleccionar_reto(self, r_id):
        self.reto_seleccionado_id.set(r_id)
        for card in self.tarjetas_retos.values():
            card.configure(fg_color="#1a1a1a", border_color="#333333")

        selected_card = self.tarjetas_retos[r_id]
        reto_info = self.datos_retos[r_id]
        dif = str(reto_info[2]) 
        color_dif = DIFICULTAD_COLORS.get(dif.lower(), '#337ab7') 

        selected_card.configure(fg_color="#252525", border_color=color_dif)
        self.log(f"Máquina seleccionada: {reto_info[1]}")

    def log(self, message):
        # self.after(0, ...) envía la tarea al hilo principal de la GUI de forma segura
        self.after(0, self._safe_log, message)

    def _safe_log(self, message):
        self.textbox_log.configure(state="normal")      
        self.textbox_log.insert("end", f">>> {message}\n")
        self.textbox_log.see("end")
        self.textbox_log.configure(state="disabled")

    def show_inline_confirmation(self):
        self.btn_launch.grid_remove()
        self.btn_stop.grid_remove()
        self.btn_check.grid_remove()
        self.btn_terminal.grid_remove()
        self.btn_confirm_yes.grid(row=0, column=0, padx=10)
        self.btn_confirm_no.grid(row=0, column=1, padx=10)
        self.log("¿Estás seguro de que quieres destruir el entorno?")

    def hide_inline_confirmation(self):
        self.btn_confirm_yes.grid_remove()
        self.btn_confirm_no.grid_remove()
        if self.container_running:
            self.btn_terminal.grid(row=0, column=0, padx=10)
            self.btn_stop.grid()
            self.btn_check.grid(row=0, column=2, padx=10)
        else:
            self.btn_launch.grid()
            self.btn_stop.grid()

    def execute_stop(self):
        self.hide_inline_confirmation()
        self.start_stop_thread()

    def start_launch_thread(self):
        threading.Thread(target=self.launch_challenge, daemon=True).start()

    def start_stop_thread(self):
        threading.Thread(target=self.stop_challenge, daemon=True).start()

    def start_check_thread(self):
        threading.Thread(target=self.check_challenge, daemon=True).start()

    def abrir_terminal(self):
        if not self.container_running:
            return
        if self.usuario_terminal_actual == "root":
            home_dir = "/root"
        else:
            home_dir = f"/home/{self.usuario_terminal_actual}"

        docker_cmd = (
            f"docker exec -it -u {self.usuario_terminal_actual} "
            f"-w {home_dir} {self.nombre_contenedor} /bin/bash"
        )

        if sys.platform == "win32":
            # cmd /c cierra la ventana al terminar; & exit 0 fuerza código 0
            # para que Windows Terminal cierre el tab automáticamente
            cmd_str = f"{docker_cmd} & exit 0"
            title = f"STB-{self.nombre_contenedor}"
            self._terminal_win_title = title
            try:
                self._terminal_proc = subprocess.Popen([
                    "wt", "--", "cmd", "/c", cmd_str
                ])
            except FileNotFoundError:
                self._terminal_proc = None
                subprocess.Popen(
                    f'start "{title}" cmd /c "{cmd_str}"',
                    shell=True
                )
        else:
            clean_env = {
                'DISPLAY': os.environ.get('DISPLAY', ':0'),
                'HOME': os.environ.get('HOME', '/root'),
                'PATH': '/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin',
                'LANG': os.environ.get('LANG', 'en_US.UTF-8'),
                'USER': os.environ.get('USER', 'root'),
            }
            for var in ('XAUTHORITY', 'DBUS_SESSION_BUS_ADDRESS', 'XDG_RUNTIME_DIR', 'TERM'):
                if var in os.environ:
                    clean_env[var] = os.environ[var]
            subprocess.Popen([
                "gnome-terminal", "--", "docker", "exec", "-it",
                "-u", self.usuario_terminal_actual,
                "-w", home_dir,
                self.nombre_contenedor, "/bin/bash"
            ], env=clean_env)

        self.log("Terminal abierta.")

    def launch_challenge(self):
        r_id = self.reto_seleccionado_id.get()

        if r_id == -1:
            self.log("ERROR: Selecciona una máquina.")
            return
            
        reto = self.datos_retos.get(r_id)

        _, nombre_s, _, _, _, ruta_script, self.ruta_check_actual, self.puntuacion_base_actual, ruta_dockerfile = reto
        
        if not ruta_dockerfile:
            ruta_dockerfile = ".dockerfiles/Dockerfile.debian"

        usuario_objetivo = "admin-stb"

        self.btn_launch.configure(state="disabled", text="🔨 CONSTRUYENDO...")
        self.after(0, self._start_progress_bar)

        self.log("")
        self.log("INICIANDO PROCESO DE DESPLIEGUE...")
        self.log("Construyendo y configurando el entorno...")
        self.log("Esto puede tardar unos segundos...")

        try:
            subprocess.run(["docker", "build", "-q", "-f", ruta_dockerfile, "-t", "secure-the-box", "."], check=True, capture_output=True)
            subprocess.run(["docker", "rm", "-f", self.nombre_contenedor], capture_output=True)
            
            hostname_reto = nombre_s.lower().replace(" ", "-")
            comando_docker = ["docker", "run", "-d", "-it", "--name", self.nombre_contenedor, "--hostname", hostname_reto, "--dns", "8.8.8.8"]

            if nombre_s == "Web Securing" or nombre_s == "Web Securing 2":
                if sys.platform == "win32":
                    subprocess.run(
                        'for /f "tokens=5" %a in (\'netstat -aon ^| findstr ":6067 "\') do taskkill /F /PID %a',
                        shell=True, capture_output=True
                    )
                else:
                    subprocess.run(["fuser", "-k", "6067/tcp"], capture_output=True)
                comando_docker.extend(["-p", "6067:80"])
              
            comando_docker.extend(["secure-the-box", "/bin/bash"])
            subprocess.run(comando_docker, check=True, capture_output=True)
            
            subprocess.run(["docker", "cp", ruta_script, f"{self.nombre_contenedor}:/tmp/setup.sh"], check=True, capture_output=True)
            
            subprocess.run([
                "docker", "exec", self.nombre_contenedor, "/bin/bash", "-c",
                f"echo 'Acquire::ForceIPv4 \"true\";' > /etc/apt/apt.conf.d/99force-ipv4 && export DEBIAN_FRONTEND=noninteractive; sed -i 's/\\r//' /tmp/setup.sh; bash /tmp/setup.sh {usuario_objetivo}"
            ], capture_output=True)

            res = subprocess.run(["docker", "exec", self.nombre_contenedor, "cat", "/tmp/terminal_user.txt"], capture_output=True, text=True)

            if res.returncode == 0:
                self.usuario_terminal_actual = res.stdout.strip()
            else:
                check_user = subprocess.run(["docker", "exec", self.nombre_contenedor, "id", "-u", usuario_objetivo], capture_output=True)
                self.usuario_terminal_actual = usuario_objetivo if check_user.returncode == 0 else "root"
            
            if self.usuario_terminal_actual == "root":
                home_dir = "/root"
            else:
                home_dir = f"/home/{self.usuario_terminal_actual}"

            self.after(0, self._stop_progress_bar)
            self.frame_lista_container.pack_forget()
            self.frame_log.pack_configure(expand=True, fill="both")
            self.textbox_log.pack_configure(expand=True, fill="both")
            self.container_running = True

            self.log("")
            self.log("¡ESCENARIO DESPLEGADO CON ÉXITO!")
            self.log(f"Terminal abierta en {home_dir} como usuario: {self.usuario_terminal_actual}")
            self.log(f"Contraseña del usuario: stb2024")
            self.log("Usa el botón 'COMPROBAR SEGURIDAD' para probar la seguridad")

            if nombre_s == "Web Securing" or nombre_s == "Web Securing 2":
                self.log("Página web desplegada en localhost:6067")

            self.start_time = time.time()
            self.btn_launch.grid_remove()
            self.btn_terminal.grid(row=0, column=0, padx=10)
            self.btn_stop.configure(state="normal")
            self.btn_check.grid(row=0, column=2, padx=10)

            self.abrir_terminal()

        except Exception as e:
            self.after(0, self._stop_progress_bar)
            self.log(f"ERROR CRÍTICO: {str(e)}")
            self.log("Revirtiendo cambios...")
            self.reset_ui()

    def check_challenge(self):
        if not self.container_running:
            return
        
        self.btn_check.configure(state="disabled", text="🔍 EVALUANDO...")
        self.log("")
        self.log("INICIANDO AUDITORÍA DE SEGURIDAD...")
        self.log("Evaluando configuraciones y servicios...")
        
        try:
            subprocess.run(["docker", "cp", self.ruta_check_actual.strip(), f"{self.nombre_contenedor}:/tmp/check.py"], check=True, capture_output=True)
            
            comando_check = "trap 'rm -f /tmp/check.py' EXIT; python3 /tmp/check.py"

            res = subprocess.run(
                ["docker", "exec", self.nombre_contenedor, "/bin/bash", "-c", comando_check],
                capture_output=True,
                text=True
            )
            
            salida = res.stdout.strip()

            if salida:
                for linea in salida.split('\n'):
                    if linea.strip():
                        self.log(linea)
                        
            elapsed_seconds = int(time.time() - self.start_time)
            minutos = elapsed_seconds // 60
            segundos = elapsed_seconds % 60
            tiempo_texto = f"{minutos}m {segundos}s"

            self.log("")

            if res.returncode == 0:
                self.log("¡ENHORABUENA! El sistema ha sido asegurado correctamente")
                self.log("✅ RESULTADO: SISTEMA SEGURO")
                self.log(f"Tiempo empleado: {tiempo_texto}")
                
                # Obtener nombre de la máquina y generar FLAG
                r_id = self.reto_seleccionado_id.get()
                reto = self.datos_retos.get(r_id)
                machine_name = reto[1].lower().replace(" ", "_") if reto else "unknown-machine"
                
                flag = self.generate_flag(machine_name)
                self.log(f"🚩 FLAG OBTENIDA: {flag}")
                
                # Intentar registrar la flag en la API
                self.registrar_flag(flag, machine_name)

                # Mostrar popup con la FLAG
                self.after(0, self.mostrar_popup_flag, flag)

            else:
                self.log("El sistema aún tiene vulnerabilidades que necesitan ser corregidas")
                self.log("Revisa las configuraciones de seguridad y continúa trabajando")
                self.log("❌ RESULTADO: SISTEMA VULNERABLE")
                
        except Exception as e:
            self.log(f"ERROR durante la auditoría: {str(e)}")

        finally:
            self.btn_check.configure(state="normal", text="✅ COMPROBAR SEGURIDAD")

    def _cerrar_terminal_windows(self):
        if self._terminal_proc and self._terminal_proc.poll() is None:
            self._terminal_proc.terminate()
        self._terminal_proc = None
        if self._terminal_win_title:
            subprocess.run(
                ['taskkill', '/FI', f'WINDOWTITLE eq {self._terminal_win_title}', '/T', '/F'],
                capture_output=True
            )
            self._terminal_win_title = None

    def stop_challenge(self):
        self.log("")
        self.log("DETENIENDO RETO Y LIMPIANDO ENTORNO...")
        self.btn_stop.configure(state="disabled", text="⏹ DETENIENDO...")

        try:
            if sys.platform == "win32":
                self._cerrar_terminal_windows()
            subprocess.run(["docker", "rm", "-f", self.nombre_contenedor], capture_output=True)
            self.container_running = False
            self.log("Entorno limpio. Puedes seleccionar otro reto.")
            self.log("")

        except Exception as e:
            self.log(f"Error al detener: {e}")
            
        self.reset_ui()

    def _start_progress_bar(self):
        self.progress_bar.set(0)
        self.progress_bar.pack(pady=(0, 5), padx=20, fill="x", before=self.frame_buttons)
        self._progress_running = True
        self._advance_progress()

    def _advance_progress(self):
        if not self._progress_running:
            return
        current = self.progress_bar.get()
        if current < 0.88:
            # Desacelera conforme se acerca al 88% para que nunca llegue solo al 100%
            increment = max(0.003, 0.018 * (1 - current))
            self.progress_bar.set(min(current + increment, 0.88))
        self.after(150, self._advance_progress)

    def _stop_progress_bar(self):
        self._progress_running = False
        self.progress_bar.set(1.0)
        self.after(500, self.progress_bar.pack_forget)

    def limpiar_log(self):
        self.textbox_log.configure(state="normal")
        self.textbox_log.delete("1.0", "end")
        self.textbox_log.configure(state="disabled")

    def reset_ui(self):
        self.btn_terminal.grid_remove()
        self.btn_launch.configure(state="normal", text="🚀 DESPLEGAR ESCENARIO")
        self.btn_launch.grid(row=0, column=0, padx=10)
        self.btn_stop.configure(state="disabled", text="⏹ DETENER RETO")
        self.btn_check.grid_remove()
        self.container_running = False

        self.frame_lista_container.pack(
            pady=5,
            padx=20,
            fill="both",
            expand=True,
            before=self.frame_log
        )

        self.frame_log.pack_configure(expand=False, fill="x")
        self.textbox_log.pack_configure(expand=False, fill="x")
        self.reto_seleccionado_id.set(-1)

        for card in self.tarjetas_retos.values():
            card.configure(fg_color="#1a1a1a", border_color="#333333")

        # Eliminado self.update() para prevenir bloqueos en la interfaz gráfica
        self.textbox_log.see("end") 

    def generate_flag(self, machine_name):
        timestamp = int(time.time())
        secret_key = b"c603f4cf6c4f5598a9c3593044e5aa513604d040237814fcf79d65214f6f7eca"
        # Mensaje a firmar: maquina_slug-timestamp
        msg = f"{machine_name}-{timestamp}".encode('utf-8')
        signature = hmac.new(secret_key, msg, hashlib.sha256).hexdigest()
        return f"STB-{machine_name}-{timestamp}-{signature}"

    def registrar_flag(self, flag, machine_name):
        # Ajusta la URL de la API según sea necesario
        api_url = "https://securethebox.cat/api/v1/flags/registrar/"
        payload = {
            "flag": flag,
            "maquina": machine_name
        }
        try:
            headers = {"X-API-KEY": "<TU_API_KEY>"}
            response = requests.post(api_url, json=payload, headers=headers, timeout=10)
            
            # Verificar si la respuesta fue exitosa (200 OK, 201 Created o JSON status == success)
            is_success = False
            if response.status_code in (200, 201):
                is_success = True
            else:
                try:
                    res_json = response.json()
                    if res_json.get("status") == "success":
                        is_success = True
                except Exception:
                    pass
                    
            if is_success:
                self.log("FLAG registrada correctamente en la plataforma.")
            else:
                self.log(f"Aviso: El servidor respondió con código {response.status_code}: {response.text}")
        except Exception as e:
            self.log("Aviso: No se pudo conectar con la API para registrar la FLAG automáticamente.")

    def mostrar_popup_flag(self, flag):
        FlagPopupDialog(self, flag, self.start_stop_thread)

    def on_closing(self):
        if self.container_running:
            CustomConfirmDialog(self, "Salir", "¿Destruir reto y salir?", self.destroy_and_quit)
        else:
            self.destroy()

    def destroy_and_quit(self):
        self.log("Cerrando aplicación...")
        subprocess.run(["docker", "rm", "-f", self.nombre_contenedor], capture_output=True)
        self.destroy()

if __name__ == "__main__":
    app = SecureTheBoxApp()
    app.mainloop()
