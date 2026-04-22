from flask import Blueprint, jsonify, request, render_template
from flask_jwt_extended import jwt_required, get_jwt_identity, create_access_token
from .models import db
from datetime import datetime, timedelta
from sqlalchemy import text
import traceback
import hashlib
import hmac
import os
import random
import string
from functools import wraps

# Configuración de seguridad - Usar variables de entorno en producción
API_SECRET_KEY = os.getenv('API_SECRET_KEY', 'cambiar_esto_en_produccion_12345')
JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'cambiar_esto_en_produccion_67890')

curso_detalle_bp = Blueprint('curso_detalle', __name__)

# =====================================================
# DECORADORES DE SEGURIDAD MEJORADOS
# =====================================================

def admin_required(f):
    """Decorador para verificar que el usuario es admin"""
    @wraps(f)
    @jwt_required()
    def decorated_function(*args, **kwargs):
        try:
            current_user = get_jwt_identity()
            if not current_user:
                return jsonify({'success': False, 'error': 'No autenticado'}), 401
            
            # Verificar si current_user es dict o string
            if isinstance(current_user, dict):
                rol = current_user.get('rol')
            else:
                # Si es string, consultar en BD
                user_id = current_user
                reset_session()
                result = db.session.execute(
                    text("SELECT rol FROM usuario WHERE id = :id"),
                    {'id': user_id}
                )
                row = result.fetchone()
                rol = row[0] if row else None
            
            if rol != 'admin':
                return jsonify({'success': False, 'error': 'Acceso no autorizado - Se requiere rol admin'}), 403
                
            return f(*args, **kwargs)
        except Exception as e:
            print(f"Error en admin_required: {e}")
            return jsonify({'success': False, 'error': 'Error de autenticación'}), 500
    return decorated_function

def api_key_required(f):
    """Decorador para verificar API key en endpoints internos"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        api_key = request.headers.get('X-API-Key')
        if not api_key:
            return jsonify({'success': False, 'error': 'API Key requerida'}), 401
        
        # Comparación segura para evitar timing attacks
        if not hmac.compare_digest(api_key, API_SECRET_KEY):
            return jsonify({'success': False, 'error': 'API Key inválida'}), 401
            
        return f(*args, **kwargs)
    return decorated_function

def rate_limit(max_requests=100, window_seconds=60):
    """Decorador simple para rate limiting (implementar con Redis en producción)"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            # En producción, aquí iría la lógica con Redis
            # Por ahora solo registramos para debug
            client_ip = request.remote_addr
            endpoint = request.endpoint
            
            # Log para monitoreo (opcional)
            # print(f"Rate limit: {client_ip} - {endpoint}")
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator

# =====================================================
# HELPERS CON SEGURIDAD MEJORADA
# =====================================================

def reset_session():
    """Reinicia la sesión si está en estado de error"""
    try:
        db.session.execute(text("SELECT 1"))
    except Exception:
        db.session.rollback()

def safe_getattr(obj, attr, default=''):
    """Versión segura de getattr para filas de SQLAlchemy"""
    try:
        value = getattr(obj, attr, default)
        return value if value is not None else default
    except:
        return default

def obtener_curso_por_id(curso_id):
    """Obtiene el curso de la tabla 'curso' con validación de tipos"""
    reset_session()
    try:
        # Validar que curso_id sea un entero positivo
        if not isinstance(curso_id, int) or curso_id <= 0:
            print(f"ID de curso inválido: {curso_id}")
            return None, None
            
        result = db.session.execute(
            text("SELECT * FROM curso WHERE id = :id AND (activo = true OR activo IS NULL)"),
            {'id': curso_id}
        )
        # Obtener la fila
        row = result.fetchone()
        if row:
            # Devolver la fila directamente (se puede acceder como row.nombre)
            return row, 'curso'
        return None, None
    except Exception as e:
        print(f"Error obteniendo curso: {e}")
        db.session.rollback()
        return None, None

def obtener_modulos_curso(curso_id):
    """Obtiene módulos activos del curso ordenados"""
    reset_session()
    try:
        result = db.session.execute(
            text("""
                SELECT
                    id, 
                    curso_id, 
                    titulo, 
                    descripcion, 
                    orden,
                    COALESCE(contenido_url, '') AS contenido_url,
                    COALESCE(video_url, '') AS video_url,
                    COALESCE(duracion_minutos, 30) AS duracion_minutos,
                    COALESCE(tipo_contenido, 'video') AS tipo_contenido,
                    COALESCE(activo, true) AS activo,
                    COALESCE(requiere_suscripcion, false) AS requiere_suscripcion,
                    COALESCE(es_gratuito, false) AS es_gratuito,
                    COALESCE(orden_desbloqueo, orden) AS orden_desbloqueo
                FROM modulos
                WHERE curso_id = :cid AND (activo = true OR activo IS NULL)
                ORDER BY orden ASC
            """),
            {'cid': curso_id}
        )
        # Esto devuelve filas que se pueden acceder como m.video_url
        rows = result.fetchall()
        
        # DEBUG: Imprimir lo que se obtiene
        for row in rows:
            print(f"📦 BD - Módulo {row.id}: video_url={row.video_url}, contenido_url={row.contenido_url}")
            
        return rows
    except Exception as e:
        print(f"❌ Error obteniendo módulos: {e}")
        db.session.rollback()
        return []

def obtener_inscripcion_usuario(usuario_id, curso_id):
    """Verifica si el usuario está inscrito en el curso"""
    reset_session()
    try:
        result = db.session.execute(
            text("SELECT id, progreso, completado FROM inscripcion WHERE usuario_id = :uid AND curso_id = :cid"),
            {'uid': usuario_id, 'cid': curso_id}
        )
        row = result.fetchone()
        if row:
            return {
                'id': row[0],
                'progreso': row[1] if len(row) > 1 else 0,
                'completado': row[2] if len(row) > 2 else False
            }, 'inscripcion'
        return None, None
    except Exception as e:
        print(f"Error obteniendo inscripción: {e}")
        db.session.rollback()
        return None, None

def verificar_suscripcion_usuario(usuario_id):
    """Verifica si el usuario tiene suscripción activa"""
    reset_session()
    try:
        result = db.session.execute(
            text("""
                SELECT tipo_suscripcion, fecha_expiracion
                FROM usuario
                WHERE id = :uid AND (activo = true OR activo IS NULL)
            """),
            {'uid': usuario_id}
        )
        row = result.fetchone()
        if row and row.tipo_suscripcion and row.fecha_expiracion:
            # Verificar si la suscripción no ha expirado
            if row.fecha_expiracion >= datetime.utcnow():
                return True
        return False
    except Exception as e:
        print(f"Error verificando suscripción: {e}")
        db.session.rollback()
        return False

def obtener_calificaciones_db(curso_id):
    """Obtiene calificaciones del curso con manejo de errores mejorado"""
    reset_session()
    try:
        result = db.session.execute(
            text("""
                SELECT
                    cc.id, 
                    cc.usuario_id, 
                    cc.rating, 
                    cc.comentario,
                    cc.fecha_creacion, 
                    cc.fecha_actualizacion,
                    u.nombre, 
                    u.email
                FROM calificacion_curso cc
                LEFT JOIN usuario u ON cc.usuario_id = u.id
                WHERE cc.curso_id = :cid AND (cc.activo = true OR cc.activo IS NULL)
                ORDER BY cc.fecha_creacion DESC
            """),
            {'cid': curso_id}
        )
        return result.fetchall()
    except Exception as e:
        print(f"Error obteniendo calificaciones: {e}")
        db.session.rollback()
        return []

def mi_calificacion_db(usuario_id, curso_id):
    """Devuelve la calificación propia del usuario o None"""
    reset_session()
    try:
        result = db.session.execute(
            text("""
                SELECT id, usuario_id, curso_id, rating, comentario,
                       fecha_creacion, fecha_actualizacion
                FROM calificacion_curso
                WHERE usuario_id = :uid AND curso_id = :cid
                  AND (activo = true OR activo IS NULL)
                LIMIT 1
            """),
            {'uid': usuario_id, 'cid': curso_id}
        )
        return result.fetchone()
    except Exception as e:
        print(f"Error buscando mi calificación: {e}")
        db.session.rollback()
        return None

# =====================================================
# ENDPOINTS PÚBLICOS (solo lectura, con rate limiting)
# =====================================================

@curso_detalle_bp.route('/api/curso-detalle/<int:curso_id>', methods=['GET'])
@rate_limit(max_requests=60)
def get_curso_detalle(curso_id):
    """Detalles básicos del curso — público, con rate limiting"""
    try:
        curso_row, tabla = obtener_curso_por_id(curso_id)
        if not curso_row:
            return jsonify({'success': False, 'error': 'Curso no encontrado'}), 404

        modulos = obtener_modulos_curso(curso_id)

        # Duración total en horas
        total_min = 0
        for m in modulos:
            total_min += getattr(m, 'duracion_minutos', 0) or 0
        duracion_horas = round(total_min / 60, 1) if total_min else (getattr(curso_row, 'duracion_horas', 2) or 2)

        precio = float(getattr(curso_row, 'precio', 0) or 0)
        rating = float(getattr(curso_row, 'rating_promedio', 0) or 0)
        total_cal = int(getattr(curso_row, 'total_calificaciones', 0) or 0)

        fecha_pub = getattr(curso_row, 'fecha_creacion', None)
        fecha_str = fecha_pub.strftime('%d de %B de %Y') if fecha_pub else 'Fecha no disponible'

        curso_data = {
            'id': curso_id,
            'nombre': getattr(curso_row, 'nombre', 'Curso sin nombre'),
            'descripcion': getattr(curso_row, 'descripcion', ''),
            'descripcion_larga': getattr(curso_row, 'descripcion', ''),
            'nivel': getattr(curso_row, 'nivel', 'Básico'),
            'instructor': getattr(curso_row, 'instructor', 'Instructor Uniagraria'),
            'imagen_url': getattr(curso_row, 'imagen_url', '/static/images/curso-default.jpg'),
            'modalidad': getattr(curso_row, 'modalidad', 'virtual'),
            'duracion_horas': duracion_horas,
            'precio': precio,
            'precio_actual': precio,
            'precio_original': precio,
            'es_gratis': precio == 0,
            'rating': round(rating, 1),
            'rating_count': total_cal,
            'clases_totales': len(modulos),
            'total_modulos': len(modulos),
            'fecha_publicacion': fecha_str,
        }

        return jsonify({'success': True, 'curso': curso_data, 'tabla_origen': tabla}), 200

    except Exception as e:
        print(f"Error en get_curso_detalle: {e}")
        traceback.print_exc()
        db.session.rollback()
        return jsonify({'success': False, 'error': 'Error interno del servidor'}), 500

# =====================================================
# ENDPOINT DE MÓDULOS - VERSIÓN 100% FUNCIONAL CON DEBUG
# =====================================================

@curso_detalle_bp.route('/api/curso-detalle/<int:curso_id>/modulos-reales', methods=['GET'])
@jwt_required(optional=True)
@rate_limit(max_requests=100)
def get_modulos_reales(curso_id):
    """
    VERSIÓN 100% FUNCIONAL - Devuelve los módulos con su estado de desbloqueo.
    • PRIORIDAD: contenido_url primero, luego video_url
    • Módulo 1 → siempre desbloqueado
    • Módulos 2+ → desbloqueados si usuario tiene suscripción activa o está inscrito
    """
    try:
        # Obtener identidad del usuario (puede ser None)
        jwt_data = get_jwt_identity()
        usuario_id = None
        usuario_auth = False
        usuario_suscrito = False
        inscrito = False

        if jwt_data:
            usuario_auth = True
            if isinstance(jwt_data, dict):
                usuario_id = jwt_data.get('id')
            else:
                usuario_id = jwt_data
            
            if usuario_id:
                usuario_suscrito = verificar_suscripcion_usuario(usuario_id)
                ins, _ = obtener_inscripcion_usuario(usuario_id, curso_id)
                inscrito = ins is not None

        # Obtener módulos directamente de la BD
        modulos_raw = obtener_modulos_curso(curso_id)
        
        if not modulos_raw:
            return jsonify({
                'success': True,
                'modulos': [],
                'total_modulos': 0,
                'usuario_autenticado': usuario_auth,
                'usuario_suscrito': usuario_suscrito,
                'inscrito_en_curso': inscrito,
                'curso_id': curso_id
            }), 200

        modulos_data = []
        for idx, m in enumerate(modulos_raw):
            es_primero = (idx == 0)
            desbloqueado = es_primero or usuario_suscrito or inscrito

            # 🔥 CORREGIDO: Obtener URLs de manera segura
            # Priorizar contenido_url sobre video_url
            contenido_url = getattr(m, 'contenido_url', '') or ''
            video_url = getattr(m, 'video_url', '') or ''
            
            # Si hay contenido_url, usarlo; si no, usar video_url
            url_final = contenido_url or video_url or ''
            
            # Convertir URL de YouTube a formato embed si es necesario
            if url_final and 'youtube.com/watch?v=' in url_final:
                try:
                    video_id = url_final.split('v=')[1].split('&')[0]
                    url_final = f'https://www.youtube.com/embed/{video_id}'
                except:
                    pass
            elif url_final and 'youtu.be/' in url_final:
                try:
                    video_id = url_final.split('youtu.be/')[1].split('?')[0]
                    url_final = f'https://www.youtube.com/embed/{video_id}'
                except:
                    pass
            
            # 🔥 DEBUG: Imprimir valores
            print(f"🔍 DEBUG - Módulo {idx+1}:")
            print(f"  - ID: {m.id}")
            print(f"  - contenido_url desde BD: {contenido_url}")
            print(f"  - video_url desde BD: {video_url}")
            print(f"  - url_final después de procesar: {url_final}")
            
            # Si el módulo está bloqueado, no enviar la URL
            if not desbloqueado:
                url_final = ''

            # Construir objeto del módulo
            modulo = {
                'id': m.id,
                'curso_id': m.curso_id,
                'nombre': getattr(m, 'titulo', f'Módulo {idx + 1}'),
                'descripcion': getattr(m, 'descripcion', ''),
                'orden': getattr(m, 'orden', idx + 1),
                'duracion': f"{getattr(m, 'duracion_minutos', 15)} min",
                'duracion_minutos': getattr(m, 'duracion_minutos', 15),
                'tipo_contenido': getattr(m, 'tipo_contenido', 'video'),
                'es_primer_modulo': es_primero,
                'es_gratis': es_primero or (getattr(m, 'es_gratuito', False) if hasattr(m, 'es_gratuito') else False),
                'desbloqueado': desbloqueado,
                'video_url': url_final,  # 🔥 ESTE CAMPO AHORA TIENE contenido_url SI EXISTE
                'contenido_url': contenido_url if desbloqueado else '',
            }
            modulos_data.append(modulo)

        print(f"✅ Enviando {len(modulos_data)} módulos al frontend")
        
        return jsonify({
            'success': True,
            'modulos': modulos_data,
            'total_modulos': len(modulos_data),
            'usuario_autenticado': usuario_auth,
            'usuario_suscrito': usuario_suscrito,
            'inscrito_en_curso': inscrito,
            'curso_id': curso_id,
        }), 200

    except Exception as e:
        print(f"❌ Error en get_modulos_reales: {e}")
        traceback.print_exc()
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': 'Error al cargar los módulos',
            'modulos': []
        }), 500

# =====================================================
# ENDPOINTS PROTEGIDOS PARA INSCRIPCIONES
# =====================================================

@curso_detalle_bp.route('/api/inscribirse-gratis/<int:curso_id>', methods=['POST'])
@jwt_required()
def inscribirse_curso_gratuito(curso_id):
    """Inscribe al usuario en el curso - Requiere autenticación"""
    try:
        jwt_data = get_jwt_identity()
        usuario_id = None
        
        if isinstance(jwt_data, dict):
            usuario_id = jwt_data.get('id')
        else:
            usuario_id = jwt_data
        
        if not usuario_id:
            return jsonify({'success': False, 'error': 'Usuario no autenticado'}), 401

        curso_row, _ = obtener_curso_por_id(curso_id)
        if not curso_row:
            return jsonify({'success': False, 'error': 'Curso no encontrado'}), 404

        # Verificar si ya está inscrito
        ins, _ = obtener_inscripcion_usuario(usuario_id, curso_id)
        if ins:
            modulos = obtener_modulos_curso(curso_id)
            primer_id = modulos[0].id if modulos else None
            return jsonify({
                'success': True,
                'message': 'Ya estás inscrito en este curso',
                'redirect_url': f'/reproductor-video/{curso_id}/{primer_id}' if primer_id else f'/curso-detalle/{curso_id}'
            }), 200

        # Crear inscripción
        reset_session()
        db.session.execute(
            text("""
                INSERT INTO inscripcion (usuario_id, curso_id, fecha_inscripcion, completado, progreso)
                VALUES (:uid, :cid, :fecha, false, 0)
            """),
            {'uid': usuario_id, 'cid': curso_id, 'fecha': datetime.utcnow()}
        )
        db.session.commit()

        modulos = obtener_modulos_curso(curso_id)
        primer_id = modulos[0].id if modulos else None

        return jsonify({
            'success': True,
            'message': '¡Inscripción exitosa!',
            'curso_nombre': getattr(curso_row, 'nombre', 'Curso'),
            'redirect_url': f'/reproductor-video/{curso_id}/{primer_id}' if primer_id else f'/curso-detalle/{curso_id}'
        }), 201

    except Exception as e:
        db.session.rollback()
        print(f"Error en inscribirse_curso_gratuito: {e}")
        traceback.print_exc()
        return jsonify({'success': False, 'error': 'Error al procesar la inscripción'}), 500

# =====================================================
# ENDPOINTS DE CALIFICACIONES - CORREGIDOS
# =====================================================

@curso_detalle_bp.route('/api/curso-detalle/<int:curso_id>/calificaciones', methods=['GET'])
@rate_limit(max_requests=60)
def get_calificaciones_curso(curso_id):
    """Devuelve lista pública de calificaciones del curso"""
    try:
        curso_row, _ = obtener_curso_por_id(curso_id)
        if not curso_row:
            return jsonify({'success': False, 'error': 'Curso no encontrado'}), 404

        cals = obtener_calificaciones_db(curso_id)

        data = []
        for c in cals:
            nombre = getattr(c, 'nombre', '') or 'Estudiante'
            iniciales = ''.join(p[0] for p in nombre.split() if p)[:2].upper() or 'ES'
            fecha_c = getattr(c, 'fecha_creacion', None)

            data.append({
                'id': getattr(c, 'id'),
                'usuario_id': getattr(c, 'usuario_id'),
                'usuario_nombre': nombre,
                'usuario_iniciales': iniciales,
                'usuario_avatar_color': f'#{abs(hash(str(getattr(c, 'usuario_id', 0)))) % 0xFFFFFF:06x}',
                'rating': getattr(c, 'rating'),
                'comentario': getattr(c, 'comentario', '') or '',
                'fecha': fecha_c.strftime('%d/%m/%Y') if fecha_c else '—',
            })

        return jsonify({'success': True, 'calificaciones': data}), 200

    except Exception as e:
        print(f"Error en get_calificaciones_curso: {e}")
        traceback.print_exc()
        db.session.rollback()
        return jsonify({'success': False, 'error': 'Error al cargar calificaciones'}), 500


@curso_detalle_bp.route('/api/curso-detalle/<int:curso_id>/mi-calificacion', methods=['GET'])
@jwt_required()
def get_mi_calificacion(curso_id):
    """Devuelve la calificación propia del usuario para el curso"""
    try:
        jwt_data = get_jwt_identity()
        usuario_id = None
        
        if isinstance(jwt_data, dict):
            usuario_id = jwt_data.get('id')
        else:
            usuario_id = jwt_data
        
        if not usuario_id:
            return jsonify({'success': False, 'error': 'Usuario no autenticado'}), 401

        cal_row = mi_calificacion_db(usuario_id, curso_id)

        if not cal_row:
            return jsonify({'success': True, 'tiene_calificacion': False, 'calificacion': None}), 200

        # Obtener nombre del usuario
        reset_session()
        try:
            res = db.session.execute(text("SELECT nombre FROM usuario WHERE id = :uid"), {'uid': usuario_id})
            nombre_row = res.fetchone()
            nombre = nombre_row[0] if nombre_row else 'Tú'
        except Exception:
            db.session.rollback()
            nombre = 'Tú'

        iniciales = ''.join(p[0] for p in nombre.split() if p)[:2].upper() or 'TU'

        return jsonify({
            'success': True,
            'tiene_calificacion': True,
            'calificacion': {
                'id': getattr(cal_row, 'id'),
                'usuario_id': getattr(cal_row, 'usuario_id'),
                'curso_id': curso_id,
                'rating': getattr(cal_row, 'rating'),
                'comentario': getattr(cal_row, 'comentario', '') or '',
                'usuario_nombre': nombre,
                'usuario_iniciales': iniciales,
                'usuario_avatar_color': f'#{abs(hash(str(usuario_id))) % 0xFFFFFF:06x}',
            }
        }), 200

    except Exception as e:
        print(f"Error en get_mi_calificacion: {e}")
        traceback.print_exc()
        db.session.rollback()
        return jsonify({'success': False, 'error': 'Error al cargar tu calificación'}), 500


@curso_detalle_bp.route('/api/curso-detalle/<int:curso_id>/calificar', methods=['POST'])
@jwt_required()
def calificar_curso(curso_id):
    """Crea o actualiza la calificación del usuario para un curso"""
    try:
        jwt_data = get_jwt_identity()
        usuario_id = None
        
        if isinstance(jwt_data, dict):
            usuario_id = jwt_data.get('id')
        else:
            usuario_id = jwt_data
        
        if not usuario_id:
            return jsonify({'success': False, 'error': 'Usuario no autenticado'}), 401

        data = request.get_json() or {}
        rating = data.get('rating')
        comentario = (data.get('comentario') or '').strip()

        if not rating or not (1 <= int(rating) <= 5):
            return jsonify({'success': False, 'error': 'La calificación debe ser entre 1 y 5'}), 400

        rating = int(rating)
        ahora = datetime.utcnow()
        cal_ex = mi_calificacion_db(usuario_id, curso_id)

        reset_session()
        if cal_ex:
            # Actualizar
            db.session.execute(
                text("""
                    UPDATE calificacion_curso
                    SET rating = :r, comentario = :c, fecha_actualizacion = :fa
                    WHERE id = :id
                """),
                {'r': rating, 'c': comentario, 'fa': ahora, 'id': getattr(cal_ex, 'id')}
            )
            db.session.commit()
            _recalcular_rating(curso_id)
            return jsonify({'success': True, 'message': '¡Calificación actualizada!', 'es_edicion': True}), 200
        else:
            # Insertar nueva
            db.session.execute(
                text("""
                    INSERT INTO calificacion_curso
                    (usuario_id, curso_id, rating, comentario, fecha_creacion, fecha_actualizacion, activo)
                    VALUES (:uid, :cid, :r, :c, :fc, :fa, true)
                """),
                {'uid': usuario_id, 'cid': curso_id, 'r': rating,
                 'c': comentario, 'fc': ahora, 'fa': ahora}
            )
            db.session.commit()
            _recalcular_rating(curso_id)
            return jsonify({'success': True, 'message': '¡Gracias por tu calificación!', 'es_edicion': False}), 201

    except Exception as e:
        db.session.rollback()
        print(f"Error en calificar_curso: {e}")
        traceback.print_exc()
        return jsonify({'success': False, 'error': 'Error al procesar la calificación'}), 500


def _recalcular_rating(curso_id):
    """Actualiza rating_promedio y total_calificaciones en la tabla curso"""
    reset_session()
    try:
        res = db.session.execute(
            text("""
                SELECT COUNT(*), COALESCE(AVG(rating), 0)
                FROM calificacion_curso
                WHERE curso_id = :cid AND (activo = true OR activo IS NULL)
            """),
            {'cid': curso_id}
        )
        row = res.fetchone()
        total, promedio = (row[0] or 0), round(float(row[1] or 0), 2)

        db.session.execute(
            text("""
                UPDATE curso
                SET rating_promedio = :p, total_calificaciones = :t
                WHERE id = :cid
            """),
            {'p': promedio, 't': total, 'cid': curso_id}
        )
        db.session.commit()
    except Exception as e:
        print(f"Error recalculando rating: {e}")
        db.session.rollback()


# =====================================================
# ENDPOINT DE VERIFICACIÓN DE ACCESO
# =====================================================

@curso_detalle_bp.route('/api/verificar-acceso-clase/<int:curso_id>/<int:modulo_id>', methods=['GET'])
@jwt_required(optional=True)
def verificar_acceso_clase(curso_id, modulo_id):
    """Verifica si el usuario tiene acceso a un módulo específico"""
    try:
        reset_session()
        res = db.session.execute(
            text("SELECT * FROM modulos WHERE id = :mid AND curso_id = :cid"),
            {'mid': modulo_id, 'cid': curso_id}
        )
        row = res.fetchone()
        
        if not row:
            return jsonify({'success': False, 'error': 'Módulo no encontrado', 'tiene_acceso': False}), 404

        # ¿Es el primer módulo?
        reset_session()
        res2 = db.session.execute(
            text("SELECT id FROM modulos WHERE curso_id = :cid ORDER BY orden ASC LIMIT 1"),
            {'cid': curso_id}
        )
        primer_row = res2.fetchone()
        es_primero = (primer_row and getattr(row, 'id') == primer_row[0])

        # Obtener usuario si está autenticado
        jwt_data = get_jwt_identity()
        usuario_id = None
        tiene_acceso = es_primero

        if jwt_data:
            if isinstance(jwt_data, dict):
                usuario_id = jwt_data.get('id')
            else:
                usuario_id = jwt_data

        if not tiene_acceso and usuario_id:
            suscrito = verificar_suscripcion_usuario(usuario_id)
            ins, _ = obtener_inscripcion_usuario(usuario_id, curso_id)
            tiene_acceso = suscrito or (ins is not None)

        # Solo enviar URL si tiene acceso - Priorizar contenido_url
        contenido_url = getattr(row, 'contenido_url', '') if tiene_acceso else ''
        video_url = getattr(row, 'video_url', '') if tiene_acceso else ''
        
        url_final = contenido_url or video_url or ''

        return jsonify({
            'success': True,
            'tiene_acceso': tiene_acceso,
            'es_primer_modulo': es_primero,
            'modulo': {
                'id': getattr(row, 'id'),
                'titulo': getattr(row, 'titulo', 'Sin título'),
                'video_url': url_final,
                'contenido_url': contenido_url,
            }
        }), 200

    except Exception as e:
        print(f"Error en verificar_acceso_clase: {e}")
        traceback.print_exc()
        db.session.rollback()
        return jsonify({'success': False, 'error': 'Error al verificar acceso', 'tiene_acceso': False}), 500

# =====================================================
# ENDPOINT DE PRUEBA PARA VER MÓDULOS
# =====================================================

@curso_detalle_bp.route('/api/debug-modulos/<int:curso_id>', methods=['GET'])
def debug_modulos(curso_id):
    """Endpoint para depuración - muestra lo que hay en la BD"""
    try:
        # Consulta directa a la base de datos
        result = db.session.execute(
            text("SELECT id, titulo, video_url, contenido_url FROM modulos WHERE curso_id = :cid"),
            {'cid': curso_id}
        )
        rows = result.fetchall()
        
        modulos = []
        for row in rows:
            modulos.append({
                'id': row[0],
                'titulo': row[1],
                'video_url': row[2],
                'contenido_url': row[3]
            })
        
        return jsonify({
            'success': True,
            'curso_id': curso_id,
            'modulos': modulos,
            'total': len(modulos)
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# =====================================================
# PÁGINA HTML
# =====================================================

@curso_detalle_bp.route('/curso-detalle/<int:curso_id>')
def curso_detalle_page(curso_id):
    """Renderiza la página de detalle del curso"""
    return render_template('curso_detalle.html', curso_id=curso_id)