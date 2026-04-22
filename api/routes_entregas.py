"""
routes_entregas.py - Rutas específicas para manejo de entregas
"""
import os
import logging
from datetime import datetime
from functools import wraps

from flask import Blueprint, jsonify, request
from flask_jwt_extended import verify_jwt_in_request

from api import db
from api.models import Usuario, Curso, Modulo, Tarea, Entrega
from api.jwt_utils import get_current_user_id

logging.basicConfig(level=logging.ERROR)
logger = logging.getLogger(__name__)

# Crear blueprint específico para entregas
entregas_bp = Blueprint("entregas_routes", __name__, url_prefix="/api/admin")

# Decorador para admin
def admin_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        verify_jwt_in_request()
        user_id = get_current_user_id()
        usuario = Usuario.query.get(user_id)
        if not usuario or usuario.rol != "admin":
            return jsonify({"success": False, "error": "Acceso denegado"}), 403
        return f(*args, **kwargs)
    return wrapper

# Decorador para admin o profe
def profe_o_admin_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        verify_jwt_in_request()
        user_id = get_current_user_id()
        usuario = Usuario.query.get(user_id)
        if not usuario or usuario.rol not in ["admin", "profe"]:
            return jsonify({"success": False, "error": "Acceso denegado"}), 403
        return f(*args, **kwargs)
    return wrapper

# ==========================
# ENTREGAS PENDIENTES
# ==========================
@entregas_bp.route('/entregas-pendientes', methods=['GET'])
@admin_required
def get_entregas_pendientes():
    try:
        # Obtener todas las entregas pendientes (estado = 'entregado')
        entregas = Entrega.query.filter_by(estado='entregado').all()
        
        result = []
        
        # Procesar entregas de tareas
        for entrega in entregas:
            tarea = Tarea.query.get(entrega.tarea_id)
            modulo = Modulo.query.get(tarea.modulo_id) if tarea else None
            curso = Curso.query.get(modulo.curso_id) if modulo else None
            estudiante = Usuario.query.get(entrega.usuario_id)
            
            result.append({
                'id': entrega.id,
                'tipo': 'tarea',
                'titulo': tarea.titulo if tarea else 'Tarea no encontrada',
                'estudiante': {
                    'id': estudiante.id,
                    'nombre': estudiante.nombre if estudiante else 'Usuario no encontrado',
                    'email': estudiante.email if estudiante else ''
                },
                'curso': {
                    'id': curso.id if curso else None,
                    'nombre': curso.nombre if curso else 'Curso no encontrado'
                },
                'modulo': {
                    'id': modulo.id if modulo else None,
                    'titulo': modulo.titulo if modulo else 'Módulo no encontrado'
                },
                'fecha_entrega': entrega.fecha_entrega.isoformat() if entrega.fecha_entrega else None,
                'estado': entrega.estado,
                'calificacion': entrega.calificacion,
                'tiene_calificacion': entrega.calificacion is not None
            })
        
        return jsonify({
            "success": True, 
            "entregas": result,
            "total": len(result)
        }), 200
        
    except Exception as e:
        logger.error(f"Error al obtener entregas pendientes: {str(e)}")
        return jsonify({
            "success": False, 
            "error": 'Error interno del servidor'
        }), 500

# ==========================
# TODAS LAS ENTREGAS
# ==========================
@entregas_bp.route('/entregas', methods=['GET'])
@profe_o_admin_required
def get_todas_entregas():
    try:
        user_id = get_current_user_id()
        usuario = Usuario.query.get(user_id)
        
        # Obtener estado de filtro si se proporciona
        estado = request.args.get('estado', '')
        
        # Base query
        if usuario.rol == "admin":
            entregas_query = Entrega.query
        else:  # Es profesor
            # Obtener cursos del profesor
            cursos_profesor = Curso.query.filter_by(instructor=usuario.nombre).all()
            cursos_ids = [curso.id for curso in cursos_profesor]
            
            if not cursos_ids:
                return jsonify({"success": True, "entregas": []}), 200
            
            # Obtener módulos de esos cursos
            modulos = Modulo.query.filter(Modulo.curso_id.in_(cursos_ids)).all()
            modulo_ids = [modulo.id for modulo in modulos]
            
            # Obtener tareas de esos módulos
            tareas = Tarea.query.filter(Tarea.modulo_id.in_(modulo_ids)).all()
            tarea_ids = [tarea.id for tarea in tareas]
            
            # Filtrar entregas por esas tareas
            entregas_query = Entrega.query.filter(Entrega.tarea_id.in_(tarea_ids))
        
        # Filtrar por estado si se especifica
        if estado:
            entregas_query = entregas_query.filter_by(estado=estado)
        
        # Ordenar por fecha de entrega descendente
        entregas = entregas_query.order_by(Entrega.fecha_entrega.desc()).all()
        
        result = []
        for entrega in entregas:
            tarea = Tarea.query.get(entrega.tarea_id)
            modulo = Modulo.query.get(tarea.modulo_id) if tarea else None
            curso = Curso.query.get(modulo.curso_id) if modulo else None
            estudiante = Usuario.query.get(entrega.usuario_id)
            
            result.append({
                'id': entrega.id,
                'tarea_titulo': tarea.titulo if tarea else 'Tarea no encontrada',
                'estudiante': {
                    'id': estudiante.id if estudiante else None,
                    'nombre': estudiante.nombre if estudiante else 'Usuario no encontrado',
                    'email': estudiante.email if estudiante else ''
                },
                'curso': {
                    'id': curso.id if curso else None,
                    'nombre': curso.nombre if curso else 'Curso no encontrado'
                },
                'modulo': {
                    'id': modulo.id if modulo else None,
                    'titulo': modulo.titulo if modulo else 'Módulo no encontrado'
                },
                'fecha_entrega': entrega.fecha_entrega.isoformat() if entrega.fecha_entrega else None,
                'estado': entrega.estado,
                'calificacion': entrega.calificacion,
                'comentario_profesor': entrega.comentario_profesor,
                'tiene_calificacion': entrega.calificacion is not None
            })
        
        return jsonify({
            "success": True, 
            "entregas": result,
            "total": len(result),
            "filtro_estado": estado if estado else "todos"
        }), 200
        
    except Exception as e:
        logger.error(f"Error al obtener todas las entregas: {str(e)}")
        return jsonify({
            "success": False, 
            "error": 'Error interno del servidor'
        }), 500

# ==========================
# CALIFICAR ENTREGA
# ==========================
@entregas_bp.route('/entregas/<int:entrega_id>/calificar', methods=['PUT'])
@profe_o_admin_required
def calificar_entrega(entrega_id):
    try:
        user_id = get_current_user_id()
        usuario = Usuario.query.get(user_id)
        
        entrega = Entrega.query.get(entrega_id)
        if not entrega:
            return jsonify({"success": False, "error": "Entrega no encontrada"}), 404
        
        # Verificar permisos si es profesor
        if usuario.rol == "profe":
            if entrega.tarea and entrega.tarea.modulo and entrega.tarea.modulo.curso:
                if entrega.tarea.modulo.curso.instructor != usuario.nombre:
                    return jsonify({"success": False, "error": "No tienes permiso para calificar esta entrega"}), 403
        
        data = request.get_json() or {}
        
        # Validar calificación
        if "calificacion" not in data:
            return jsonify({"success": False, "error": "La calificación es requerida"}), 400
        
        calificacion = float(data["calificacion"])
        puntos_maximos = entrega.tarea.puntos_maximos if entrega.tarea else 100
        
        if calificacion < 0 or calificacion > puntos_maximos:
            return jsonify({
                "success": False, 
                "error": f"La calificación debe estar entre 0 y {puntos_maximos}"
            }), 400
        
        # Actualizar entrega
        entrega.calificacion = calificacion
        entrega.comentario_profesor = data.get("comentario_profesor", "")
        entrega.estado = "calificado"
        entrega.fecha_calificacion = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify({
            "success": True, 
            "message": "Entrega calificada exitosamente",
            "entrega": {
                'id': entrega.id,
                'calificacion': entrega.calificacion,
                'estado': entrega.estado,
                'comentario_profesor': entrega.comentario_profesor,
                'fecha_calificacion': entrega.fecha_calificacion.isoformat() if entrega.fecha_calificacion else None
            }
        }), 200
        
    except Exception as e:
        db.session.rollback()
        logger.error(f"Error al calificar entrega: {str(e)}")
        return jsonify({
            "success": False, 
            "error": 'Error interno del servidor'
        }), 500

# ==========================
# OBTENER UNA ENTREGA ESPECÍFICA
# ==========================
@entregas_bp.route('/entregas/<int:entrega_id>', methods=['GET'])
@profe_o_admin_required
def get_entrega(entrega_id):
    try:
        user_id = get_current_user_id()
        usuario = Usuario.query.get(user_id)
        
        entrega = Entrega.query.get(entrega_id)
        if not entrega:
            return jsonify({"success": False, "error": "Entrega no encontrada"}), 404
        
        # Verificar permisos si es profesor
        if usuario.rol == "profe":
            if entrega.tarea and entrega.tarea.modulo and entrega.tarea.modulo.curso:
                if entrega.tarea.modulo.curso.instructor != usuario.nombre:
                    return jsonify({"success": False, "error": "No tienes permiso para ver esta entrega"}), 403
        
        tarea = Tarea.query.get(entrega.tarea_id)
        modulo = Modulo.query.get(tarea.modulo_id) if tarea else None
        curso = Curso.query.get(modulo.curso_id) if modulo else None
        estudiante = Usuario.query.get(entrega.usuario_id)
        
        entrega_data = {
            'id': entrega.id,
            'tarea': {
                'id': tarea.id if tarea else None,
                'titulo': tarea.titulo if tarea else 'Tarea no encontrada',
                'descripcion': tarea.descripcion if tarea else '',
                'puntos_maximos': tarea.puntos_maximos if tarea else 100,
                'tipo': tarea.tipo if tarea else 'archivo'
            },
            'estudiante': {
                'id': estudiante.id if estudiante else None,
                'nombre': estudiante.nombre if estudiante else 'Usuario no encontrado',
                'email': estudiante.email if estudiante else ''
            },
            'curso': {
                'id': curso.id if curso else None,
                'nombre': curso.nombre if curso else 'Curso no encontrado',
                'instructor': curso.instructor if curso else ''
            },
            'modulo': {
                'id': modulo.id if modulo else None,
                'titulo': modulo.titulo if modulo else 'Módulo no encontrado'
            },
            'contenido': {
                'archivo_url': entrega.archivo_url,
                'contenido_texto': entrega.contenido_texto,
                'comentario': entrega.comentario
            },
            'calificacion': {
                'calificacion': entrega.calificacion,
                'comentario_profesor': entrega.comentario_profesor,
                'estado': entrega.estado,
                'fecha_calificacion': entrega.fecha_calificacion.isoformat() if entrega.fecha_calificacion else None
            },
            'fechas': {
                'fecha_entrega': entrega.fecha_entrega.isoformat() if entrega.fecha_entrega else None
            }
        }
        
        return jsonify({
            "success": True, 
            "entrega": entrega_data
        }), 200
        
    except Exception as e:
        logger.error(f"Error al obtener entrega: {str(e)}")
        return jsonify({
            "success": False, 
            "error": 'Error interno del servidor'
        }), 500