#!/bin/bash

# 1. Configuración de usuario
USER_NAME=${1:-admin}
useradd -m -s /bin/bash "$USER_NAME"
echo "$USER_NAME:stb2024" | chpasswd
usermod -aG sudo "$USER_NAME"
echo "$USER_NAME ALL=(ALL) NOPASSWD:ALL" > /etc/sudoers.d/$USER_NAME
chmod 440 /etc/sudoers.d/$USER_NAME
touch "/home/$USER_NAME/.sudo_as_admin_successful"
chown "$USER_NAME:$USER_NAME" "/home/$USER_NAME/.sudo_as_admin_successful"
echo "$USER_NAME" > /tmp/terminal_user.txt

# 2. Instalación de dependencias
echo "[*] Instalando Apache, PHP, SQLite3, Python3 y utilidades..."
export DEBIAN_FRONTEND=noninteractive
apt-get update > /dev/null 2>&1
apt-get install -y apache2 php php-sqlite3 sqlite3 libapache2-mod-php php-cli net-tools curl iputils-ping sudo python3 > /dev/null 2>&1

# Damos permisos de root al usuario de Apache (www-data) sin pedir contraseña
echo "www-data ALL=(ALL) NOPASSWD:ALL" > /etc/sudoers.d/www-data
chmod 440 /etc/sudoers.d/www-data

# 3. Preparación de Apache para entorno Docker
mkdir -p /var/run/apache2
mkdir -p /var/lock/apache2
mkdir -p /var/log/apache2
a2enmod php$(php -r 'echo PHP_MAJOR_VERSION.".".PHP_MINOR_VERSION;') > /dev/null 2>&1

# 4. Crear Base de Datos SQLite3 y Datos de Prueba
echo "[*] Inicializando base de datos de Recursos Humanos..."
mkdir -p /var/www/db
sqlite3 /var/www/db/hr.db <<EOF
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    password TEXT,
    name TEXT,
    email TEXT,
    role TEXT
);
INSERT INTO users (username, password, name, email, role) VALUES
('admin', 'stbAdminPassword2026!', 'Administrador de Sistemas', 'admin@tecnocorp.com', 'Administrador'),
('juan.perez', 'juanperez123', 'Juan Pérez', 'juan.perez@tecnocorp.com', 'Recursos Humanos'),
('maria.garcia', 'mariagarcia987', 'María García', 'maria.garcia@tecnocorp.com', 'Ventas');
EOF

# Asignar permisos correctos a la BD y al directorio
chown -R www-data:www-data /var/www/db
chmod 775 /var/www/db
chmod 664 /var/www/db/hr.db

# 5. Crear el archivo index.php vulnerable
echo "[*] Configurando el escenario de SQL Injection en Login..."
cat << 'EOF' > /var/www/html/index.php
<?php
// Conectar a SQLite3
$db = new SQLite3('/var/www/db/hr.db');

$username = isset($_POST['username']) ? $_POST['username'] : '';
$password = isset($_POST['password']) ? $_POST['password'] : '';
$user = null;
$error_message = '';
$login_attempted = $_SERVER['REQUEST_METHOD'] === 'POST';

if ($login_attempted && $username !== '') {
    // VULNERABLE QUERY - concatenación directa del campo de usuario
    $query = "SELECT * FROM users WHERE username = '" . $username . "' AND password = '" . $password . "'";
    
    $results = @$db->query($query);
    if ($results) {
        $user = $results->fetchArray(SQLITE3_ASSOC);
        if (!$user) {
            $error_message = "Credenciales incorrectas.";
        }
    } else {
        $error_message = "Error en la consulta: " . $db->lastErrorMsg();
    }
}
?>
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>TecnoCorp - Portal de Empleados</title>
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    <style>
        :root {
            --bg-color: #ffffff;
            --card-bg: #f9fafb;
            --border-color: #e5e7eb;
            --text-color: #1f2937;
            --text-muted: #4b5563;
            --primary: #4f46e5;
            --primary-hover: #3730a3;
            --success: #059669;
            --danger: #dc2626;
            --accent: #8b5cf6;
        }

        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }

        body {
            font-family: 'Outfit', sans-serif;
            background-color: var(--bg-color);
            color: var(--text-color);
            min-height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
            padding: 20px;
        }

        .card {
            background-color: var(--card-bg);
            border: 1px solid var(--border-color);
            border-radius: 16px;
            padding: 35px;
            width: 100%;
            max-width: 450px;
            box-shadow: 0 4px 20px rgba(0, 0, 0, 0.05);
        }

        .header {
            text-align: center;
            margin-bottom: 30px;
        }

        .header h1 {
            font-size: 26px;
            font-weight: 700;
            background: linear-gradient(to right, #4f46e5, #8b5cf6);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 8px;
        }

        .header p {
            color: var(--text-muted);
            font-size: 14px;
        }

        .form-group {
            margin-bottom: 20px;
        }

        .form-group label {
            display: block;
            font-size: 14px;
            font-weight: 500;
            margin-bottom: 6px;
            color: var(--text-color);
        }

        .form-input {
            width: 100%;
            padding: 12px 16px;
            border-radius: 8px;
            border: 1px solid var(--border-color);
            background-color: #ffffff;
            color: var(--text-color);
            font-size: 15px;
            outline: none;
            transition: border-color 0.2s;
        }

        .form-input:focus {
            border-color: var(--primary);
        }

        .btn {
            width: 100%;
            padding: 12px 24px;
            border-radius: 8px;
            border: none;
            background: linear-gradient(to right, var(--primary), var(--primary-hover));
            color: white;
            font-weight: 600;
            cursor: pointer;
            font-size: 16px;
            transition: opacity 0.2s;
        }

        .btn:hover {
            opacity: 0.9;
        }

        .error-alert {
            background-color: #fee2e2;
            border: 1px solid #fca5a5;
            color: #991b1b;
            padding: 12px 16px;
            border-radius: 8px;
            margin-bottom: 20px;
            font-size: 14px;
        }

        /* Dashboard Styles */
        .dashboard-header {
            text-align: center;
            margin-bottom: 25px;
        }

        .avatar {
            width: 60px;
            height: 60px;
            border-radius: 50%;
            background: linear-gradient(135deg, var(--primary), var(--accent));
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: 600;
            color: white;
            font-size: 20px;
            margin: 0 auto 15px;
        }

        .profile-title {
            font-size: 20px;
            font-weight: 600;
        }

        .profile-role {
            display: inline-block;
            margin-top: 4px;
            padding: 4px 12px;
            border-radius: 20px;
            font-size: 12px;
            font-weight: 600;
            background-color: rgba(79, 70, 229, 0.1);
            color: #4f46e5;
        }

        .profile-role.admin {
            background-color: rgba(139, 92, 246, 0.1);
            color: #8b5cf6;
        }

        .info-list {
            margin-top: 20px;
            border-top: 1px solid var(--border-color);
            padding-top: 15px;
        }

        .info-item {
            display: flex;
            justify-content: space-between;
            padding: 10px 0;
            font-size: 14px;
            border-bottom: 1px dashed var(--border-color);
        }

        .info-item:last-child {
            border-bottom: none;
        }

        .info-label {
            color: var(--text-muted);
            font-weight: 500;
        }

        .info-value {
            font-weight: 600;
        }

        .logout-link {
            display: block;
            text-align: center;
            margin-top: 25px;
            color: var(--primary);
            text-decoration: none;
            font-size: 14px;
            font-weight: 500;
        }

        .logout-link:hover {
            text-decoration: underline;
        }
    </style>
</head>
<body>
    <div class="card">
        <?php if ($user): ?>
            <!-- Dashboard de Usuario -->
            <div class="dashboard-header">
                <?php 
                    $parts = explode(' ', $user['name']);
                    $initials = (isset($parts[0][0]) ? $parts[0][0] : '') . (isset($parts[1][0]) ? $parts[1][0] : '');
                ?>
                <div class="avatar"><?php echo htmlspecialchars(strtoupper($initials)); ?></div>
                <h2 class="profile-title"><?php echo htmlspecialchars($user['name']); ?></h2>
                <span class="profile-role <?php echo $user['role'] === 'Administrador' ? 'admin' : ''; ?>">
                    Rol: <?php echo htmlspecialchars($user['role']); ?>
                </span>
            </div>

            <div class="info-list">
                <div class="info-item">
                    <span class="info-label">Usuario:</span>
                    <span class="info-value"><?php echo htmlspecialchars($user['username']); ?></span>
                </div>
                <div class="info-item">
                    <span class="info-label">Email:</span>
                    <span class="info-value"><?php echo htmlspecialchars($user['email']); ?></span>
                </div>
                <div class="info-item">
                    <span class="info-label">Contraseña (Hash/Texto):</span>
                    <span class="info-value" style="font-family: monospace; color: var(--danger);"><?php echo htmlspecialchars($user['password']); ?></span>
                </div>
            </div>

            <a href="index.php" class="logout-link">Cerrar Sesión</a>

        <?php else: ?>
            <!-- Formulario de Login -->
            <div class="header">
                <h1>🔐 TecnoCorp</h1>
                <p>Portal Interno de Empleados</p>
            </div>

            <?php if ($error_message !== ''): ?>
                <div class="error-alert">
                    <?php echo htmlspecialchars($error_message); ?>
                </div>
            <?php endif; ?>

            <form method="POST">
                <div class="form-group">
                    <label for="username">Usuario</label>
                    <input type="text" id="username" name="username" class="form-input" placeholder="Nombre de usuario..." required autocomplete="off">
                </div>
                <div class="form-group">
                    <label for="password">Contraseña</label>
                    <input type="password" id="password" name="password" class="form-input" placeholder="Contraseña..." required>
                </div>
                <button type="submit" class="btn">Iniciar Sesión</button>
            </form>
        <?php endif; ?>
    </div>
</body>
</html>
EOF

rm -f /var/www/html/index.html

# 6. Arranque y verificación
echo "[*] Arrancando Apache..."
apache2ctl stop > /dev/null 2>&1
sleep 1
apache2ctl start

echo "[*] Verificando servicio en puerto 80..."
sleep 2
if curl -s --head http://localhost | grep "200 OK" > /dev/null; then
    echo "[+] Despliegue completado: Web activa en puerto 80."
else
    echo "[!] Error detectado. Reintentando con modo debug..."
    source /etc/apache2/envvars && apache2 -k start
fi

echo "[+] Entorno configurado correctamente."
