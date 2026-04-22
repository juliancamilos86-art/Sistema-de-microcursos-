import pymysql

try:
    connection = pymysql.connect(
        host='localhost',
        user='usuario',
        password='contraseña',
        database='microcursos',
        charset='utf8mb4'
    )
    print("✓ ¡Conexión exitosa a MySQL!")
    print("✓ Usuario 'usuario' configurado correctamente")
    print("✓ Base de datos 'microcursos' lista para usar")
    connection.close()
except Exception as e:
    print(f"✗ Error: {e}")