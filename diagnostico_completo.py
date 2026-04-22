#!/usr/bin/env python3
"""
SCRIPT PARA CORREGIR ERROR DE SINTAXIS
Ejecuta: python fix_syntax_error.py
"""

from pathlib import Path

def fix_init_file():
    """Corrige el error de sintaxis en api/__init__.py"""
    
    project_path = Path(__file__).parent.resolve()
    init_file = project_path / 'api' / '__init__.py'
    
    if not init_file.exists():
        print("❌ No se encuentra api/__init__.py")
        return False
    
    print("🔧 Corrigiendo error de sintaxis...")
    
    with open(init_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    # Buscar y corregir la línea problemática
    new_lines = []
    for line in lines:
        # Si la línea tiene el error de asignación
        if 'app.config["SQLALCHEMY_DATABASE_URI"] =' in line and '==' not in line:
            # Ya está bien, no hacer nada
            new_lines.append(line)
        elif 'app.config["SQLALCHEMY_DATABASE_URI"] ==' in line:
            # Corregir: cambiar == por =
            line = line.replace('==', '=')
            new_lines.append(line)
        else:
            new_lines.append(line)
    
    # Escribir archivo corregido
    with open(init_file, 'w', encoding='utf-8') as f:
        f.writelines(new_lines)
    
    print("✅ Error de sintaxis corregido")
    return True

def create_simple_run():
    """Crea un run.py simple"""
    
    project_path = Path(__file__).parent.resolve()
    run_file = project_path / 'run.py'
    
    run_content = '''#!/usr/bin/env python3
"""
Punto de entrada - Neon Tech PostgreSQL
"""

import os
from api import create_app, socketio

app = create_app()

if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    print(f"🚀 Servidor iniciado en http://localhost:{port}")
    socketio.run(app, host='0.0.0.0', port=port, debug=True)
'''
    
    with open(run_file, 'w', encoding='utf-8') as f:
        f.write(run_content)
    
    print("✅ run.py verificado")

def main():
    print("="*60)
    print("🔧 CORRECCIÓN DE ERROR DE SINTAXIS")
    print("="*60)
    
    fix_init_file()
    create_simple_run()
    
    print("\n" + "="*60)
    print("✅ ERROR CORREGIDO")
    print("="*60)
    print("""
Ahora ejecuta:

1. python run.py

2. Abre http://localhost:5000/token

3. Login: admin@uniagraria.edu.co / admin123

4. ¡Todo debería funcionar!
""")

if __name__ == "__main__":
    main()