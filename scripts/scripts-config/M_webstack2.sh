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
echo "[*] Instalando Apache, PHP, SQLite3 y utilidades..."
export DEBIAN_FRONTEND=noninteractive
apt-get update > /dev/null 2>&1
apt-get install -y apache2 php php-sqlite3 sqlite3 libapache2-mod-php php-cli net-tools curl iputils-ping sudo > /dev/null 2>&1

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
CREATE TABLE employees (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    password TEXT,
    name TEXT,
    email TEXT,
    department TEXT,
    salary INTEGER,
    ssn TEXT
);
INSERT INTO employees (username, password, name, email, department, salary, ssn) VALUES
('admin', 'stbAdminPassword2026!', 'Administrador de Sistemas', 'admin@tecnocorp.com', 'IT', 4500, 'SSN-001-99-8888'),
('juan.perez', 'juanperez123', 'Juan Pérez', 'juan.perez@tecnocorp.com', 'Recursos Humanos', 2500, 'SSN-123-45-6789'),
('maria.garcia', 'mariagarcia987', 'María García', 'maria.garcia@tecnocorp.com', 'Ventas', 2800, 'SSN-987-65-4321'),
('carlos.lopez', 'carloslopez555', 'Carlos López', 'carlos.lopez@tecnocorp.com', 'Desarrollo', 3200, 'SSN-555-12-3456'),
('ana.martinez', 'anamartinez777', 'Ana Martínez', 'ana.martinez@tecnocorp.com', 'Marketing', 2700, 'SSN-777-88-9999');
EOF

# Asignar permisos correctos a la BD y al directorio
chown -R www-data:www-data /var/www/db
chmod 775 /var/www/db
chmod 664 /var/www/db/hr.db

# 5. Crear el archivo index.php vulnerable
echo "[*] Configurando el escenario de SQL Injection..."
cat << 'EOF' > /var/www/html/index.php
<?php
// Conectar a SQLite3
$db = new SQLite3('/var/www/db/hr.db');

$search = isset($_POST['q']) ? $_POST['q'] : '';
$output = [];
$error_message = '';

if ($search !== '') {
    // VULNERABLE QUERY - concatenación directa de entrada de usuario
    $query = "SELECT name, email, department, salary, ssn FROM employees WHERE name LIKE '%" . $search . "%' OR department LIKE '%" . $search . "%'";
    
    // Ejecutar consulta y capturar error para feedback del ataque
    $results = @$db->query($query);
    if ($results) {
        while ($row = $results->fetchArray(SQLITE3_ASSOC)) {
            $output[] = $row;
        }
    } else {
        $error_message = $db->lastErrorMsg();
    }
}
?>
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>TecnoCorp - ERP Panel de Recursos Humanos</title>
    <style>
        :root {
            --bg-color: #0f172a;
            --card-bg: #1e293b;
            --text-color: #f1f5f9;
            --text-muted: #94a3b8;
            --primary: #3b82f6;
            --primary-hover: #2563eb;
            --danger: #ef4444;
            --success: #10b981;
            --border-color: #334155;
        }

        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }

        body {
            font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, Roboto, sans-serif;
            background-color: var(--bg-color);
            color: var(--text-color);
            display: flex;
            justify-content: center;
            align-items: center;
            min-height: 100vh;
            padding: 20px;
        }

        .container {
            width: 100%;
            max-width: 800px;
        }

        .card {
            background-color: var(--card-bg);
            border-radius: 12px;
            border: 1px solid var(--border-color);
            padding: 30px;
            box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.3), 0 8px 10px -6px rgba(0, 0, 0, 0.3);
        }

        .header {
            text-align: center;
            margin-bottom: 25px;
        }

        .header h1 {
            font-size: 24px;
            font-weight: 700;
            margin-bottom: 8px;
            color: #3b82f6;
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 10px;
        }

        .header p {
            color: var(--text-muted);
            font-size: 14px;
        }

        .search-form {
            display: flex;
            gap: 10px;
            margin-bottom: 20px;
        }

        .search-input {
            flex-grow: 1;
            padding: 12px 16px;
            border-radius: 8px;
            border: 1px solid var(--border-color);
            background-color: #0f172a;
            color: var(--text-color);
            font-size: 15px;
            outline: none;
            transition: border-color 0.2s;
        }

        .search-input:focus {
            border-color: var(--primary);
        }

        .search-btn {
            padding: 12px 24px;
            border-radius: 8px;
            border: none;
            background-color: var(--primary);
            color: white;
            font-weight: 600;
            cursor: pointer;
            transition: background-color 0.2s;
        }

        .search-btn:hover {
            background-color: var(--primary-hover);
        }

        .error-alert {
            background-color: rgba(239, 68, 68, 0.15);
            border: 1px solid var(--danger);
            color: #fca5a5;
            padding: 15px;
            border-radius: 8px;
            margin-bottom: 20px;
            font-family: monospace;
            font-size: 14px;
            white-space: pre-wrap;
        }

        .results-table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 20px;
        }

        .results-table th, .results-table td {
            padding: 12px 16px;
            text-align: left;
            border-bottom: 1px solid var(--border-color);
        }

        .results-table th {
            background-color: #0f172a;
            color: var(--text-muted);
            font-size: 13px;
            text-transform: uppercase;
            letter-spacing: 0.05em;
        }

        .results-table td {
            font-size: 14px;
        }

        .results-table tr:hover {
            background-color: rgba(255, 255, 255, 0.02);
        }

        .no-results {
            text-align: center;
            color: var(--text-muted);
            padding: 30px;
            font-size: 15px;
        }

        .badge {
            display: inline-block;
            padding: 4px 8px;
            border-radius: 4px;
            font-size: 12px;
            font-weight: 600;
            background-color: rgba(59, 130, 246, 0.15);
            color: #60a5fa;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="card">
            <div class="header">
                <h1>💼 TecnoCorp ERP - Recursos Humanos</h1>
                <p>Panel de Consulta y Gestión de Personal de la Empresa</p>
            </div>

            <form class="search-form" method="POST">
                <input type="text" name="q" class="search-input" placeholder="Buscar por nombre o departamento..." value="<?php echo htmlspecialchars($search); ?>" required>
                <button type="submit" class="search-btn">Buscar</button>
            </form>

            <?php if ($error_message !== ''): ?>
                <div class="error-alert">
                    <strong>Error de base de datos:</strong><br>
                    <?php echo htmlspecialchars($error_message); ?>
                </div>
            <?php endif; ?>

            <?php if ($search !== ''): ?>
                <?php if (!empty($output)): ?>
                    <table class="results-table">
                        <thead>
                            <tr>
                                <th>Nombre</th>
                                <th>Email</th>
                                <th>Departamento</th>
                                <th>Salario</th>
                                <th>SSN (Seguro Social)</th>
                            </tr>
                        </thead>
                        <tbody>
                            <?php foreach ($output as $row): ?>
                                <tr>
                                    <td><strong><?php echo htmlspecialchars($row['name']); ?></strong></td>
                                    <td><?php echo htmlspecialchars($row['email']); ?></td>
                                    <td><span class="badge"><?php echo htmlspecialchars($row['department']); ?></span></td>
                                    <td><?php echo isset($row['salary']) ? '$' . htmlspecialchars($row['salary']) : '-'; ?></td>
                                    <td><?php echo isset($row['ssn']) ? htmlspecialchars($row['ssn']) : '-'; ?></td>
                                </tr>
                            <?php endforeach; ?>
                        </tbody>
                    </table>
                <?php elseif ($error_message === ''): ?>
                    <div class="no-results">
                        No se encontraron empleados que coincidan con la búsqueda.
                    </div>
                <?php endif; ?>
            <?php endif; ?>
        </div>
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
