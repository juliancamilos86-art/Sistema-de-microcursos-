"""
Script para migrar la base de datos y agregar tablas VoIP
Compatible con MySQL/MariaDB y SQLite
"""
from api import create_app, db
from api.models_voip import VoIPCall, VoIPDevice, VoIPConfiguration

def migrate_database():
    """Crear tablas VoIP en la base de datos"""
    app = create_app()
    
    with app.app_context():
        print("🔄 Iniciando migración de base de datos VoIP...")
        print(f"📍 Base de datos: {app.config['SQLALCHEMY_DATABASE_URI']}")
        
        try:
            # Crear todas las tablas
            db.create_all()
            print("✅ Tablas VoIP creadas exitosamente")
            
            # Verificar tablas creadas
            inspector = db.inspect(db.engine)
            tables = inspector.get_table_names()
            
            voip_tables = ['voip_calls', 'voip_devices', 'voip_configurations']
            
            print("\n📋 Tablas en la base de datos:")
            for table in tables:
                if table in voip_tables:
                    print(f"✅ {table}")
            
            print("\n✅ Migración completada exitosamente")
            
        except Exception as e:
            print(f"❌ Error en migración: {e}")
            import traceback
            traceback.print_exc()
            raise

if __name__ == '__main__':
    migrate_database()
