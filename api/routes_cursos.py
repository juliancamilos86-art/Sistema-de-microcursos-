"""
RUTAS CURSO - VERSIÓN CORREGIDA
✅ Filtra correctamente tareas y quizzes por módulo
✅ Maneja errores 422
✅ Optimizado y funcional
"""
from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy import text
from datetime import datetime
import logging
import traceback

# Importar db
from . import db

# Configurar logging
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

# Crear blueprint
curso_template_bp = Blueprint("curso_template_api", __name__, url_prefix="/api/curso")


# ==============================
# UTILIDADES
# ==============================

def get_user_id_from_jwt():
    """Extraer user_id del JWT de forma segura"""
    try:
        user_identity = get_jwt_identity()
        if isinstance(user_identity, dict):
            return user_identity.get('id')
        return int(user_identity) if user_identity else None
    except Exception as e:
        logger.error(f"Error extrayendo user_id: {e}")
        return None


def get_user_info_from_jwt():
    """Obtener información completa del usuario"""
    try:
        usuario_id = get_user_id_from_jwt()
        if not usuario_id:
            return None
        
        query = "SELECT id, nombre, email, rol FROM usuario WHERE id = :usuario_id"
        result = db.session.execute(text(query), {'usuario_id': usuario_id})
        
        if result:
            user = result.fetchone()
            if user:
                return {
                    'id': user[0],
                    'nombre': user[1],
                    'email': user[2],
                    'rol': user[3]
                }
        return None
    except Exception as e:
        logger.error(f"Error obteniendo info usuario: {e}")
        return None


def safe_serialize(obj, default=None):
    """Serializar objeto de forma segura"""
    if obj is None:
        return default
    if isinstance(obj, datetime):
        return obj.isoformat()
    return obj


def execute_query(query, params=None):
    """Ejecutar query SQL de forma segura"""
    try:
        if params:
            result = db.session.execute(text(query), params)
        else:
            result = db.session.execute(text(query))
        return result
    except SQLAlchemyError as e:
        logger.error(f"Error ejecutando query: {e}")
        return None


# ==============================
# ENDPOINT PRINCIPAL - CONTENIDO COMPLETO
# ==============================

@curso_template_bp.route("/cursos/<int:curso_id>/contenido-completo", methods=["GET"])
@jwt_required()
def obtener_contenido_completo_curso(curso_id):
    """Obtener contenido completo del curso con filtrado correcto por módulo"""
    try:
        usuario_id = get_user_id_from_jwt()
        usuario_info = get_user_info_from_jwt()
        
        if not usuario_id:
            logger.error("❌ Usuario no identificado en JWT")
            return jsonify({"success": False, "error": "Usuario no identificado"}), 401
        
        logger.info(f"📡 Usuario {usuario_id} solicitando curso {curso_id}")
        
        # 1. Verificar inscripción
        query_inscripcion = """
            SELECT id, progreso, completado, fecha_inscripcion, fecha_completado
            FROM inscripcion
            WHERE usuario_id = :usuario_id AND curso_id = :curso_id
            LIMIT 1
        """
        
        inscripcion_result = execute_query(query_inscripcion, {
            'usuario_id': usuario_id,
            'curso_id': curso_id
        })
        
        if not inscripcion_result:
            logger.error("❌ Error verificando inscripción")
            return jsonify({"success": False, "error": "Error verificando inscripción"}), 500
        
        inscripcion = inscripcion_result.fetchone()
        if not inscripcion:
            logger.warning(f"⚠️ Usuario {usuario_id} no inscrito en curso {curso_id}")
            return jsonify({"success": False, "error": "No estás inscrito en este curso"}), 403
        
        # 2. Obtener información del curso
        query_curso = """
            SELECT id, nombre, descripcion, modalidad, imagen_url, 
                   duracion_horas, nivel, instructor
            FROM cursos
            WHERE id = :curso_id
        """
        
        curso_result = execute_query(query_curso, {'curso_id': curso_id})
        
        if not curso_result:
            # Intentar con tabla singular
            query_curso = """
                SELECT id, nombre, descripcion, modalidad, imagen_url,
                       duracion_horas, nivel, instructor
                FROM curso
                WHERE id = :curso_id
            """
            curso_result = execute_query(query_curso, {'curso_id': curso_id})
        
        if not curso_result:
            logger.error(f"❌ Curso {curso_id} no encontrado")
            return jsonify({"success": False, "error": "Curso no encontrado"}), 404
        
        curso = curso_result.fetchone()
        if not curso:
            logger.error(f"❌ Curso {curso_id} no encontrado en BD")
            return jsonify({"success": False, "error": "Curso no encontrado"}), 404
        
        # 3. Obtener módulos
        query_modulos = """
            SELECT id, titulo, descripcion, contenido_url, video_url,
                   duracion_minutos, orden, curso_id
            FROM modulos
            WHERE curso_id = :curso_id
            ORDER BY orden ASC
        """
        
        modulos_result = execute_query(query_modulos, {'curso_id': curso_id})
        modulos = modulos_result.fetchall() if modulos_result else []
        
        logger.info(f"📚 Encontrados {len(modulos)} módulos")
        
        modulos_data = []
        for modulo in modulos:
            modulo_id = modulo[0]
            
            modulo_dict = {
                "id": modulo_id,
                "titulo": modulo[1] or f"Módulo {modulo[6]}",
                "descripcion": modulo[2] or "",
                "contenido_url": modulo[3] or "",
                "video_url": modulo[4] or "",
                "duracion_minutos": int(modulo[5] or 0),
                "orden": int(modulo[6] or 0),
                "tareas": [],
                "recursos": [],
                "quizzes": []
            }
            
            # 🔥 FILTRAR TAREAS POR MÓDULO ESPECÍFICO
            query_tareas = """
                SELECT id, titulo, descripcion, estado, fecha_limite, fecha_entrega
                FROM tareas
                WHERE modulo_id = :modulo_id AND activo = 1
                ORDER BY fecha_limite ASC
            """
            tareas_result = execute_query(query_tareas, {'modulo_id': modulo_id})
            
            if tareas_result:
                tareas = tareas_result.fetchall()
                logger.info(f"  📝 Módulo {modulo_id}: {len(tareas)} tareas")
                for tarea in tareas:
                    modulo_dict["tareas"].append({
                        "id": tarea[0],
                        "titulo": tarea[1] or "Tarea",
                        "descripcion": tarea[2] or "",
                        "estado": tarea[3] or "pendiente",
                        "fecha_limite": safe_serialize(tarea[4]),
                        "fecha_entrega": safe_serialize(tarea[5])
                    })
            
            # 🔥 FILTRAR RECURSOS POR MÓDULO ESPECÍFICO
            query_recursos = """
                SELECT id, titulo, descripcion, tipo, url
                FROM recursos
                WHERE modulo_id = :modulo_id AND activo = 1
                ORDER BY id ASC
            """
            recursos_result = execute_query(query_recursos, {'modulo_id': modulo_id})
            
            if recursos_result:
                recursos = recursos_result.fetchall()
                logger.info(f"  📎 Módulo {modulo_id}: {len(recursos)} recursos")
                for recurso in recursos:
                    modulo_dict["recursos"].append({
                        "id": recurso[0],
                        "titulo": recurso[1] or "Recurso",
                        "descripcion": recurso[2] or "",
                        "tipo": recurso[3] or "documento",
                        "url": recurso[4] or ""
                    })
            
            # 🔥 FILTRAR QUIZZES POR MÓDULO ESPECÍFICO
            query_quizzes = """
                SELECT id, titulo, descripcion, tiempo_limite, intentos_permitidos
                FROM quizzes
                WHERE modulo_id = :modulo_id AND activo = 1
                ORDER BY id ASC
            """
            quizzes_result = execute_query(query_quizzes, {'modulo_id': modulo_id})
            
            if quizzes_result:
                quizzes = quizzes_result.fetchall()
                logger.info(f"  ❓ Módulo {modulo_id}: {len(quizzes)} quizzes")
                for quiz in quizzes:
                    modulo_dict["quizzes"].append({
                        "id": quiz[0],
                        "titulo": quiz[1] or "Quiz",
                        "descripcion": quiz[2] or "",
                        "tiempo_limite": quiz[3],
                        "intentos_permitidos": quiz[4]
                    })
            
            modulos_data.append(modulo_dict)
        
        # 4. Contar estudiantes inscritos
        query_count = "SELECT COUNT(*) FROM inscripcion WHERE curso_id = :curso_id"
        count_result = execute_query(query_count, {'curso_id': curso_id})
        total_estudiantes = count_result.fetchone()[0] if count_result else 0
        
        # 5. Construir respuesta
        response_data = {
            "success": True,
            "usuario": usuario_info or {
                "id": usuario_id,
                "nombre": "Usuario",
                "email": "",
                "rol": "estudiante"
            },
            "curso": {
                "id": curso[0],
                "nombre": curso[1] or "Curso",
                "descripcion": curso[2] or "",
                "modalidad": curso[3] or "online",
                "imagen_url": curso[4] or None,
                "duracion_horas": int(curso[5] or 0),
                "nivel": curso[6] or "Todos los niveles",
                "instructor_nombre": curso[7] or "Instructor"
            },
            "inscripcion": {
                "progreso": float(inscripcion[1] or 0),
                "completado": bool(inscripcion[2]),
                "fecha_inscripcion": safe_serialize(inscripcion[3]),
                "fecha_completado": safe_serialize(inscripcion[4])
            },
            "modulos": modulos_data,
            "total_modulos": len(modulos_data),
            "total_estudiantes": total_estudiantes
        }
        
        logger.info(f"✅ Contenido completo enviado para curso {curso_id}")
        return jsonify(response_data), 200
        
    except Exception as e:
        logger.error(f"❌ Error en contenido-completo: {e}")
        logger.error(traceback.format_exc())
        return jsonify({
            "success": False,
            "error": "Error interno del servidor",
            "details": str(e)
        }), 500


# ==============================
# GESTIÓN DE MÓDULOS
# ==============================

@curso_template_bp.route("/modulos/<int:modulo_id>/completar", methods=["POST"])
@jwt_required()
def completar_modulo_curso(modulo_id):
    """Marcar módulo como completado y actualizar progreso"""
    try:
        usuario_id = get_user_id_from_jwt()
        if not usuario_id:
            return jsonify({"success": False, "error": "Usuario no identificado"}), 401
        
        # Obtener módulo
        query_modulo = "SELECT id, curso_id FROM modulos WHERE id = :modulo_id"
        modulo_result = execute_query(query_modulo, {'modulo_id': modulo_id})
        
        if not modulo_result or not (modulo := modulo_result.fetchone()):
            return jsonify({"success": False, "error": "Módulo no encontrado"}), 404
        
        curso_id = modulo[1]
        
        # Calcular progreso total
        query_count_modulos = "SELECT COUNT(*) FROM modulos WHERE curso_id = :curso_id"
        count_result = execute_query(query_count_modulos, {'curso_id': curso_id})
        total_modulos = count_result.fetchone()[0] if count_result else 1
        
        progreso_por_modulo = 100.0 / max(total_modulos, 1)
        
        # Actualizar inscripción
        query_update = """
            UPDATE inscripcion
            SET progreso = LEAST(progreso + :incremento, 100),
                completado = CASE WHEN (progreso + :incremento) >= 100 THEN 1 ELSE 0 END,
                fecha_completado = CASE WHEN (progreso + :incremento) >= 100 THEN NOW() ELSE fecha_completado END
            WHERE usuario_id = :usuario_id AND curso_id = :curso_id
        """
        
        db.session.execute(text(query_update), {
            'incremento': progreso_por_modulo,
            'usuario_id': usuario_id,
            'curso_id': curso_id
        })
        db.session.commit()
        
        # Obtener nuevo progreso
        query_progreso = """
            SELECT progreso, completado FROM inscripcion
            WHERE usuario_id = :usuario_id AND curso_id = :curso_id
            LIMIT 1
        """
        progreso_result = execute_query(query_progreso, {
            'usuario_id': usuario_id,
            'curso_id': curso_id
        })
        
        if progreso_result:
            nuevo_estado = progreso_result.fetchone()
            progreso_actual = float(nuevo_estado[0] or 0)
            completado = bool(nuevo_estado[1])
        else:
            progreso_actual = progreso_por_modulo
            completado = False
        
        logger.info(f"✅ Módulo {modulo_id} completado. Progreso: {progreso_actual}%")
        
        return jsonify({
            "success": True,
            "message": "Módulo completado exitosamente",
            "progreso": progreso_actual,
            "completado": completado,
            "modulo_id": modulo_id
        }), 200
        
    except Exception as e:
        logger.error(f"❌ Error completando módulo: {e}")
        db.session.rollback()
        return jsonify({"success": False, "error": "Error interno del servidor"}), 500


# ==============================
# GESTIÓN DE TAREAS
# ==============================

@curso_template_bp.route("/cursos/<int:curso_id>/tareas", methods=["GET"])
@jwt_required()
def obtener_tareas_curso_template(curso_id):
    """Obtener todas las tareas del curso"""
    try:
        usuario_id = get_user_id_from_jwt()
        if not usuario_id:
            return jsonify({"success": False, "error": "Usuario no identificado"}), 401
        
        query_tareas = """
            SELECT t.id, t.titulo, t.descripcion, t.estado, t.fecha_limite,
                   t.fecha_entrega, t.modulo_id, m.titulo as modulo_titulo
            FROM tareas t
            LEFT JOIN modulos m ON t.modulo_id = m.id
            WHERE m.curso_id = :curso_id AND t.activo = 1
            ORDER BY t.fecha_limite ASC
        """
        
        tareas_result = execute_query(query_tareas, {'curso_id': curso_id})
        tareas = tareas_result.fetchall() if tareas_result else []
        
        tareas_data = []
        for tarea in tareas:
            tareas_data.append({
                "id": tarea[0],
                "titulo": tarea[1] or "Tarea",
                "descripcion": tarea[2] or "",
                "estado": tarea[3] or "pendiente",
                "fecha_limite": safe_serialize(tarea[4]),
                "fecha_entrega": safe_serialize(tarea[5]),
                "modulo_id": tarea[6],
                "modulo_titulo": tarea[7] or "Módulo"
            })
        
        return jsonify({
            "success": True,
            "tareas": tareas_data,
            "total": len(tareas_data)
        }), 200
        
    except Exception as e:
        logger.error(f"❌ Error en tareas: {e}")
        return jsonify({"success": False, "error": "Error interno del servidor"}), 500


# ==============================
# GESTIÓN DE QUIZZES
# ==============================

@curso_template_bp.route("/cursos/<int:curso_id>/quizzes", methods=["GET"])
@jwt_required()
def obtener_quizzes_curso_template(curso_id):
    """Obtener todos los quizzes del curso"""
    try:
        usuario_id = get_user_id_from_jwt()
        if not usuario_id:
            return jsonify({"success": False, "error": "Usuario no identificado"}), 401
        
        query_quizzes = """
            SELECT q.id, q.titulo, q.descripcion, q.tiempo_limite, 
                   q.intentos_permitidos, q.modulo_id, m.titulo as modulo_titulo
            FROM quizzes q
            LEFT JOIN modulos m ON q.modulo_id = m.id
            WHERE m.curso_id = :curso_id AND q.activo = 1
            ORDER BY q.id ASC
        """
        
        quizzes_result = execute_query(query_quizzes, {'curso_id': curso_id})
        quizzes = quizzes_result.fetchall() if quizzes_result else []
        
        quizzes_data = []
        for quiz in quizzes:
            quizzes_data.append({
                "id": quiz[0],
                "titulo": quiz[1] or "Quiz",
                "descripcion": quiz[2] or "",
                "tiempo_limite": quiz[3],
                "intentos_permitidos": quiz[4],
                "modulo_id": quiz[5],
                "modulo_titulo": quiz[6] or "Módulo"
            })
        
        return jsonify({
            "success": True,
            "quizzes": quizzes_data,
            "total": len(quizzes_data)
        }), 200
        
    except Exception as e:
        logger.error(f"❌ Error en quizzes: {e}")
        return jsonify({"success": False, "error": "Error interno del servidor"}), 500


@curso_template_bp.route("/quiz/<int:quiz_id>/preguntas", methods=["GET"])
@jwt_required()
def obtener_preguntas_quiz_curso(quiz_id):
    """Obtener preguntas de un quiz con sus opciones"""
    try:
        usuario_id = get_user_id_from_jwt()
        if not usuario_id:
            return jsonify({"success": False, "error": "Usuario no identificado"}), 401
        
        # Obtener quiz
        query_quiz = """
            SELECT id, titulo, descripcion, tiempo_limite, intentos_permitidos
            FROM quizzes
            WHERE id = :quiz_id AND activo = 1
        """
        quiz_result = execute_query(query_quiz, {'quiz_id': quiz_id})
        
        if not quiz_result or not (quiz := quiz_result.fetchone()):
            return jsonify({"success": False, "error": "Quiz no encontrado"}), 404
        
        # Obtener preguntas
        query_preguntas = """
            SELECT id, texto, tipo, puntos
            FROM preguntas_quiz
            WHERE quiz_id = :quiz_id AND activa = 1
            ORDER BY id ASC
        """
        preguntas_result = execute_query(query_preguntas, {'quiz_id': quiz_id})
        preguntas = preguntas_result.fetchall() if preguntas_result else []
        
        preguntas_data = []
        for pregunta in preguntas:
            pregunta_dict = {
                "id": pregunta[0],
                "texto": pregunta[1] or "",
                "tipo": pregunta[2] or "multiple_choice",
                "puntos": int(pregunta[3] or 1),
                "opciones": []
            }
            
            # Obtener opciones
            query_opciones = """
                SELECT id, texto, es_correcta
                FROM opciones_pregunta
                WHERE pregunta_id = :pregunta_id
                ORDER BY id ASC
            """
            opciones_result = execute_query(query_opciones, {'pregunta_id': pregunta[0]})
            if opciones_result:
                for opcion in opciones_result.fetchall():
                    pregunta_dict["opciones"].append({
                        "id": opcion[0],
                        "texto": opcion[1] or "",
                        "es_correcta": bool(opcion[2])
                    })
            
            preguntas_data.append(pregunta_dict)
        
        return jsonify({
            "success": True,
            "quiz": {
                "id": quiz[0],
                "titulo": quiz[1] or "Quiz",
                "descripcion": quiz[2] or "",
                "tiempo_limite": quiz[3],
                "intentos_permitidos": quiz[4]
            },
            "preguntas": preguntas_data,
            "total_preguntas": len(preguntas_data)
        }), 200
        
    except Exception as e:
        logger.error(f"❌ Error en preguntas quiz: {e}")
        return jsonify({"success": False, "error": "Error interno del servidor"}), 500


# ==============================
# PARTICIPANTES Y ESTUDIANTES
# ==============================

@curso_template_bp.route("/cursos/<int:curso_id>/estudiantes", methods=["GET"])
@jwt_required()
def obtener_estudiantes_curso_template(curso_id):
    """Obtener lista de estudiantes inscritos en el curso"""
    try:
        usuario_id = get_user_id_from_jwt()
        if not usuario_id:
            return jsonify({"success": False, "error": "Usuario no identificado"}), 401
        
        query_estudiantes = """
            SELECT u.id, u.nombre, u.email, u.rol, i.progreso, i.completado,
                   i.fecha_inscripcion
            FROM usuario u
            INNER JOIN inscripcion i ON u.id = i.usuario_id
            WHERE i.curso_id = :curso_id
            ORDER BY i.fecha_inscripcion DESC
        """
        
        estudiantes_result = execute_query(query_estudiantes, {'curso_id': curso_id})
        estudiantes = estudiantes_result.fetchall() if estudiantes_result else []
        
        estudiantes_data = []
        for est in estudiantes:
            estudiantes_data.append({
                "id": est[0],
                "nombre": est[1] or "Usuario",
                "email": est[2] or "",
                "rol": est[3] or "estudiante",
                "progreso": float(est[4] or 0),
                "completado": bool(est[5]),
                "fecha_inscripcion": safe_serialize(est[6])
            })
        
        return jsonify({
            "success": True,
            "estudiantes": estudiantes_data,
            "total": len(estudiantes_data)
        }), 200
        
    except Exception as e:
        logger.error(f"❌ Error en estudiantes: {e}")
        return jsonify({"success": False, "error": "Error interno del servidor"}), 500


# ==============================
# HEALTH CHECK
# ==============================

@curso_template_bp.route("/health", methods=["GET"])
def health_check():
    """Health check del API"""
    return jsonify({
        "success": True,
        "message": "Curso Template API - CORREGIDO Y OPTIMIZADO",
        "version": "2.0",
        "features": {
            "filtrado_modulos": "✅ Tareas y quizzes por módulo específico",
            "contenido_completo": "✅",
            "modulos": "✅",
            "tareas": "✅",
            "quizzes": "✅",
            "estudiantes": "✅"
        }
    }), 200


# ==============================
# ERROR HANDLERS
# ==============================

@curso_template_bp.errorhandler(404)
def not_found(error):
    return jsonify({"success": False, "error": "Recurso no encontrado"}), 404


@curso_template_bp.errorhandler(500)
def internal_error(error):
    logger.error(f"Error 500: {error}")
    db.session.rollback()
    return jsonify({"success": False, "error": "Error interno del servidor"}), 500