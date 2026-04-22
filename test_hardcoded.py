import pymysql

try:
    connection = pymysql.connect(
        host='localhost',
        user='usuario',
        password='password123',
        database='microcursos',
        charset='utf8mb4',
        port=3306
    )
    print("✓ ¡Conexión exitosa!")
    connection.close()
except Exception as e:
    print(f"✗ Error: {e}")