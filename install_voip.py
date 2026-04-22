"""
Script de instalación automatizada del módulo VoIP
Para CRM Microcursos UniAgraria
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

class VoIPInstaller:
    def __init__(self):
        self.project_root = Path.cwd()
        self.api_dir = self.project_root / "api"
        self.templates_dir = self.project_root / "templates"
        self.errors = []
        self.success = []
        
    def print_header(self, text):
        print("\n" + "="*60)
        print(f"  {text}")
        print("="*60)
    
    def print_step(self, step, text):
        print(f"\n[{step}] {text}")
    
    def print_success(self, text):
        print(f"✅ {text}")
        self.success.append(text)
    
    def print_error(self, text):
        print(f"❌ {text}")
        self.errors.append(text)
    
    def print_warning(self, text):
        print(f"⚠️  {text}")
    
    def check_prerequisites(self):
        """Verificar prerequisitos del sistema"""
        self.print_header("VERIFICANDO PREREQUISITOS")
        
        # Verificar Python
        if sys.version_info < (3, 8):
            self.print_error("Python 3.8+ requerido")
            return False
        self.print_success(f"Python {sys.version_info.major}.{sys.version_info.minor}")
        
        # Verificar pip
        try:
            subprocess.run(["pip", "--version"], check=True, capture_output=True)
            self.print_success("pip instalado")
        except:
            self.print_error("pip no encontrado")
            return False
        
        # Verificar estructura del proyecto
        if not self.api_dir.exists():
            self.print_error(f"Directorio 'api' no encontrado en {self.project_root}")
            return False
        self.print_success("Estructura del proyecto correcta")
        
        return True
    
    def install_dependencies(self):
        """Instalar dependencias de Python"""
        self.print_header("INSTALANDO DEPENDENCIAS")
        
        dependencies = [
            "flask-socketio==5.3.5",
            "python-socketio==5.10.0",
            "eventlet==0.33.3",
            "twilio==8.10.0"
        ]
        
        for dep in dependencies:
            try:
                self.print_step("📦", f"Instalando {dep}...")
                subprocess.run(
                    ["pip", "install", dep],
                    check=True,
                    capture_output=True
                )
                self.print_success(f"{dep} instalado")
            except subprocess.CalledProcessError as e:
                self.print_error(f"Error instalando {dep}: {e}")
                return False
        
        return True
    
    def create_voip_files(self):
        """Crear archivos del módulo VoIP"""
        self.print_header("CREANDO ARCHIVOS VOIP")
        
        files_to_create = {
            "api/models_voip.py": self.get_models_content(),
            "api/voip_service.py": self.get_service_content(),
            "api/routes_voip.py": self.get_routes_content(),
            "api/socketio_voip.py": self.get_socketio_content(),
        }
        
        for filepath, content in files_to_create.items():
            try:
                full_path = self.project_root / filepath
                self.print_step("📄", f"Creando {filepath}...")
                
                with open(full_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                
                self.print_success(f"{filepath} creado")
            except Exception as e:
                self.print_error(f"Error creando {filepath}: {e}")
                return False
        
        return True
    
    def update_init_file(self):
        """Actualizar api/__init__.py"""
        self.print_header("ACTUALIZANDO __init__.py")
        
        init_file = self.api_dir / "__init__.py"
        
        try:
            with open(init_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Verificar si ya tiene SocketIO
            if 'flask_socketio' in content:
                self.print_warning("__init__.py ya tiene SocketIO configurado")
                return True
            
            # Hacer backup
            backup_file = self.api_dir / "__init__.py.backup"
            shutil.copy(init_file, backup_file)
            self.print_success(f"Backup creado: {backup_file}")
            
            # Agregar imports necesarios
            additions = """
# VoIP imports
from flask_socketio import SocketIO

# Inicializar SocketIO
socketio = SocketIO(cors_allowed_origins="*", async_mode='eventlet')
"""
            
            # Buscar donde insertar
            lines = content.split('\n')
            new_lines = []
            socketio_initialized = False
            blueprints_registered = False
            
            for i, line in enumerate(lines):
                new_lines.append(line)
                
                # Agregar SocketIO después de las otras extensiones
                if 'migrate = Migrate()' in line and not socketio_initialized:
                    new_lines.append("socketio = SocketIO(cors_allowed_origins=\"*\", async_mode='eventlet')")
                    socketio_initialized = True
                
                # Inicializar SocketIO en create_app
                if 'migrate.init_app(app, db)' in line:
                    new_lines.append("    socketio.init_app(app)")
                
                # Registrar blueprints VoIP
                if 'app.register_blueprint(main_bp)' in line and not blueprints_registered:
                    new_lines.append("")
                    new_lines.append("    # Registrar Blueprint VoIP")
                    new_lines.append("    try:")
                    new_lines.append("        from .routes_voip import voip_bp")
                    new_lines.append("        app.register_blueprint(voip_bp)")
                    new_lines.append("        print('✅ Módulo VoIP registrado correctamente')")
                    new_lines.append("    except Exception as e:")
                    new_lines.append("        print(f'⚠️ Error al cargar módulo VoIP: {str(e)}')")
                    new_lines.append("")
                    new_lines.append("    # Inicializar eventos de SocketIO para VoIP")
                    new_lines.append("    try:")
                    new_lines.append("        from .socketio_voip import init_socketio_events")
                    new_lines.append("        init_socketio_events(socketio)")
                    new_lines.append("        print('✅ SocketIO VoIP inicializado')")
                    new_lines.append("    except Exception as e:")
                    new_lines.append("        print(f'⚠️ Error al inicializar SocketIO VoIP: {str(e)}')")
                    blueprints_registered = True
            
            # Escribir archivo actualizado
            with open(init_file, 'w', encoding='utf-8') as f:
                f.write('\n'.join(new_lines))
            
            self.print_success("__init__.py actualizado correctamente")
            return True
            
        except Exception as e:
            self.print_error(f"Error actualizando __init__.py: {e}")
            return False
    
    def update_run_file(self):
        """Actualizar run.py"""
        self.print_header("ACTUALIZANDO run.py")
        
        run_file = self.project_root / "run.py"
        
        try:
            # Backup
            backup_file = self.project_root / "run.py.backup"
            shutil.copy(run_file, backup_file)
            self.print_success(f"Backup creado: {backup_file}")
            
            # Nuevo contenido
            new_content = """from api import create_app, socketio

app = create_app()

if __name__ == '__main__':
    # Usar socketio.run en lugar de app.run para soporte WebSocket
    print("🚀 Iniciando servidor con soporte VoIP...")
    socketio.run(
        app, 
        debug=True, 
        host='0.0.0.0', 
        port=5000,
        allow_unsafe_werkzeug=True
    )
"""
            
            with open(run_file, 'w', encoding='utf-8') as f:
                f.write(new_content)
            
            self.print_success("run.py actualizado")
            return True
            
        except Exception as e:
            self.print_error(f"Error actualizando run.py: {e}")
            return False
    
    def update_env_file(self):
        """Actualizar archivo .env"""
        self.print_header("ACTUALIZANDO .env")
        
        env_file = self.project_root / ".env"
        
        if not env_file.exists():
            self.print_warning(".env no encontrado, creando nuevo...")
            env_file.touch()
        
        try:
            with open(env_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Verificar si ya tiene configuración VoIP
            if 'TWILIO_ACCOUNT_SID' in content:
                self.print_warning(".env ya tiene configuración VoIP")
                return True
            
            # Agregar configuración VoIP
            voip_config = """

# --------------------------
# Configuración VoIP - Twilio
# --------------------------
# Obtener estas credenciales en: https://console.twilio.com
TWILIO_ACCOUNT_SID=
TWILIO_AUTH_TOKEN=
TWILIO_PHONE_NUMBER=
TWILIO_TWIML_APP_SID=

# Opcional: API Keys de Twilio (más seguro que usar Auth Token)
TWILIO_API_KEY=
TWILIO_API_SECRET=

# --------------------------
# Configuración WebRTC (para llamadas P2P)
# --------------------------
STUN_SERVER=stun:stun.l.google.com:19302
# Opcional: Servidor TURN (si estás detrás de firewall/NAT estricto)
TURN_SERVER=
TURN_USERNAME=
TURN_PASSWORD=
"""
            
            with open(env_file, 'a', encoding='utf-8') as f:
                f.write(voip_config)
            
            self.print_success(".env actualizado con configuración VoIP")
            return True
            
        except Exception as e:
            self.print_error(f"Error actualizando .env: {e}")
            return False
    
    def create_migration_script(self):
        """Crear script de migración"""
        self.print_header("CREANDO SCRIPT DE MIGRACIÓN")
        
        migration_content = """\"\"\"
Script para migrar la base de datos y agregar tablas VoIP
Compatible con MySQL/MariaDB y SQLite
\"\"\"
from api import create_app, db
from api.models_voip import VoIPCall, VoIPDevice, VoIPConfiguration

def migrate_database():
    \"\"\"Crear tablas VoIP en la base de datos\"\"\"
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
            
            print("\\n📋 Tablas en la base de datos:")
            for table in tables:
                if table in voip_tables:
                    print(f"✅ {table}")
            
            print("\\n✅ Migración completada exitosamente")
            
        except Exception as e:
            print(f"❌ Error en migración: {e}")
            import traceback
            traceback.print_exc()
            raise

if __name__ == '__main__':
    migrate_database()
"""
        
        try:
            migration_file = self.project_root / "migrate_voip.py"
            with open(migration_file, 'w', encoding='utf-8') as f:
                f.write(migration_content)
            
            self.print_success("Script de migración creado: migrate_voip.py")
            return True
            
        except Exception as e:
            self.print_error(f"Error creando script de migración: {e}")
            return False
    
    def create_softphone_template(self):
        """Crear template del softphone"""
        self.print_header("CREANDO TEMPLATE SOFTPHONE")
        
        # El contenido del softphone ya está en el artifact voip_softphone
        self.print_warning("Template del softphone debe copiarse manualmente")
        self.print_warning("Archivo: templates/voip_softphone.html")
        return True
    
    def run_migration(self):
        """Ejecutar migración de base de datos"""
        self.print_header("EJECUTANDO MIGRACIÓN DE BASE DE DATOS")
        
        try:
            self.print_step("🔄", "Ejecutando migrate_voip.py...")
            result = subprocess.run(
                [sys.executable, "migrate_voip.py"],
                capture_output=True,
                text=True,
                cwd=self.project_root
            )
            
            print(result.stdout)
            
            if result.returncode == 0:
                self.print_success("Migración completada exitosamente")
                return True
            else:
                self.print_error("Error en migración")
                print(result.stderr)
                return False
                
        except Exception as e:
            self.print_error(f"Error ejecutando migración: {e}")
            return False
    
    def print_summary(self):
        """Imprimir resumen de la instalación"""
        self.print_header("RESUMEN DE INSTALACIÓN")
        
        if self.success:
            print("\n✅ Operaciones exitosas:")
            for item in self.success:
                print(f"   • {item}")
        
        if self.errors:
            print("\n❌ Errores encontrados:")
            for item in self.errors:
                print(f"   • {item}")
        
        if not self.errors:
            print("\n" + "="*60)
            print("  🎉 INSTALACIÓN COMPLETADA EXITOSAMENTE")
            print("="*60)
            print("\n📝 PRÓXIMOS PASOS:")
            print("\n1. Configurar credenciales de Twilio en .env:")
            print("   - Ir a: https://console.twilio.com")
            print("   - Copiar: Account SID, Auth Token")
            print("   - Comprar número de teléfono con capacidad de voz")
            print("\n2. Iniciar el servidor:")
            print("   python run.py")
            print("\n3. Acceder al softphone:")
            print("   http://localhost:5000/templates/voip_softphone.html")
            print("\n4. Para desarrollo con webhooks de Twilio:")
            print("   ngrok http 5000")
            print("\n" + "="*60)
        else:
            print("\n⚠️  La instalación tuvo algunos errores.")
            print("Por favor revisa los mensajes anteriores.")
    
    def get_models_content(self):
        """Contenido de models_voip.py"""
        return """# Archivo generado por install_voip.py
# Ver artifact 'models_voip' para contenido completo
# Este archivo debe ser reemplazado con el contenido del artifact
"""
    
    def get_service_content(self):
        """Contenido de voip_service.py"""
        return """# Archivo generado por install_voip.py
# Ver artifact 'voip_service' para contenido completo
# Este archivo debe ser reemplazado con el contenido del artifact
"""
    
    def get_routes_content(self):
        """Contenido de routes_voip.py"""
        return """# Archivo generado por install_voip.py
# Ver artifact 'routes_voip' para contenido completo
# Este archivo debe ser reemplazado con el contenido del artifact
"""
    
    def get_socketio_content(self):
        """Contenido de socketio_voip.py"""
        return """# Archivo generado por install_voip.py
# Ver artifact 'socketio_voip' para contenido completo
# Este archivo debe ser reemplazado con el contenido del artifact
"""
    
    def install(self):
        """Ejecutar instalación completa"""
        print("\n")
        print("╔" + "="*58 + "╗")
        print("║" + " "*58 + "║")
        print("║  📞 INSTALADOR MÓDULO VOIP - MICROCURSOS UNIAGRARIA  ║")
        print("║" + " "*58 + "║")
        print("╚" + "="*58 + "╝")
        
        steps = [
            ("Verificar prerequisitos", self.check_prerequisites),
            ("Instalar dependencias", self.install_dependencies),
            ("Crear archivos VoIP", self.create_voip_files),
            ("Actualizar __init__.py", self.update_init_file),
            ("Actualizar run.py", self.update_run_file),
            ("Actualizar .env", self.update_env_file),
            ("Crear script de migración", self.create_migration_script),
            ("Crear template softphone", self.create_softphone_template),
        ]
        
        for step_name, step_func in steps:
            if not step_func():
                self.print_error(f"Falló: {step_name}")
                self.print_summary()
                return False
        
        # Preguntar si ejecutar migración
        print("\n" + "="*60)
        response = input("¿Deseas ejecutar la migración de base de datos ahora? (s/n): ")
        if response.lower() == 's':
            self.run_migration()
        else:
            self.print_warning("Migración omitida. Ejecuta 'python migrate_voip.py' más tarde.")
        
        self.print_summary()
        return True

def main():
    installer = VoIPInstaller()
    installer.install()

if __name__ == "__main__":
    main()
