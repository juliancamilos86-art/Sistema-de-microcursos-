"""
Script de diagnóstico simplificado
Ejecutar: python diagnostico_curso.py
"""
import sys
import os

# Agregar directorio al path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def diagnostico():
    print("=" * 70)
    print("🔍 DIAGNÓSTICO DEL CURSO - MICROCURSOS UNIAGRARIA")
    print("=" * 70)
    
    # ⚠️ CONFIGURACIÓN - AJUSTA ESTOS VALORES
    curso_id = 19
    usuario_id = 1
    
    print(f"\n📝 Configuración:")
    print(f"   🎯 Curso ID: {curso_id}")
    print(f"   👤 Usuario ID: {usuario_id}")
    print(f"   ⚠️  Edita líneas 16-17 si necesitas cambiar estos valores\n")
    
    # Importar la app
    print("1️⃣  Importando aplicación...")
    print("-" * 70)
    
    try:
        from run import app
        print("✅ App importada correctamente")
    except Exception as e:
        print(f"❌ Error importando app: {e}")
        return False
    
    # Importar SQLAlchemy
    try:
        from sqlalchemy import text
        print("✅ SQLAlchemy importado")
    except Exception as e:
        print(f"❌ Error importando SQLAlchemy: {e}")
        return False
    
    # Acceder a la base de datos
    print("\n2️⃣  Conectando a la base de datos...")
    print("-" * 70)
    
    try:
        with app.app_context():
            # Obtener db desde extensions
            db = app.extensions['sqlalchemy']
            
            # Test de conexión
            result = db.session.execute(text("SELECT DATABASE()"))
            database_name = result.scalar()
            print(f"✅ Conectado a: {database_name}")
            
            # Verificar tablas
            print("\n3️⃣  Verificando tablas...")
            print("-" * 70)
            
            tables = ['usuario', 'inscripcion', 'cursos', 'modulos', 'tareas', 'quizzes']
            for table in tables:
                try:
                    result = db.session.execute(text(f"SELECT COUNT(*) FROM {table}"))
                    count = result.scalar()
                    print(f"   ✅ {table}: {count} registros")
                except Exception as e:
                    print(f"   ❌ {table}: ERROR - {e}")
                    return False
            
            # Verificar usuario
            print("\n4️⃣  Verificando usuario...")
            print("-" * 70)
            
            result = db.session.execute(
                text("SELECT id, nombre, email, rol FROM usuario WHERE id = :id"),
                {'id': usuario_id}
            )
            usuario = result.fetchone()
            
            if usuario:
                print(f"✅ Usuario encontrado")
                print(f"   - ID: {usuario[0]}")
                print(f"   - Nombre: {usuario[1]}")
                print(f"   - Email: {usuario[2]}")
                print(f"   - Rol: {usuario[3]}")
            else:
                print(f"❌ Usuario {usuario_id} NO encontrado")
                print("\n💡 Usuarios disponibles:")
                result = db.session.execute(text("SELECT id, nombre, email FROM usuario LIMIT 10"))
                for u in result.fetchall():
                    print(f"   - ID: {u[0]} | {u[1]} ({u[2]})")
                return False
            
            # Verificar curso
            print("\n5️⃣  Verificando curso...")
            print("-" * 70)
            
            result = db.session.execute(
                text("SELECT id, nombre, instructor FROM cursos WHERE id = :id"),
                {'id': curso_id}
            )
            curso = result.fetchone()
            
            if curso:
                print(f"✅ Curso encontrado")
                print(f"   - ID: {curso[0]}")
                print(f"   - Nombre: {curso[1]}")
                print(f"   - Instructor: {curso[2]}")
            else:
                print(f"❌ Curso {curso_id} NO encontrado")
                print("\n💡 Cursos disponibles:")
                result = db.session.execute(text("SELECT id, nombre FROM cursos LIMIT 10"))
                for c in result.fetchall():
                    print(f"   - ID: {c[0]} | {c[1]}")
                return False
            
            # Verificar inscripción (CRÍTICO)
            print("\n6️⃣  Verificando inscripción... ⚠️  CRÍTICO")
            print("-" * 70)
            
            result = db.session.execute(
                text("""
                    SELECT id, progreso, completado, fecha_inscripcion
                    FROM inscripcion
                    WHERE usuario_id = :user_id AND curso_id = :curso_id
                """),
                {'user_id': usuario_id, 'curso_id': curso_id}
            )
            inscripcion = result.fetchone()
            
            if inscripcion:
                print(f"✅ INSCRIPCIÓN ENCONTRADA")
                print(f"   - ID: {inscripcion[0]}")
                print(f"   - Progreso: {inscripcion[1]}%")
                print(f"   - Completado: {'Sí' if inscripcion[2] else 'No'}")
                print(f"   - Fecha: {inscripcion[3]}")
            else:
                print(f"❌ NO HAY INSCRIPCIÓN")
                print(f"\n🚨 ESTE ES EL PROBLEMA DEL ERROR 422!")
                print(f"\n💡 SOLUCIÓN - Ejecuta este SQL:\n")
                print(f"INSERT INTO inscripcion (usuario_id, curso_id, progreso, completado, fecha_inscripcion)")
                print(f"VALUES ({usuario_id}, {curso_id}, 0, 0, NOW());\n")
                return False
            
            # Verificar módulos
            print("\n7️⃣  Verificando módulos...")
            print("-" * 70)
            
            result = db.session.execute(
                text("""
                    SELECT id, titulo, video_url, contenido_url, duracion_minutos
                    FROM modulos
                    WHERE curso_id = :curso_id
                    ORDER BY orden
                """),
                {'curso_id': curso_id}
            )
            modulos = result.fetchall()
            
            print(f"✅ {len(modulos)} módulos encontrados\n")
            
            for i, m in enumerate(modulos, 1):
                print(f"   📚 Módulo {i}: {m[1]}")
                print(f"      - ID: {m[0]}")
                print(f"      - Video: {'✅' if m[2] else '❌'}")
                print(f"      - Contenido: {'✅' if m[3] else '❌'}")
                print(f"      - Duración: {m[4] or 0} min")
                
                # Contar tareas
                result_t = db.session.execute(
                    text("SELECT COUNT(*) FROM tareas WHERE modulo_id = :id AND activo = 1"),
                    {'id': m[0]}
                )
                tareas = result_t.scalar()
                print(f"      - Tareas: {tareas}")
                
                # Contar quizzes
                result_q = db.session.execute(
                    text("SELECT COUNT(*) FROM quizzes WHERE modulo_id = :id AND activo = 1"),
                    {'id': m[0]}
                )
                quizzes = result_q.scalar()
                print(f"      - Quizzes: {quizzes}")
                print()
            
            # Resumen
            print("=" * 70)
            print("✅ DIAGNÓSTICO COMPLETADO")
            print("=" * 70)
            
            print(f"\n📊 Resumen:")
            print(f"   ✅ Base de datos: {database_name}")
            print(f"   ✅ Usuario: {usuario[1]}")
            print(f"   ✅ Curso: {curso[1]}")
            print(f"   ✅ Inscripción: OK")
            print(f"   ✅ Módulos: {len(modulos)}")
            
            print(f"\n💡 Siguientes pasos:")
            print(f"   1. Actualiza el backend:")
            print(f"      copy routes_cursos_CORREGIDO.py app\\routes_cursos.py")
            print(f"   2. Reinicia el servidor:")
            print(f"      python run.py")
            print(f"   3. Abre el navegador:")
            print(f"      http://localhost:5000/curso/{curso_id}")
            print()
            
            return True
            
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        
        print("\n💡 Verifica:")
        print("   - MySQL está corriendo")
        print("   - Credenciales en config.py son correctas")
        print("   - La base de datos existe")
        return False

if __name__ == "__main__":
    print("\n🚀 Iniciando diagnóstico...\n")
    
    try:
        if diagnostico():
            print("✅ TODO CORRECTO!\n")
            sys.exit(0)
        else:
            print("❌ PROBLEMAS ENCONTRADOS\n")
            sys.exit(1)
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrumpido\n")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error fatal: {e}\n")
        sys.exit(1)