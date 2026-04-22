from api import create_app, db
from api.models import Usuario, Curso, Modulo
from datetime import datetime

def poblar_base_datos():
    app = create_app()
    
    with app.app_context():
        # Crear admin si no existe
        admin = Usuario.query.filter_by(email='admin@uniagraria.edu.co').first()
        if not admin:
            admin = Usuario(
                nombre='Administrador',
                email='admin@uniagraria.edu.co',
                rol='admin'
            )
            admin.set_password('admin123')
            db.session.add(admin)
            print('✅ Admin creado')
        
        # Cursos de Modalidad Básica
        cursos_basicos = [
            {
                'codigo': 'CB001',
                'nombre': 'Introducción a la Cocina Básica',
                'descripcion': 'Aprende técnicas fundamentales de cocina desde cero',
                'modalidad': 'basica',
                'duracion_horas': 10,
                'nivel': 'Básico',
                'instructor': 'Chef María González',
                'precio': 50000,
                'tiene_insignia': False
            },
            {
                'codigo': 'CB002',
                'nombre': 'Teatro para Principiantes',
                'descripcion': 'Descubre el arte teatral y desarrolla tus habilidades escénicas',
                'modalidad': 'basica',
                'duracion_horas': 15,
                'nivel': 'Básico',
                'instructor': 'Director Juan Martínez',
                'precio': 60000,
                'tiene_insignia': False
            },
            {
                'codigo': 'CB003',
                'nombre': 'Fotografía Digital',
                'descripcion': 'Manejo básico de cámara y composición fotográfica',
                'modalidad': 'basica',
                'duracion_horas': 12,
                'nivel': 'Básico',
                'instructor': 'Carlos Ruiz',
                'precio': 55000,
                'tiene_insignia': False
            },
        ]
        
        # Cursos de Educación Continuada
        cursos_continuada = [
            {
                'codigo': 'EC001',
                'nombre': 'Diplomado en Gastronomía Internacional',
                'descripcion': 'Programa completo de gastronomía con certificación profesional',
                'modalidad': 'continuada',
                'duracion_horas': 120,
                'nivel': 'Intermedio',
                'instructor': 'Chef Laura Pérez',
                'precio': 500000,
                'tiene_insignia': True
            },
            {
                'codigo': 'EC002',
                'nombre': 'Diplomado en Dirección Teatral',
                'descripcion': 'Formación profesional en dirección y producción teatral',
                'modalidad': 'continuada',
                'duracion_horas': 150,
                'nivel': 'Avanzado',
                'instructor': 'Director Roberto Silva',
                'precio': 600000,
                'tiene_insignia': True
            },
            {
                'codigo': 'EC003',
                'nombre': 'Marketing Digital Avanzado',
                'descripcion': 'Estrategias profesionales de marketing en plataformas digitales',
                'modalidad': 'continuada',
                'duracion_horas': 100,
                'nivel': 'Intermedio',
                'instructor': 'Ana Morales',
                'precio': 450000,
                'tiene_insignia': True
            },
        ]
        
        # Cursos Homologables
        cursos_homologables = [
            {
                'codigo': 'CH001',
                'nombre': 'Gestión Empresarial Agroindustrial',
                'descripcion': 'Curso homologable en administración de empresas agroindustriales',
                'modalidad': 'homologable',
                'duracion_horas': 200,
                'nivel': 'Avanzado',
                'instructor': 'Dr. Fernando López',
                'precio': 800000,
                'tiene_insignia': True
            },
            {
                'codigo': 'CH002',
                'nombre': 'Desarrollo Sostenible y Medio Ambiente',
                'descripcion': 'Curso académico con créditos homologables en ciencias ambientales',
                'modalidad': 'homologable',
                'duracion_horas': 180,
                'nivel': 'Avanzado',
                'instructor': 'Dra. Patricia Ramírez',
                'precio': 750000,
                'tiene_insignia': True
            },
            {
                'codigo': 'CH003',
                'nombre': 'Innovación y Emprendimiento',
                'descripcion': 'Programa académico homologable en gestión de la innovación',
                'modalidad': 'homologable',
                'duracion_horas': 160,
                'nivel': 'Avanzado',
                'instructor': 'MBA Andrés Castro',
                'precio': 700000,
                'tiene_insignia': True
            },
        ]
        
        # Insertar cursos
        todos_cursos = cursos_basicos + cursos_continuada + cursos_homologables
        
        for curso_data in todos_cursos:
            existe = Curso.query.filter_by(codigo=curso_data['codigo']).first()
            if not existe:
                curso = Curso(**curso_data)
                db.session.add(curso)
                print(f'✅ Curso creado: {curso_data["nombre"]}')
        
        db.session.commit()
        print('\n🎉 ¡Base de datos poblada exitosamente!')
        print(f'📚 Total de cursos: {Curso.query.count()}')
        print(f'👥 Total de usuarios: {Usuario.query.count()}')

if __name__ == '__main__':
    poblar_base_datos()