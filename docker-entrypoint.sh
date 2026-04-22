#!/bin/bash
set -e

echo "🐳 Iniciando contenedor de Microcursos Uniagraria..."

# Esperar un momento para asegurar que todo esté listo
sleep 2

# Crear el directorio para la base de datos si no existe
mkdir -p /app/instance

# Verificar si la base de datos existe
if [ ! -f "/app/instance/educativa.db" ]; then
    echo "📦 Base de datos no encontrada. Inicializando..."
    python - <<'PYCODE'
from api import create_app, db
from api.models import Usuario, Curso, Inscripcion

app = create_app()
with app.app_context():
    db.create_all()
    print("✅ Base de datos creada correctamente.")
PYCODE
else
    echo "✅ Base de datos encontrada"
fi

echo "🚀 Iniciando aplicación en puerto 5000..."
echo "📱 Accede en: http://localhost:5000"
echo ""
echo "👤 Credenciales de acceso:"
echo "   Admin: admin@uniagraria.edu.co / admin123"
echo "   Usuario: juan.perez@uniagraria.edu.co / 123456"
echo ""

# Ejecutar el comando principal (Gunicorn)
exec "$@"
