"""
Script para inicializar la base de datos en Docker
Se ejecuta automáticamente al levantar el contenedor
"""

import os
import sys

# Asegurar que el directorio del proyecto esté en el path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from api import create_app, db
from api.models import Usuario, Curso, Inscripcion

def init_database():
    """Inicializar base de datos con datos de prueba"""
    
    app = create_app()
    
    with app.app_context():
        try:
            # Crear todas las tablas
            db.create_all()
            print("✅ Tablas creadas")
            
            # Verificar si ya existen datos
            if Usuario.query.first():
                print("ℹ️  La base de datos ya contiene datos")
                return
            
            print("📝 Creando datos de prueba...")
            
            # Crear usuarios
            admin = Usuario(
                nombre="Administrador",
                email="admin@uniagraria.edu.co",
                rol="admin"
            )
            admin.set_password("admin123")
            db.session.add(admin)
            
            usuario1 = Usuario(
                nombre="Juan Pérez",
                email="juan.perez@uniagraria.edu.co",
                rol="user"
            )
            usuario1.set_password("123456")
            db.session.add(usuario1)
            
            usuario2 = Usuario(
                nombre="María García",
                email="maria.garcia@uniagraria.edu.co",
                rol="user"
            )
            usuario2.set_password("123456")
            db.session.add(usuario2)
            
            usuario3 = Usuario(
                nombre="Carlos López",
                email="carlos.lopez@uniagraria.edu.co",
                rol="user"
            )
            usuario3.set_password("123456")
            db.session.add(usuario3)
            
            db.session.commit()
            print(f"✅ {Usuario.query.count()} usuarios creados")
            
            # Crear cursos
            cursos_data = [
                {
                    "nombre": "Introducción a Python",
                    "descripcion": "Aprende los fundamentos de programación con Python desde cero. Ideal para principiantes.",
                    "duracion_horas": 20,
                    "instructor": "Dr. Roberto Martínez",
                    "activo": True
                },
                {
                    "nombre": "Fundamentos de Agricultura Sostenible",
                    "descripcion": "Conoce las mejores prácticas agrícolas sostenibles y su impacto ambiental.",
                    "duracion_horas": 30,
                    "instructor": "Ing. Ana Rodríguez",
                    "activo": True
                },
                {
                    "nombre": "Marketing Digital para Emprendedores",
                    "descripcion": "Domina las estrategias de marketing digital para hacer crecer tu negocio.",
                    "duracion_horas": 25,
                    "instructor": "Lic. Pedro Sánchez",
                    "activo": True
                },
                {
                    "nombre": "Diseño Web con HTML y CSS",
                    "descripcion": "Crea sitios web profesionales desde cero utilizando HTML5 y CSS3.",
                    "duracion_horas": 35,
                    "instructor": "Ing. Laura Torres",
                    "activo": True
                },
                {
                    "nombre": "Gestión de Proyectos Ágiles",
                    "descripcion": "Aprende metodologías ágiles como Scrum y Kanban.",
                    "duracion_horas": 15,
                    "instructor": "MBA. Jorge Ramírez",
                    "activo": True
                },
                {
                    "nombre": "Fotografía Digital Básica",
                    "descripcion": "Descubre los secretos de la fotografía digital.",
                    "duracion_horas": 18,
                    "instructor": "Fotógrafa Claudia Moreno",
                    "activo": True
                },
                {
                    "nombre": "Inglés Conversacional",
                    "descripcion": "Mejora tu fluidez en inglés con enfoque práctico.",
                    "duracion_horas": 40,
                    "instructor": "Prof. Michael Johnson",
                    "activo": True
                },
                {
                    "nombre": "Excel Avanzado para Negocios",
                    "descripcion": "Domina funciones avanzadas de Excel y análisis de datos.",
                    "duracion_horas": 22,
                    "instructor": "Lic. Sandra Vega",
                    "activo": True
                }
            ]
            
            cursos = []
            for curso_data in cursos_data:
                curso = Curso(**curso_data)
                db.session.add(curso)
                cursos.append(curso)
            
            db.session.commit()
            print(f"✅ {Curso.query.count()} cursos creados")
            
            # Crear inscripciones de prueba
            inscripcion1 = Inscripcion(usuario_id=usuario1.id, curso_id=cursos[0].id, progreso=50)
            inscripcion2 = Inscripcion(usuario_id=usuario1.id, curso_id=cursos[1].id, progreso=25)
            inscripcion3 = Inscripcion(usuario_id=usuario2.id, curso_id=cursos[0].id, progreso=100, completado=True)
            inscripcion4 = Inscripcion(usuario_id=usuario2.id, curso_id=cursos[2].id, progreso=75)
            inscripcion5 = Inscripcion(usuario_id=usuario3.id, curso_id=cursos[3].id, progreso=30)
            
            db.session.add_all([inscripcion1, inscripcion2, inscripcion3, inscripcion4, inscripcion5])
            db.session.commit()
            
            print(f"✅ {Inscripcion.query.count()} inscripciones creadas")
            print("\n✅ Base de datos inicializada correctamente")
            print("\n📊 RESUMEN:")
            print(f"   • Usuarios: {Usuario.query.count()}")
            print(f"   • Cursos: {Curso.query.count()}")
            print(f"   • Inscripciones: {Inscripcion.query.count()}")
            
        except Exception as e:
            print(f"❌ Error al inicializar base de datos: {str(e)}")
            db.session.rollback()
            raise

if __name__ == "__main__":
    try:
        init_database()
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        sys.exit(1)