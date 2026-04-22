# routes_rutas.py
from flask import Blueprint, render_template, jsonify, request, current_app
import psycopg2
from psycopg2.extras import RealDictCursor
import os
from datetime import datetime

rutas_bp = Blueprint('rutas', __name__)

# ==================== CONEXIÓN NEON POSTGRESQL ====================

def get_db_connection():
    """Conexión a Neon Tech PostgreSQL (misma que usa __init__.py)"""
    try:
        database_url = os.getenv(
            'DATABASE_URL',
            'postgresql://neondb_owner:npg_lXD8UO0unYFC@ep-lively-snow-amic7p1d-pooler.c-5.us-east-1.aws.neon.tech/neondb?sslmode=require'
        )
        conn = psycopg2.connect(database_url, sslmode='require')
        return conn
    except Exception as e:
        print(f"❌ Error conectando a Neon: {e}")
        return None

# ==================== RUTAS PRINCIPALES ====================

@rutas_bp.route('/rutas')
def todas_las_rutas():
    """Página principal con todas las rutas"""
    try:
        conn = get_db_connection()
        if not conn:
            return render_template('rutas/todas_las_rutas.html',
                                   error="No se pudo conectar a la base de datos")

        cursor = conn.cursor(cursor_factory=RealDictCursor)

        cursor.execute("""
            SELECT
                COUNT(*) as total_cursos,
                AVG(duracion_horas) as duracion_promedio,
                AVG(rating_promedio) as rating_promedio,
                SUM(CASE WHEN precio = 0 THEN 1 ELSE 0 END) as cursos_gratuitos,
                SUM(CASE WHEN precio > 0 THEN 1 ELSE 0 END) as cursos_pagos
            FROM curso
            WHERE activo = true OR activo IS NULL
        """)
        stats = cursor.fetchone()

        cursor.execute("""
            SELECT
                nivel as nombre,
                COUNT(*) as total_cursos,
                AVG(rating_promedio) as rating_promedio,
                AVG(duracion_horas) as duracion_promedio
            FROM curso
            WHERE nivel IS NOT NULL AND nivel != ''
              AND (activo = true OR activo IS NULL)
            GROUP BY nivel
            ORDER BY
                CASE
                    WHEN LOWER(nivel) LIKE '%principiante%' THEN 1
                    WHEN LOWER(nivel) LIKE '%básico%'       THEN 2
                    WHEN LOWER(nivel) LIKE '%intermedio%'   THEN 3
                    WHEN LOWER(nivel) LIKE '%avanzado%'     THEN 4
                    ELSE 5
                END
        """)
        niveles = cursor.fetchall()

        cursor.execute("""
            SELECT
                modalidad as nombre,
                COUNT(*) as total_cursos,
                AVG(rating_promedio) as rating_promedio,
                AVG(duracion_horas) as duracion_promedio
            FROM curso
            WHERE modalidad IS NOT NULL AND modalidad != ''
              AND (activo = true OR activo IS NULL)
            GROUP BY modalidad
            ORDER BY total_cursos DESC
        """)
        modalidades = cursor.fetchall()

        cursor.execute("""
            SELECT
                instructor as nombre,
                COUNT(*) as total_cursos,
                AVG(rating_promedio) as rating_promedio
            FROM curso
            WHERE instructor IS NOT NULL AND instructor != ''
              AND (activo = true OR activo IS NULL)
            GROUP BY instructor
            HAVING COUNT(*) >= 1
            ORDER BY AVG(rating_promedio) DESC, COUNT(*) DESC
            LIMIT 10
        """)
        instructores = cursor.fetchall()

        cursor.close()
        conn.close()

        return render_template('rutas/todas_las_rutas.html',
                               stats=stats,
                               niveles=niveles,
                               modalidades=modalidades,
                               instructores=instructores)

    except Exception as e:
        print(f"❌ Error en todas_las_rutas: {str(e)}")
        return render_template('rutas/todas_las_rutas.html',
                               error=f"Error: {str(e)}",
                               stats=None, niveles=[], modalidades=[], instructores=[])


@rutas_bp.route('/ruta/<string:slug>')
def detalle_ruta(slug):
    """Página de detalle de una ruta específica"""
    try:
        conn = get_db_connection()
        if not conn:
            return render_template('error.html', error="No se pudo conectar a la base de datos"), 500

        cursor = conn.cursor(cursor_factory=RealDictCursor)

        rutas_config = {
            'principiante':        {'tipo': 'nivel',     'valor': 'Principiante',                          'nombre': 'Nivel Principiante'},
            'intermedio':          {'tipo': 'nivel',     'valor': 'Intermedio',                            'nombre': 'Nivel Intermedio'},
            'avanzado':            {'tipo': 'nivel',     'valor': 'Avanzado',                              'nombre': 'Nivel Avanzado'},
            'presencial':          {'tipo': 'modalidad', 'valor': 'Presencial',                            'nombre': 'Modalidad Presencial'},
            'virtual':             {'tipo': 'modalidad', 'valor': 'Virtual',                               'nombre': 'Modalidad Virtual'},
            'online':              {'tipo': 'modalidad', 'valor': 'Online',                                'nombre': 'Modalidad Online'},
            'arte':                {'tipo': 'busqueda',  'valor': 'arte',                                  'nombre': 'Arte y Creatividad'},
            'cultura':             {'tipo': 'busqueda',  'valor': 'cultura',                               'nombre': 'Cultura'},
            'deporte':             {'tipo': 'busqueda',  'valor': 'deporte',                               'nombre': 'Deporte y Bienestar'},
            'programacion':        {'tipo': 'busqueda',  'valor': 'programacion',                          'nombre': 'Programación'},
            'marketing-digital':   {'tipo': 'busqueda',  'valor': 'marketing digital',                     'nombre': 'Marketing Digital'},
            'desarrollo-web':      {'tipo': 'busqueda',  'valor': 'desarrollo web',                        'nombre': 'Desarrollo Web'},
            'english-academy':     {'tipo': 'busqueda',  'valor': 'inglés english academy',                'nombre': 'English Academy'},
            'ia-data-science':     {'tipo': 'busqueda',  'valor': 'inteligencia artificial data science',  'nombre': 'Inteligencia Artificial y Data Science'},
            'ciberseguridad':      {'tipo': 'busqueda',  'valor': 'ciberseguridad',                        'nombre': 'Ciberseguridad'},
            'liderazgo':           {'tipo': 'busqueda',  'valor': 'liderazgo habilidades blandas',         'nombre': 'Liderazgo y Habilidades Blandas'},
            'diseno-ux':           {'tipo': 'busqueda',  'valor': 'diseño ux producto',                    'nombre': 'Diseño de Producto y UX'},
            'desarrollo-movil':    {'tipo': 'busqueda',  'valor': 'desarrollo móvil',                      'nombre': 'Desarrollo Móvil'},
            'contenido-audiovisual':{'tipo': 'busqueda', 'valor': 'contenido audiovisual',                 'nombre': 'Contenido Audiovisual'},
            'finanzas':            {'tipo': 'busqueda',  'valor': 'finanzas inversiones',                  'nombre': 'Finanzas e Inversiones'},
            'cloud-devops':        {'tipo': 'busqueda',  'valor': 'cloud computing devops',                'nombre': 'Cloud Computing y DevOps'},
            'diseno-grafico':      {'tipo': 'busqueda',  'valor': 'diseño gráfico arte digital',           'nombre': 'Diseño Gráfico y Arte Digital'},
            'blockchain':          {'tipo': 'busqueda',  'valor': 'blockchain web3',                       'nombre': 'Blockchain y Web3'},
            'recursos-humanos':    {'tipo': 'busqueda',  'valor': 'recursos humanos',                      'nombre': 'Recursos Humanos'},
            'startups':            {'tipo': 'busqueda',  'valor': 'startups',                              'nombre': 'Startups'},
            'negocios':            {'tipo': 'busqueda',  'valor': 'negocios',                              'nombre': 'Negocios'},
            'gratuitos':           {'tipo': 'precio',    'valor': 'gratuito',                              'nombre': 'Cursos Gratuitos'},
            'premium':             {'tipo': 'precio',    'valor': 'premium',                               'nombre': 'Cursos Premium'},
        }

        if slug not in rutas_config:
            return render_template('404.html'), 404

        config = rutas_config[slug]

        base_query = """
            SELECT id, codigo, nombre, descripcion, modalidad, nivel,
                   duracion_horas, instructor, precio, imagen_url,
                   rating_promedio, tiene_insignia, fecha_creacion
            FROM curso
            WHERE 1=1
        """
        params = []

        if config['tipo'] == 'nivel':
            base_query += " AND nivel = %s"
            params.append(config['valor'])
        elif config['tipo'] == 'modalidad':
            base_query += " AND modalidad = %s"
            params.append(config['valor'])
        elif config['tipo'] == 'busqueda':
            palabras = config['valor'].split()
            conds = []
            for p in palabras:
                conds.append("(nombre ILIKE %s OR descripcion ILIKE %s)")
                params += [f'%{p}%', f'%{p}%']
            base_query += " AND (" + " OR ".join(conds) + ")"
        elif config['tipo'] == 'precio':
            base_query += " AND precio = 0" if config['valor'] == 'gratuito' else " AND precio > 0"

        base_query += " AND (activo = true OR activo IS NULL) ORDER BY fecha_creacion DESC"

        cursor.execute(base_query, tuple(params))
        cursos = cursor.fetchall()

        # Stats de la ruta
        stats_query = """
            SELECT COUNT(*) as total_cursos,
                   AVG(duracion_horas) as duracion_promedio,
                   AVG(rating_promedio) as rating_promedio,
                   AVG(precio) as precio_promedio,
                   MIN(precio) as precio_minimo,
                   MAX(precio) as precio_maximo,
                   COUNT(DISTINCT instructor) as total_instructores
            FROM curso WHERE 1=1
        """
        stats_params = list(params)  # reusar params ya construidos
        # reconstruir condición para stats
        stats_cond = ""
        stats_params2 = []
        if config['tipo'] == 'nivel':
            stats_cond = " AND nivel = %s"
            stats_params2.append(config['valor'])
        elif config['tipo'] == 'modalidad':
            stats_cond = " AND modalidad = %s"
            stats_params2.append(config['valor'])
        elif config['tipo'] == 'busqueda':
            palabras = config['valor'].split()
            conds = []
            for p in palabras:
                conds.append("(nombre ILIKE %s OR descripcion ILIKE %s)")
                stats_params2 += [f'%{p}%', f'%{p}%']
            stats_cond = " AND (" + " OR ".join(conds) + ")"
        elif config['tipo'] == 'precio':
            stats_cond = " AND precio = 0" if config['valor'] == 'gratuito' else " AND precio > 0"

        stats_query += stats_cond + " AND (activo = true OR activo IS NULL)"
        cursor.execute(stats_query, tuple(stats_params2))
        stats = cursor.fetchone()

        cursor.close()
        conn.close()

        colores = {
            'arte': '#FF6B6B', 'cultura': '#4ECDC4', 'deporte': '#45B7D1',
            'principiante': '#10B981', 'intermedio': '#F59E0B', 'avanzado': '#EF4444',
            'presencial': '#3B82F6', 'virtual': '#8B5CF6', 'online': '#EF4444',
            'programacion': '#9B59B6', 'marketing-digital': '#3498DB',
            'gratuitos': '#10B981', 'premium': '#F59E0B'
        }
        iconos = {
            'arte': 'fas fa-palette', 'cultura': 'fas fa-landmark', 'deporte': 'fas fa-running',
            'principiante': 'fas fa-seedling', 'intermedio': 'fas fa-chart-line', 'avanzado': 'fas fa-rocket',
            'presencial': 'fas fa-chalkboard-teacher', 'virtual': 'fas fa-laptop-house', 'online': 'fas fa-globe',
            'programacion': 'fas fa-laptop-code', 'marketing-digital': 'fas fa-bullhorn',
            'gratuitos': 'fas fa-gift', 'premium': 'fas fa-crown'
        }

        ruta_info = {
            'nombre': config['nombre'],
            'slug': slug,
            'color': colores.get(slug, '#667EEA'),
            'icono': iconos.get(slug, 'fas fa-graduation-cap'),
            'total_cursos': stats['total_cursos'] if stats else len(cursos),
            'descripcion': obtener_descripcion_ruta(slug, stats),
            'stats': stats
        }

        return render_template('rutas/detalle_ruta.html', ruta=ruta_info, cursos=cursos)

    except Exception as e:
        print(f"❌ Error en detalle_ruta {slug}: {str(e)}")
        return render_template('error.html', error=str(e)), 500


# ==================== APIs ====================

@rutas_bp.route('/api/rutas')
def api_rutas():
    """API para obtener todas las rutas disponibles"""
    try:
        conn = get_db_connection()
        if not conn:
            return jsonify({'success': False, 'error': 'No hay conexión a BD'}), 500

        cursor = conn.cursor(cursor_factory=RealDictCursor)

        cursor.execute("""
            SELECT nivel as nombre, COUNT(*) as total_cursos, AVG(rating_promedio) as rating_promedio
            FROM curso
            WHERE nivel IS NOT NULL AND nivel != '' AND (activo = true OR activo IS NULL)
            GROUP BY nivel
        """)
        niveles = cursor.fetchall()

        cursor.execute("""
            SELECT modalidad as nombre, COUNT(*) as total_cursos, AVG(rating_promedio) as rating_promedio
            FROM curso
            WHERE modalidad IS NOT NULL AND modalidad != '' AND (activo = true OR activo IS NULL)
            GROUP BY modalidad
        """)
        modalidades = cursor.fetchall()

        cursor.close()
        conn.close()

        rutas = []
        for nivel in niveles:
            if nivel['nombre']:
                rutas.append({
                    'tipo': 'nivel',
                    'nombre': nivel['nombre'],
                    'slug': nivel['nombre'].lower().replace(' ', '-'),
                    'total_cursos': nivel['total_cursos'],
                    'rating_promedio': float(nivel['rating_promedio']) if nivel['rating_promedio'] else 0,
                    'url': f'/ruta/{nivel["nombre"].lower().replace(" ", "-")}'
                })
        for modalidad in modalidades:
            if modalidad['nombre']:
                rutas.append({
                    'tipo': 'modalidad',
                    'nombre': modalidad['nombre'],
                    'slug': modalidad['nombre'].lower().replace(' ', '-'),
                    'total_cursos': modalidad['total_cursos'],
                    'rating_promedio': float(modalidad['rating_promedio']) if modalidad['rating_promedio'] else 0,
                    'url': f'/ruta/{modalidad["nombre"].lower().replace(" ", "-")}'
                })

        rutas_tematicas = [
            {'tipo': 'tematico', 'nombre': 'Arte y Creatividad',   'slug': 'arte',       'total_cursos': 0, 'url': '/ruta/arte'},
            {'tipo': 'tematico', 'nombre': 'Cultura',              'slug': 'cultura',    'total_cursos': 0, 'url': '/ruta/cultura'},
            {'tipo': 'tematico', 'nombre': 'Deporte y Bienestar',  'slug': 'deporte',    'total_cursos': 0, 'url': '/ruta/deporte'},
            {'tipo': 'tematico', 'nombre': 'Programación',         'slug': 'programacion','total_cursos': 0,'url': '/ruta/programacion'},
            {'tipo': 'tematico', 'nombre': 'Marketing Digital',    'slug': 'marketing-digital','total_cursos':0,'url':'/ruta/marketing-digital'},
            {'tipo': 'precio',   'nombre': 'Cursos Gratuitos',     'slug': 'gratuitos',  'total_cursos': 0, 'url': '/ruta/gratuitos'},
            {'tipo': 'precio',   'nombre': 'Cursos Premium',       'slug': 'premium',    'total_cursos': 0, 'url': '/ruta/premium'},
        ]
        rutas.extend(rutas_tematicas)

        return jsonify({'success': True, 'rutas': rutas, 'total': len(rutas)})

    except Exception as e:
        print(f"❌ Error en api_rutas: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500


@rutas_bp.route('/api/rutas/estadisticas')
def api_estadisticas():
    """API: Estadísticas generales"""
    try:
        conn = get_db_connection()
        if not conn:
            return jsonify({'error': 'Error de conexión'}), 500

        cursor = conn.cursor(cursor_factory=RealDictCursor)
        cursor.execute("""
            SELECT
                COUNT(*) as total_cursos,
                AVG(duracion_horas) as duracion_promedio,
                AVG(rating_promedio) as rating_promedio,
                SUM(CASE WHEN precio = 0 THEN 1 ELSE 0 END) as cursos_gratuitos,
                SUM(CASE WHEN precio > 0 THEN 1 ELSE 0 END) as cursos_premium,
                COUNT(DISTINCT nivel) as total_niveles,
                COUNT(DISTINCT modalidad) as total_modalidades,
                COUNT(DISTINCT instructor) as total_instructores
            FROM curso
            WHERE activo = true OR activo IS NULL
        """)
        stats = cursor.fetchone()
        cursor.close()
        conn.close()

        return jsonify({'success': True, 'estadisticas': stats})

    except Exception as e:
        print(f"❌ Error en api_estadisticas: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500


@rutas_bp.route('/api/rutas/conteo-real')
def api_rutas_conteo_real():
    """API para obtener conteo REAL de cursos por categoría desde Neon PostgreSQL"""
    try:
        conn = get_db_connection()
        if not conn:
            return jsonify({'success': False, 'error': 'No hay conexión a BD'}), 500

        cursor = conn.cursor(cursor_factory=RealDictCursor)

        rutas_config = {
            'arte':                 {'tipo': 'busqueda', 'valor': 'arte',                                 'nombre': 'Arte'},
            'cultura':              {'tipo': 'busqueda', 'valor': 'cultura',                              'nombre': 'Cultura'},
            'deporte':              {'tipo': 'busqueda', 'valor': 'deporte',                              'nombre': 'Deporte'},
            'desarrollo-web':       {'tipo': 'busqueda', 'valor': 'web desarrollo',                       'nombre': 'Desarrollo Web'},
            'english-academy':      {'tipo': 'busqueda', 'valor': 'inglés english',                       'nombre': 'English Academy'},
            'marketing-digital':    {'tipo': 'busqueda', 'valor': 'marketing digital',                    'nombre': 'Marketing Digital'},
            'ia-data-science':      {'tipo': 'busqueda', 'valor': 'inteligencia artificial data science', 'nombre': 'Inteligencia Artificial y Data Science'},
            'ciberseguridad':       {'tipo': 'busqueda', 'valor': 'ciberseguridad',                       'nombre': 'Ciberseguridad'},
            'liderazgo':            {'tipo': 'busqueda', 'valor': 'liderazgo',                            'nombre': 'Liderazgo y Habilidades Blandas'},
            'diseno-ux':            {'tipo': 'busqueda', 'valor': 'diseño ux',                            'nombre': 'Diseño de Producto y UX'},
            'desarrollo-movil':     {'tipo': 'busqueda', 'valor': 'desarrollo móvil',                     'nombre': 'Desarrollo Móvil'},
            'contenido-audiovisual':{'tipo': 'busqueda', 'valor': 'audiovisual',                          'nombre': 'Contenido Audiovisual'},
            'finanzas':             {'tipo': 'busqueda', 'valor': 'finanzas',                             'nombre': 'Finanzas e Inversiones'},
            'cloud-devops':         {'tipo': 'busqueda', 'valor': 'cloud devops',                         'nombre': 'Cloud Computing y DevOps'},
            'programacion':         {'tipo': 'busqueda', 'valor': 'programación',                         'nombre': 'Programación'},
            'diseno-grafico':       {'tipo': 'busqueda', 'valor': 'diseño gráfico',                       'nombre': 'Diseño Gráfico y Arte Digital'},
            'blockchain':           {'tipo': 'busqueda', 'valor': 'blockchain',                           'nombre': 'Blockchain y Web3'},
            'recursos-humanos':     {'tipo': 'busqueda', 'valor': 'recursos humanos',                     'nombre': 'Recursos Humanos'},
            'startups':             {'tipo': 'busqueda', 'valor': 'startups',                             'nombre': 'Startups'},
            'negocios':             {'tipo': 'busqueda', 'valor': 'negocios',                             'nombre': 'Negocios'},
        }

        rutas_con_conteo = []

        for slug, config in rutas_config.items():
            query = "SELECT COUNT(*) as total FROM curso WHERE 1=1"
            params = []

            if config['tipo'] == 'nivel':
                query += " AND nivel = %s"
                params.append(config['valor'])
            elif config['tipo'] == 'modalidad':
                query += " AND modalidad = %s"
                params.append(config['valor'])
            elif config['tipo'] == 'busqueda':
                # ── ILIKE en vez de LIKE (PostgreSQL, case-insensitive) ──────────
                palabras = config['valor'].split()
                conds = []
                for palabra in palabras:
                    conds.append("(nombre ILIKE %s OR descripcion ILIKE %s)")
                    params += [f'%{palabra}%', f'%{palabra}%']
                query += " AND (" + " OR ".join(conds) + ")"
            elif config['tipo'] == 'precio':
                query += " AND precio = 0" if config['valor'] == 'gratuito' else " AND precio > 0"

            # ── activo = true en vez de activo = 1 (PostgreSQL booleano) ────────
            query += " AND (activo = true OR activo IS NULL)"

            cursor.execute(query, tuple(params))
            resultado = cursor.fetchone()
            total_cursos = resultado['total'] if resultado else 0

            rutas_con_conteo.append({
                'slug':         slug,
                'nombre':       config['nombre'],
                'tipo':         config['tipo'],
                'total_cursos': total_cursos,
                'url':          f'/ruta/{slug}'
            })

        cursor.close()
        conn.close()

        rutas_con_conteo.sort(key=lambda x: x['total_cursos'], reverse=True)

        return jsonify({
            'success': True,
            'rutas':   rutas_con_conteo,
            'total':   len(rutas_con_conteo)
        })

    except Exception as e:
        print(f"❌ Error en api_rutas_conteo_real: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500


# ==================== FUNCIONES DE AYUDA ====================

def obtener_descripcion_ruta(slug, stats):
    descripciones = {
        'arte':          'Explora el mundo del arte, la pintura, la escultura y la creatividad.',
        'cultura':       'Sumérgete en la historia, filosofía, literatura y tradiciones culturales.',
        'deporte':       'Entrenamiento físico, nutrición deportiva y bienestar integral.',
        'principiante':  'Ideal para quienes comienzan. Aprende desde cero con paciencia.',
        'intermedio':    'Para quienes ya tienen bases y quieren profundizar conocimientos.',
        'avanzado':      'Cursos especializados para expertos que buscan perfeccionamiento.',
        'presencial':    'Clases en vivo con interacción directa con instructores.',
        'virtual':       'Aprendizaje remoto con sesiones en tiempo real.',
        'online':        'Cursos autodirigidos que puedes tomar a tu propio ritmo.',
        'programacion':  'Domina el desarrollo de software, apps y sitios web.',
        'marketing-digital': 'Estrategias digitales, SEO, redes sociales y publicidad online.',
        'gratuitos':     'Aprende sin costo. Cursos de alta calidad accesibles para todos.',
        'premium':       'Contenido exclusivo, certificación y soporte personalizado.'
    }
    base = descripciones.get(slug, 'Explora todos los cursos disponibles en esta categoría.')
    if stats and stats['total_cursos']:
        return f"{base} {stats['total_cursos']} cursos disponibles."
    return base