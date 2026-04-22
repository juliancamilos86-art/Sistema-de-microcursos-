#!/usr/bin/env python3
"""
Script para probar conexión a Neon Tech PostgreSQL
Ejecuta: python test_neon.py
"""

import psycopg2
from urllib.parse import urlparse

# Tu URL de Neon Tech
DATABASE_URL = "postgresql://neondb_owner:npg_lXD8UO0unYFC@ep-lively-snow-amic7p1d-pooler.c-5.us-east-1.aws.neon.tech/neondb?sslmode=require"

def test_connection():
    print("🔍 Probando conexión a Neon Tech...")
    print(f"URL: {DATABASE_URL[:50]}...")
    
    try:
        # Conectar
        conn = psycopg2.connect(DATABASE_URL)
        cur = conn.cursor()
        
        # Verificar conexión
        cur.execute("SELECT version();")
        version = cur.fetchone()
        print(f"✅ Conectado a PostgreSQL")
        print(f"📊 Versión: {version[0][:50]}...")
        
        # Listar tablas
        cur.execute("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public'
        """)
        tables = cur.fetchall()
        print(f"📋 Tablas encontradas: {len(tables)}")
        
        cur.close()
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    test_connection()
