# admin_routes.py — VERSIÓN COMPLETA Y FUNCIONAL CON EMISORA, QUIZ Y TAREAS
import os
import secrets
import logging
import re
import time
import uuid
from datetime import datetime, timedelta
from functools import wraps

from flask import Blueprint, jsonify, request, send_from_directory  # type: ignore
from werkzeug.utils import secure_filename  # type: ignore
from sqlalchemy import func, or_, and_, text  # type: ignore

# ---------- IMPORTS ABSOLUTOS ----------
from api import db  # type: ignore
from api.models import (
    Usuario, Curso, Modulo, Inscripcion, Pago, 
    Certificado, OrdenPago, Quiz, PreguntaQuiz, 
    OpcionPregunta, IntentoQuiz, Tarea, Entrega,
    EmisoraPrograma, EmisoraPregunta, EmisoraParticipante  # type: ignore
)
from api.jwt_utils import get_current_user_id  # type: ignore
from flask_jwt_extended import verify_jwt_in_request  # type: ignore

# ---------- IMPORTS DE CLOUDINARY ----------
import cloudinary
import cloudinary.uploader
import cloudinary.api

logging.basicConfig(level=logging.ERROR)
logger = logging.getLogger(__name__)

admin_bp = Blueprint("admin_routes", __name__, url_prefix="/api/admin")

# Media folder for course images (respaldo local)
MEDIA_FOLDER = os.path.join(os.getcwd(), "media", "cursos")
ALLOWED_IMAGE_EXT = {"png", "jpg", "jpeg", "gif"}
os.makedirs(MEDIA_FOLDER, exist_ok=True)

# Configuración de Cloudinary
cloudinary.config(
    cloud_name=os.getenv('CLOUDINARY_CLOUD_NAME', 'du2frrqsj'),
    api_key=os.getenv('CLOUDINARY_API_KEY', '946746137831565'),
    api_secret=os.getenv('CLOUDINARY_API_SECRET', 'HXinvSlaLLCbRIY6O286JUnys78'),
    secure=True
)

# ---------------------------
# HELPERS Y DECORADORES
# ---------------------------
def allowed_image(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_IMAGE_EXT

def upload_image_to_cloudinary(file_obj, folder='cursos', public_id=None):
    """Sube una imagen a Cloudinary y devuelve la URL"""
    try:
        upload_options = {
            'folder': folder,
            'overwrite': True,
            'resource_type': 'image',
            'quality': 'auto',
            'fetch_format': 'auto'
        }
        
        if public_id:
            upload_options['public_id'] = public_id
        
        result = cloudinary.uploader.upload(file_obj, **upload_options)
        logger.info(f"✅ Imagen subida a Cloudinary: {result['secure_url']}")
        
        return {
            'success': True,
            'url': result['secure_url'],
            'public_id': result['public_id'],
            'format': result.get('format'),
            'width': result.get('width'),
            'height': result.get('height'),
            'bytes': result.get('bytes')
        }
    except Exception as e:
        logger.error(f"❌ Error subiendo a Cloudinary: {e}")
        return {'success': False, 'error': str(e)}

def upload_curso_imagen(file_obj, curso_id):
    """Sube imagen para un curso específico"""
    timestamp = int(time.time())
    unique_id = uuid.uuid4().hex[:8]
    public_id = f"curso_{curso_id}_{timestamp}_{unique_id}"
    
    result = upload_image_to_cloudinary(file_obj, folder='cursos', public_id=public_id)
    
    if result['success']:
        # Generar URLs con diferentes tamaños
        result['urls'] = {
            'original': result['url'],
            'large': cloudinary.CloudinaryImage(public_id).build_url(width=800, height=450, crop='fill'),
            'thumbnail': cloudinary.CloudinaryImage(public_id).build_url(width=400, height=225, crop='fill')
        }
    
    return result

def delete_image_from_cloudinary(public_id):
    """Elimina una imagen de Cloudinary"""
    try:
        result = cloudinary.uploader.destroy(public_id)
        return result.get('result') == 'ok'
    except Exception as e:
        logger.error(f"❌ Error eliminando imagen de Cloudinary: {e}")
        return False

def save_image(file_obj, curso_id=None):
    """Guarda imagen usando Cloudinary (preferido) o sistema local como respaldo"""
    if not file_obj:
        return None
    
    # Intentar con Cloudinary primero
    if curso_id:
        result = upload_curso_imagen(file_obj, curso_id)
    else:
        timestamp = int(time.time())
        unique_id = uuid.uuid4().hex[:8]
        public_id = f"temp_{timestamp}_{unique_id}"
        result = upload_image_to_cloudinary(file_obj, folder='temp', public_id=public_id)
    
    if result['success']:
        return result['url']
    
    # Fallback: guardar localmente
    try:
        filename = secure_filename(file_obj.filename)
        if not allowed_image(filename):
            logger.error(f"Formato de imagen no permitido: {filename}")
            return None
        
        unique = f"{secrets.token_hex(6)}_{filename}"
        ruta = os.path.join(MEDIA_FOLDER, unique)
        file_obj.save(ruta)
        url = f"/api/admin/media/cursos/{unique}"
        logger.info(f"✅ Imagen guardada localmente: {url}")
        return url
    except Exception as e:
        logger.error(f"❌ Error guardando imagen localmente: {e}")
        return None

def extract_public_id_from_url(url):
    """Extrae el public_id de Cloudinary de una URL"""
    if not url or 'cloudinary' not in url:
        return None
    
    # Patrón: /v\d+/(.+?)\. (captura todo entre /v12345/ y .extension)
    match = re.search(r'/v\d+/(.+?)\.', url)
    if match:
        return match.group(1)
    return None

# ---------------------------
# NORMALIZACIÓN DE ROLES
# ---------------------------
# Mapeo de aliases → rol canónico interno
# Acepta cualquier variante escrita en la BD
ROL_ALIASES = {
    # Admin
    "admin":          "admin",
    "administrador":  "admin",
    "administrator":  "admin",
    "superadmin":     "admin",
    "super_admin":    "admin",
    "root":           "admin",
    # Profe
    "profe":          "profe",
    "profesor":       "profe",
    "profesora":      "profe",
    "docente":        "profe",
    "teacher":        "profe",
    "instructor":     "profe",
    # Usuario normal
    "user":           "user",
    "usuario":        "user",
    "estudiante":     "user",
    "student":        "user",
    "alumno":         "user",
}

def normalizar_rol(rol_raw: str) -> str:
    """Convierte cualquier variante de rol a su forma canónica."""
    if not rol_raw:
        return "user"
    return ROL_ALIASES.get(rol_raw.strip().lower(), rol_raw.strip().lower())

def get_usuario_con_rol(user_id):
    """Obtiene el usuario y devuelve (usuario, rol_canonico) o (None, None)."""
    if not user_id:
        return None, None
    usuario = Usuario.query.get(user_id)
    if not usuario:
        return None, None
    rol = normalizar_rol(getattr(usuario, 'rol', None) or 'user')
    return usuario, rol

# DECORADORES DE ROLES
def admin_required(f):
    """Permite acceso a admin y profe (alias de profe_o_admin_required)."""
    @wraps(f)
    def wrapper(*args, **kwargs):
        try:
            verify_jwt_in_request()
            user_id = get_current_user_id()
            usuario, rol = get_usuario_con_rol(user_id)
            if not usuario:
                logger.warning(f"admin_required: usuario no encontrado (id={user_id})")
                return jsonify({"success": False, "error": "Usuario no encontrado"}), 403
            if rol not in ["admin", "profe"]:
                logger.warning(f"admin_required: acceso denegado rol='{usuario.rol}' (canonico='{rol}') user_id={user_id}")
                return jsonify({"success": False, "error": "Acceso denegado", "rol_detectado": rol}), 403
            return f(*args, **kwargs)
        except Exception as e:
            logger.error(f"admin_required error: {e}")
            return jsonify({"success": False, "error": "Error de autenticación"}), 401
    return wrapper

def solo_admin_required(f):
    """Permite acceso SOLO a administradores."""
    @wraps(f)
    def wrapper(*args, **kwargs):
        try:
            verify_jwt_in_request()
            user_id = get_current_user_id()
            usuario, rol = get_usuario_con_rol(user_id)
            if not usuario:
                logger.warning(f"solo_admin_required: usuario no encontrado (id={user_id})")
                return jsonify({"success": False, "error": "Usuario no encontrado"}), 403
            if rol != "admin":
                logger.warning(f"solo_admin_required: acceso denegado rol='{usuario.rol}' (canonico='{rol}') user_id={user_id}")
                return jsonify({"success": False, "error": "Acceso solo para administradores", "rol_detectado": rol}), 403
            return f(*args, **kwargs)
        except Exception as e:
            logger.error(f"solo_admin_required error: {e}")
            return jsonify({"success": False, "error": "Error de autenticación"}), 401
    return wrapper

def profe_o_admin_required(f):
    """Permite acceso a admin y profe (con todos sus aliases)."""
    @wraps(f)
    def wrapper(*args, **kwargs):
        try:
            verify_jwt_in_request()
            user_id = get_current_user_id()
            usuario, rol = get_usuario_con_rol(user_id)
            if not usuario:
                logger.warning(f"profe_o_admin_required: usuario no encontrado (id={user_id})")
                return jsonify({"success": False, "error": "Usuario no encontrado"}), 403
            if rol not in ["admin", "profe"]:
                logger.warning(f"profe_o_admin_required: acceso denegado rol='{usuario.rol}' (canonico='{rol}') user_id={user_id}")
                return jsonify({
                    "success": False,
                    "error": "Acceso solo para profesores o administradores",
                    "rol_detectado": rol,
                    "rol_en_bd": usuario.rol
                }), 403
            return f(*args, **kwargs)
        except Exception as e:
            logger.error(f"profe_o_admin_required error: {e}")
            return jsonify({"success": False, "error": "Error de autenticación"}), 401
    return wrapper

# Serve images (respaldo local)
@admin_bp.route("/media/cursos/<path:filename>", methods=["GET"])
def serve_course_image(filename):
    return send_from_directory(MEDIA_FOLDER, filename)

# ---------------------------
# RUTA DE DIAGNÓSTICO DE ROL
# ---------------------------
@admin_bp.route("/mi-rol", methods=["GET"])
def mi_rol():
    """Ruta pública (solo requiere JWT) para diagnosticar el rol del usuario actual."""
    try:
        verify_jwt_in_request()
        user_id = get_current_user_id()
        usuario, rol_canonico = get_usuario_con_rol(user_id)
        if not usuario:
            return jsonify({"success": False, "error": "Usuario no encontrado", "user_id": user_id}), 404
        return jsonify({
            "success": True,
            "user_id": user_id,
            "email": usuario.email,
            "nombre": usuario.nombre,
            "rol_en_bd": usuario.rol,
            "rol_canonico": rol_canonico,
            "tiene_acceso_admin": rol_canonico in ["admin", "profe"],
            "es_admin": rol_canonico == "admin",
            "es_profe": rol_canonico == "profe",
        }), 200
    except Exception as e:
        logger.error(f"ERROR mi-rol: {e}")
        return jsonify({"success": False, "error": str(e)}), 500
@admin_bp.route("/estadisticas", methods=["GET"])
@profe_o_admin_required
def estadisticas():
    try:
        user_id = get_current_user_id()
        usuario, rol_canonico = get_usuario_con_rol(user_id)
        
        total_usuarios = Usuario.query.count()
        total_cursos = Curso.query.count()
        cursos_activos = Curso.query.filter_by(activo=True).count()
        total_inscripciones = Inscripcion.query.count()
        cursos_completados = Inscripcion.query.filter_by(completado=True).count()
        total_certificados = Certificado.query.count()
        
        # Estadísticas de quizzes
        total_quizzes = Quiz.query.count()
        quizzes_activos = Quiz.query.filter_by(activo=True).count()
        total_preguntas = PreguntaQuiz.query.count()

        # Si es profesor, solo ver sus cursos
        if rol_canonico == "profe":
            cursos_profesor = Curso.query.filter_by(instructor=usuario.nombre).all()
            cursos_activos = len(cursos_profesor)
            total_cursos = len(cursos_profesor)
            
            # Filtrar quizzes del profesor
            quizzes_profesor = Quiz.query.join(Curso).filter(Curso.instructor == usuario.nombre).all()
            total_quizzes = len(quizzes_profesor)
            quizzes_activos = len([q for q in quizzes_profesor if q.activo])
            
        ingresos_totales = 0
        ordenes_aprobadas = 0
        ordenes_pendientes = 0
        ordenes_rechazadas = 0
        
        # Solo admin ve ingresos
        if rol_canonico == "admin":
            ingresos_totales = db.session.query(func.sum(OrdenPago.amount)) \
                .filter(OrdenPago.status == "approved").scalar() or 0.0

            ordenes_aprobadas = OrdenPago.query.filter_by(status="approved").count()
            ordenes_pendientes = OrdenPago.query.filter_by(status="pending").count()
            ordenes_rechazadas = OrdenPago.query.filter_by(status="rejected").count()

        fecha_limite = datetime.utcnow() - timedelta(days=30)
        usuarios_nuevos = Usuario.query.filter(Usuario.fecha_creacion >= fecha_limite).count()
        inscripciones_recientes = Inscripcion.query.filter(Inscripcion.fecha_inscripcion >= fecha_limite).count()

        meses_actividad = []
        for i in range(5, -1, -1):
            fecha_inicio = (datetime.utcnow().replace(day=1) - timedelta(days=30 * i))
            fecha_fin = fecha_inicio + timedelta(days=30)
            usuarios_mes = Usuario.query.filter(
                Usuario.fecha_creacion >= fecha_inicio,
                Usuario.fecha_creacion < fecha_fin
            ).count()
            inscripciones_mes = Inscripcion.query.filter(
                Inscripcion.fecha_inscripcion >= fecha_inicio,
                Inscripcion.fecha_inscripcion < fecha_fin
            ).count()
            meses_actividad.append({
                "mes": fecha_inicio.strftime("%b %Y"),
                "usuarios": usuarios_mes,
                "inscripciones": inscripciones_mes
            })

        return jsonify({
            "success": True,
            "estadisticas": {
                "total_usuarios": total_usuarios,
                "total_cursos": total_cursos,
                "cursos_activos": cursos_activos,
                "total_inscripciones": total_inscripciones,
                "cursos_completados": cursos_completados,
                "total_certificados": total_certificados,
                "ingresos_totales": float(ingresos_totales),
                "total_quizzes": total_quizzes,
                "quizzes_activos": quizzes_activos,
                "total_preguntas": total_preguntas,
                "rol_usuario": rol_canonico,
                "rol_usuario_raw": usuario.rol,
                "usuario_nombre": usuario.nombre,
                "pagos": {
                    "aprobados": ordenes_aprobadas,
                    "pendientes": ordenes_pendientes,
                    "rechazados": ordenes_rechazadas
                },
                "actividad_reciente": {
                    "usuarios_nuevos": usuarios_nuevos,
                    "inscripciones_recientes": inscripciones_recientes
                },
                "grafico_actividad": meses_actividad
            }
        }), 200

    except Exception as e:
        logger.error(f"ERROR estadisticas: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

# ---------------------------
# USUARIOS (SOLO ADMIN)
# ---------------------------
@admin_bp.route("/usuarios", methods=["GET"])
@solo_admin_required
def listar_usuarios():
    try:
        usuarios = Usuario.query.order_by(Usuario.fecha_creacion.desc()).all()
        return jsonify({"success": True, "usuarios": [u.to_dict() for u in usuarios]}), 200
    except Exception as e:
        logger.error(f"ERROR listar_usuarios: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@admin_bp.route("/usuarios/<int:user_id>/cambiar-rol", methods=["PUT"])
@solo_admin_required
def cambiar_rol_usuario(user_id):
    try:
        data = request.get_json() or {}
        nuevo_rol = data.get("rol")
        if nuevo_rol not in ["admin", "profe", "user"]:
            return jsonify({"success": False, "error": "Rol inválido. Use: admin, profe o user"}), 400
        usuario = Usuario.query.get(user_id)
        if not usuario:
            return jsonify({"success": False, "error": "Usuario no encontrado"}), 404
        usuario.rol = nuevo_rol
        db.session.commit()
        return jsonify({"success": True, "msg": f"Rol actualizado a {nuevo_rol}", "usuario": usuario.to_dict()}), 200
    except Exception as e:
        db.session.rollback()
        logger.error(f"ERROR cambiar_rol_usuario: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@admin_bp.route("/usuarios/<int:user_id>/toggle-activo", methods=["PUT"])
@solo_admin_required
def toggle_usuario_activo(user_id):
    try:
        usuario = Usuario.query.get(user_id)
        if not usuario:
            return jsonify({"success": False, "error": "Usuario no encontrado"}), 404
        usuario.activo = not usuario.activo
        db.session.commit()
        return jsonify({"success": True, "msg": "Estado actualizado", "usuario": usuario.to_dict()}), 200
    except Exception as e:
        db.session.rollback()
        logger.error(f"ERROR toggle_usuario_activo: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

# ---------------------------
# CURSOS (ADMIN Y PROFESORES)
# ---------------------------
@admin_bp.route("/cursos", methods=["GET"])
@profe_o_admin_required
def listar_cursos_full():
    try:
        user_id = get_current_user_id()
        usuario = Usuario.query.get(user_id)
        
        if normalizar_rol(usuario.rol) == "admin":
            cursos = Curso.query.order_by(Curso.id.desc()).all()
        else:  # Es profesor
            cursos = Curso.query.filter_by(instructor=usuario.nombre).order_by(Curso.id.desc()).all()
        
        return jsonify({"success": True, "cursos": [c.to_dict(include_inscripciones=True) for c in cursos]}), 200
    except Exception as e:
        logger.error(f"ERROR listar_cursos: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@admin_bp.route("/cursos", methods=["POST"])
@profe_o_admin_required
def crear_curso():
    try:
        print("DEBUG: Iniciando creación de curso...")
        
        if request.content_type and "multipart/form-data" in request.content_type:
            data = request.form
            imagen = request.files.get("imagen")
            print(f"DEBUG: Datos FormData recibidos: {dict(data)}")
        else:
            data = request.get_json() or {}
            imagen = None
            print(f"DEBUG: Datos JSON recibidos: {data}")

        # Validar campos obligatorios
        campos_obligatorios = ["nombre", "descripcion", "instructor", "precio", "duracion_horas"]
        for campo in campos_obligatorios:
            if campo not in data or (isinstance(data[campo], str) and data[campo].strip() == ""):
                print(f"DEBUG: Campo faltante: {campo}")
                return jsonify({"success": False, "error": f"Campo obligatorio: {campo}"}), 400

        # Generar código único
        año = datetime.utcnow().year
        ultimo = Curso.query.order_by(Curso.id.desc()).first()
        print(f"DEBUG: Último curso por ID: ID={ultimo.id if ultimo else 'None'}, Código={ultimo.codigo if ultimo else 'None'}")
        
        consecutivo = (ultimo.id + 1) if ultimo else 1
        codigo = f"CUR-{año}-{consecutivo:04d}"
        print(f"DEBUG: Código generado: {codigo}")

        # Manejar imagen con Cloudinary
        imagen_url = None
        if imagen:
            try:
                # El curso aún no tiene ID, guardar en temp
                imagen_url = save_image(imagen)
                print(f"DEBUG: Imagen guardada en Cloudinary: {imagen_url}")
            except Exception as img_error:
                print(f"DEBUG: Error guardando imagen: {img_error}")

        # Crear objeto Curso
        curso = Curso(
            codigo=codigo,
            nombre=data.get("nombre"),
            descripcion=data.get("descripcion"),
            modalidad=data.get("modalidad", "virtual"),
            duracion_horas=int(data.get("duracion_horas")),
            nivel=data.get("nivel", "Básico"),
            instructor=data.get("instructor"),
            precio=float(data.get("precio")),
            imagen_url=imagen_url,
            activo=True
        )
        
        print(f"DEBUG: Curso creado en memoria: {curso.nombre}, Código: {curso.codigo}")

        db.session.add(curso)
        db.session.commit()
        
        print(f"DEBUG: Curso guardado en BD con ID: {curso.id}, Código: {curso.codigo}")
        
        return jsonify({
            "success": True, 
            "msg": "Curso creado exitosamente", 
            "curso": curso.to_dict()
        }), 201
        
    except Exception as e:
        print(f"DEBUG: ERROR en crear_curso: {e}")
        db.session.rollback()
        logger.error(f"ERROR crear_curso: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@admin_bp.route("/cursos/<int:curso_id>", methods=["GET"])
@profe_o_admin_required
def obtener_curso(curso_id):
    try:
        curso = Curso.query.get(curso_id)
        if not curso:
            return jsonify({"success": False, "error": "Curso no encontrado"}), 404
        
        # Verificar permisos si es profesor
        user_id = get_current_user_id()
        usuario = Usuario.query.get(user_id)
        
        if normalizar_rol(usuario.rol) == "profe":
            if curso.instructor != usuario.nombre:
                return jsonify({"success": False, "error": "No tienes permiso para ver este curso"}), 403
        
        curso_dict = curso.to_dict(include_modulos=True, include_inscripciones=True)
        return jsonify({"success": True, "curso": curso_dict}), 200
    except Exception as e:
        logger.error(f"ERROR obtener_curso: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@admin_bp.route("/cursos/<int:curso_id>", methods=["PUT"])
@profe_o_admin_required
def actualizar_curso_admin(curso_id):
    try:
        curso = Curso.query.get(curso_id)
        if not curso:
            return jsonify({"success": False, "error": "Curso no encontrado"}), 404

        # Verificar permisos si es profesor
        user_id = get_current_user_id()
        usuario = Usuario.query.get(user_id)
        
        if normalizar_rol(usuario.rol) == "profe":
            if curso.instructor != usuario.nombre:
                return jsonify({"success": False, "error": "No tienes permiso para editar este curso"}), 403

        if request.content_type and "multipart/form-data" in request.content_type:
            data = request.form
            imagen = request.files.get("imagen")
        else:
            data = request.get_json() or {}
            imagen = None

        campos_editables = ['nombre', 'descripcion', 'duracion_horas', 'instructor', 'precio', 'modalidad', 'nivel']
        cambios = []
        
        # Procesar campos normales
        for campo in campos_editables:
            if campo in data:
                nuevo_valor = data.get(campo)
                antiguo = getattr(curso, campo)
                if str(antiguo) != str(nuevo_valor):
                    cambios.append((campo, antiguo, nuevo_valor))
                    setattr(curso, campo, nuevo_valor)
        
        # Procesar campo activo
        if 'activo' in data:
            activo_val = data.get('activo')
            if isinstance(activo_val, str):
                activo_bool = activo_val.lower() == 'true' or activo_val == '1'
            else:
                activo_bool = bool(activo_val)
            
            if curso.activo != activo_bool:
                cambios.append(('activo', curso.activo, activo_bool))
                curso.activo = activo_bool

        # Guardar URL anterior antes de cambiarla
        url_anterior = curso.imagen_url if curso.imagen_url else None
        
        # Procesar imagen con Cloudinary
        if imagen:
            nueva_url = save_image(imagen, curso_id=curso.id)
            if nueva_url:
                cambios.append(('imagen_url', curso.imagen_url, nueva_url))
                curso.imagen_url = nueva_url
                
                # Si había una imagen anterior en Cloudinary, eliminarla
                if url_anterior and 'cloudinary' in url_anterior:
                    public_id = extract_public_id_from_url(url_anterior)
                    if public_id:
                        delete_image_from_cloudinary(public_id)

        db.session.commit()
        return jsonify({"success": True, "msg": "Curso actualizado exitosamente", "curso": curso.to_dict()}), 200
        
    except Exception as e:
        db.session.rollback()
        logger.error(f"ERROR actualizar_curso_admin: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@admin_bp.route("/cursos/<int:curso_id>", methods=["DELETE"])
@profe_o_admin_required
def eliminar_curso_admin(curso_id):
    try:
        curso = Curso.query.get(curso_id)
        if not curso:
            return jsonify({"success": False, "error": "Curso no encontrado"}), 404
        
        # Verificar permisos si es profesor
        user_id = get_current_user_id()
        usuario = Usuario.query.get(user_id)
        
        if normalizar_rol(usuario.rol) == "profe":
            if curso.instructor != usuario.nombre:
                return jsonify({"success": False, "error": "No tienes permiso para eliminar este curso"}), 403

        # Eliminar imagen de Cloudinary si existe
        try:
            if curso.imagen_url and 'cloudinary' in curso.imagen_url:
                public_id = extract_public_id_from_url(curso.imagen_url)
                if public_id:
                    delete_image_from_cloudinary(public_id)
        except Exception as e:
            logger.error(f"Error eliminando imagen de Cloudinary: {e}")

        # Eliminar imagen local si existe (respaldo)
        try:
            if curso.imagen_url and curso.imagen_url.startswith("/api/admin/media/cursos/"):
                filename = curso.imagen_url.split("/api/admin/media/cursos/")[-1]
                path = os.path.join(MEDIA_FOLDER, filename)
                if os.path.exists(path):
                    os.remove(path)
        except Exception:
            pass

        db.session.delete(curso)
        db.session.commit()
        return jsonify({"success": True, "msg": "Curso eliminado exitosamente"}), 200
    except Exception as e:
        db.session.rollback()
        logger.error(f"ERROR eliminar_curso_admin: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

# ---------------------------
# MÓDULOS
# ---------------------------
@admin_bp.route("/cursos/<int:curso_id>/modulos", methods=["GET"])
@profe_o_admin_required
def listar_modulos(curso_id):
    try:
        curso = Curso.query.get(curso_id)
        if not curso:
            return jsonify({"success": False, "error": f"Curso con ID {curso_id} no encontrado"}), 404
        
        # Verificar permisos si es profesor
        user_id = get_current_user_id()
        usuario = Usuario.query.get(user_id)
        
        if normalizar_rol(usuario.rol) == "profe":
            if curso.instructor != usuario.nombre:
                return jsonify({"success": False, "error": "No tienes permiso para ver los módulos de este curso"}), 403
        
        modulos = Modulo.query.filter_by(curso_id=curso_id).order_by(Modulo.orden.asc()).all()
        
        # Usar to_dict() sin tipo_contenido
        modulos_data = []
        for modulo in modulos:
            mod_dict = modulo.to_dict()
            # Si necesitas agregar algo extra, hazlo aquí
            modulos_data.append(mod_dict)
            
        return jsonify({"success": True, "modulos": modulos_data}), 200
        
    except Exception as e:
        logger.error(f"ERROR listar_modulos: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@admin_bp.route("/cursos/<int:curso_id>/modulos", methods=["POST"])
@profe_o_admin_required
def crear_modulo(curso_id):
    try:
        print(f"DEBUG: Creando módulo para curso_id={curso_id}")
        
        from sqlalchemy import text
        from datetime import datetime
        
        # PASO 1: Verificar en AMBAS tablas y sincronizar si es necesario
        curso_en_curso = Curso.query.get(curso_id)
        
        # Versión PostgreSQL para verificar si existe tabla 'cursos'
        try:
            # Verificar si la tabla 'cursos' existe en PostgreSQL
            check_table_sql = """
            SELECT EXISTS (
                SELECT FROM information_schema.tables 
                WHERE table_name = 'cursos'
            )
            """
            table_exists_result = db.session.execute(text(check_table_sql)).scalar()
            
            curso_en_cursos = None
            if table_exists_result:
                # Solo intentar consultar si la tabla existe
                curso_en_cursos = db.session.execute(
                    text("SELECT * FROM cursos WHERE id = :curso_id"),
                    {"curso_id": curso_id}
                ).fetchone()
            else:
                print("DEBUG: La tabla 'cursos' NO existe en PostgreSQL")
                curso_en_cursos = None
                
        except Exception as table_error:
            print(f"DEBUG: Error verificando tabla 'cursos': {table_error}")
            curso_en_cursos = None
        
        print(f"DEBUG: Curso en tabla 'curso': {curso_en_curso}")
        print(f"DEBUG: Curso en tabla 'cursos': {curso_en_cursos}")
        
        # Determinar cuál tabla usar y sincronizar datos
        curso_principal = None
        usar_id_final = curso_id
        
        if curso_en_curso and curso_en_cursos:
            # Existe en ambas tablas, usar el de 'curso' como principal
            print("DEBUG: Curso existe en ambas tablas, usando 'curso' como principal")
            curso_principal = curso_en_curso
            
        elif curso_en_curso and not curso_en_cursos:
            # Solo existe en 'curso', no creamos en 'cursos' porque la tabla no existe
            print("DEBUG: Curso solo existe en 'curso', usando solo esa tabla")
            curso_principal = curso_en_curso
            # No intentamos crear en 'cursos' ya que la tabla no existe
            
        elif not curso_en_curso and curso_en_cursos:
            # Solo existe en 'cursos', crear en 'curso' para consistencia
            print("DEBUG: Curso solo existe en 'cursos', creando en 'curso'")
            
            # Convertir RowProxy a dict
            curso_dict = dict(curso_en_cursos._mapping)
            
            nuevo_curso = Curso(
                codigo=f"MIG-{curso_id}-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}",
                nombre=curso_dict.get('nombre', 'Curso migrado'),
                descripcion=curso_dict.get('descripcion', ''),
                modalidad=curso_dict.get('modalidad', 'virtual'),
                duracion_horas=curso_dict.get('duracion_horas', 0),
                nivel=curso_dict.get('nivel', 'Básico'),
                instructor=curso_dict.get('instructor', 'Instructor'),
                precio=float(curso_dict.get('precio', 0)),
                imagen_url=curso_dict.get('imagen_url', ''),
                activo=bool(curso_dict.get('activo', 1))
            )
            
            db.session.add(nuevo_curso)
            db.session.commit()
            db.session.refresh(nuevo_curso)
            
            print(f"DEBUG: Curso creado en 'curso' con nuevo ID: {nuevo_curso.id}")
            curso_principal = nuevo_curso
            usar_id_final = nuevo_curso.id  # Usar el nuevo ID para los módulos
            
        else:
            # No existe en ninguna tabla
            return jsonify({
                "success": False, 
                "error": f"No existe un curso con ID {curso_id} en ninguna tabla"
            }), 404
        
        # PASO 2: Verificar permisos
        user_id = get_current_user_id()
        usuario = Usuario.query.get(user_id)
        
        if normalizar_rol(usuario.rol) == "profe":
            if curso_principal.instructor != usuario.nombre:
                return jsonify({
                    "success": False, 
                    "error": f"No tienes permiso para crear módulos en este curso. Instructor: {curso_principal.instructor}"
                }), 403
        
        # PASO 3: Procesar datos del módulo
        data = request.get_json() or {}
        print(f"DEBUG: Datos recibidos: {data}")
        
        # Validar campos obligatorios
        if not data.get("titulo"):
            return jsonify({"success": False, "error": "El título es requerido"}), 400
        
        # Determinar orden
        ultimo_modulo = Modulo.query.filter_by(curso_id=usar_id_final).order_by(Modulo.orden.desc()).first()
        orden = (ultimo_modulo.orden + 1) if ultimo_modulo else 1
        
        # PASO 4: Verificar estructura de foreign key en PostgreSQL
        tabla_destino = 'curso'  # Por defecto, usamos 'curso' en PostgreSQL
        
        try:
            # Consulta PostgreSQL para obtener la tabla referenciada
            fk_info = db.session.execute(
                text("""
                    SELECT ccu.table_name AS referenced_table
                    FROM information_schema.table_constraints tc
                    JOIN information_schema.constraint_column_usage ccu 
                        ON ccu.constraint_name = tc.constraint_name
                    WHERE tc.table_name = 'modulos' 
                        AND tc.constraint_type = 'FOREIGN KEY'
                    LIMIT 1
                """)
            ).fetchone()
            
            if fk_info:
                tabla_destino = fk_info[0]
                print(f"DEBUG: Foreign key apunta a: {tabla_destino}")
            else:
                print("DEBUG: No se encontró foreign key, usando 'curso' por defecto")
                
        except Exception as fk_error:
            print(f"DEBUG: Error verificando foreign key: {fk_error}")
        
        # PASO 5: Crear el módulo
        modulo_data = {
            "curso_id": usar_id_final,  # Siempre usar el ID correcto
            "titulo": data.get("titulo"),
            "descripcion": data.get("descripcion", ""),
            "orden": orden,
            "activo": data.get("activo", True),
            "duracion_minutos": data.get("duracion_minutos", 30)
        }
        
        # Campos opcionales
        campos_opcionales = ["contenido_url", "video_url", "tipo_contenido"]
        for campo in campos_opcionales:
            if campo in data:
                modulo_data[campo] = data.get(campo)
        
        # Crear módulo usando el ORM
        modulo = Modulo(**modulo_data)
        db.session.add(modulo)
        db.session.commit()
        
        print(f"DEBUG: Módulo creado exitosamente con ID: {modulo.id}")
        
        return jsonify({
            "success": True, 
            "msg": "Módulo creado exitosamente",
            "modulo": modulo.to_dict(),
            "detalles": {
                "curso_original_id": curso_id,
                "curso_usado_id": usar_id_final,
                "tabla_referencia": tabla_destino,
                "curso_en_curso": bool(curso_en_curso),
                "curso_en_cursos": bool(curso_en_cursos) if curso_en_cursos is not None else False
            }
        }), 201
        
    except Exception as e:
        db.session.rollback()
        logger.error(f"ERROR crear_modulo: {e}", exc_info=True)
        return jsonify({"success": False, "error": str(e)}), 500

@admin_bp.route("/modulos/<int:modulo_id>", methods=["PUT"])
@profe_o_admin_required
def actualizar_modulo(modulo_id):
    try:
        modulo = Modulo.query.get(modulo_id)
        if not modulo:
            return jsonify({"success": False, "error": "Módulo no encontrado"}), 404
        
        # Verificar permisos si es profesor
        user_id = get_current_user_id()
        usuario = Usuario.query.get(user_id)
        
        if normalizar_rol(usuario.rol) == "profe":
            curso = Curso.query.get(modulo.curso_id)
            if curso and curso.instructor != usuario.nombre:
                return jsonify({"success": False, "error": "No tienes permiso para editar este módulo"}), 403

        data = request.get_json() or {}
        
        # Actualizar campos básicos
        campos_basicos = ['titulo', 'descripcion', 'contenido_url', 'duracion_minutos', 'video_url']
        for campo in campos_basicos:
            if campo in data:
                setattr(modulo, campo, data[campo])

        # Actualizar tipo_contenido solo si existe en el modelo
        if "tipo_contenido" in data and hasattr(Modulo, 'tipo_contenido'):
            modulo.tipo_contenido = data.get("tipo_contenido")

        if 'orden' in data:
            curso_id = modulo.curso_id
            new_order = int(data['orden'])
            modulos = Modulo.query.filter_by(curso_id=curso_id).order_by(Modulo.orden.asc()).all()
            modulos = [m for m in modulos if m.id != modulo.id]
            new_order = max(1, min(new_order, len(modulos) + 1))
            modulos.insert(new_order - 1, modulo)
            for idx, m in enumerate(modulos, start=1):
                m.orden = idx

        if 'activo' in data:
            modulo.activo = bool(data['activo'])

        db.session.commit()
        return jsonify({"success": True, "msg": "Módulo actualizado", "modulo": modulo.to_dict()}), 200
    except Exception as e:
        db.session.rollback()
        logger.error(f"ERROR actualizar_modulo: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@admin_bp.route("/modulos/<int:modulo_id>", methods=["DELETE"])
@profe_o_admin_required
def eliminar_modulo(modulo_id):
    try:
        modulo = Modulo.query.get(modulo_id)
        if not modulo:
            return jsonify({"success": False, "error": "Módulo no encontrado"}), 404
        
        # Verificar permisos si es profesor
        user_id = get_current_user_id()
        usuario = Usuario.query.get(user_id)
        
        if normalizar_rol(usuario.rol) == "profe":
            curso = Curso.query.get(modulo.curso_id)
            if curso and curso.instructor != usuario.nombre:
                return jsonify({"success": False, "error": "No tienes permiso para eliminar este módulo"}), 403
        
        curso_id = modulo.curso_id
        db.session.delete(modulo)
        db.session.commit()
        
        # Reordenar módulos restantes
        modulos = Modulo.query.filter_by(curso_id=curso_id).order_by(Modulo.orden.asc()).all()
        for idx, m in enumerate(modulos, start=1):
            m.orden = idx
        db.session.commit()
        
        return jsonify({"success": True, "msg": "Módulo eliminado"}), 200
    except Exception as e:
        db.session.rollback()
        logger.error(f"ERROR eliminar_modulo: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

# ---------------------------
# QUIZZES (ADMIN Y PROFESORES) - MEJORADO
# ---------------------------
@admin_bp.route("/quizzes", methods=["GET"])
@profe_o_admin_required
def listar_quizzes():
    """Obtener todos los quizzes"""
    try:
        user_id = get_current_user_id()
        usuario = Usuario.query.get(user_id)
        
        if normalizar_rol(usuario.rol) == "admin":
            quizzes = Quiz.query.order_by(Quiz.fecha_creacion.desc()).all()
        else:  # Es profesor
            quizzes = Quiz.query.join(Curso).filter(Curso.instructor == usuario.nombre).order_by(Quiz.fecha_creacion.desc()).all()
        
        quizzes_data = []
        
        for quiz in quizzes:
            quiz_dict = quiz.to_dict()
            quiz_dict['num_preguntas'] = len(quiz.preguntas)
            if quiz.curso:
                quiz_dict['curso_nombre'] = quiz.curso.nombre
            else:
                quiz_dict['curso_nombre'] = 'Curso no encontrado'
            
            # Agregar estadísticas de intentos
            total_intentos = IntentoQuiz.query.filter_by(quiz_id=quiz.id).count()
            estudiantes_unicos = db.session.query(IntentoQuiz.usuario_id).filter_by(quiz_id=quiz.id).distinct().count()
            
            quiz_dict['total_intentos'] = total_intentos
            quiz_dict['estudiantes_unicos'] = estudiantes_unicos
            
            quizzes_data.append(quiz_dict)
        
        return jsonify({"success": True, "quizzes": quizzes_data}), 200
    except Exception as e:
        logger.error(f"ERROR listar_quizzes: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@admin_bp.route("/quizzes/<int:quiz_id>", methods=["GET"])
@profe_o_admin_required
def obtener_quiz(quiz_id):
    """Obtener un quiz específico con sus preguntas"""
    try:
        quiz = Quiz.query.get(quiz_id)
        if not quiz:
            return jsonify({"success": False, "error": "Quiz no encontrado"}), 404
        
        # Verificar permisos si es profesor
        user_id = get_current_user_id()
        usuario = Usuario.query.get(user_id)
        
        if normalizar_rol(usuario.rol) == "profe":
            if quiz.curso and quiz.curso.instructor != usuario.nombre:
                return jsonify({"success": False, "error": "No tienes permiso para ver este quiz"}), 403
        
        quiz_dict = quiz.to_dict(include_preguntas=True)
        
        return jsonify({"success": True, "quiz": quiz_dict}), 200
    except Exception as e:
        logger.error(f"ERROR obtener_quiz: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@admin_bp.route("/quizzes", methods=["POST"])
@profe_o_admin_required
def crear_quiz():
    """Crear un nuevo quiz"""
    try:
        data = request.get_json() or {}
        
        if not data.get("titulo"):
            return jsonify({"success": False, "error": "El título del quiz es requerido"}), 400
        if not data.get("curso_id"):
            return jsonify({"success": False, "error": "El curso es requerido"}), 400
        if not data.get("instrucciones"):
            return jsonify({"success": False, "error": "Las instrucciones son requeridas"}), 400
        
        curso = Curso.query.get(data.get("curso_id"))
        if not curso:
            return jsonify({"success": False, "error": "Curso no encontrado"}), 404
        
        # Verificar permisos si es profesor
        user_id = get_current_user_id()
        usuario = Usuario.query.get(user_id)
        
        if normalizar_rol(usuario.rol) == "profe":
            if curso.instructor != usuario.nombre:
                return jsonify({"success": False, "error": "No tienes permiso para crear quizzes en este curso"}), 403
        
        fecha_apertura = None
        fecha_cierre = None
        
        if data.get("fecha_apertura"):
            try:
                fecha_apertura = datetime.fromisoformat(data.get("fecha_apertura").replace('Z', '+00:00'))
            except:
                pass
        
        if data.get("fecha_cierre"):
            try:
                fecha_cierre = datetime.fromisoformat(data.get("fecha_cierre").replace('Z', '+00:00'))
            except:
                pass
        
        quiz = Quiz(
            titulo=data.get("titulo"),
            descripcion=data.get("descripcion", ""),
            instrucciones=data.get("instrucciones"),
            tiempo_limite=data.get("tiempo_limite"),
            intentos_permitidos=data.get("intentos_permitidos", 1),
            calificacion_minima=data.get("calificacion_minima", 60.0),
            fecha_apertura=fecha_apertura,
            fecha_cierre=fecha_cierre,
            mostrar_respuestas=data.get("mostrar_respuestas", False),
            mostrar_calificacion=data.get("mostrar_calificacion", True),
            activo=data.get("activo", True),
            curso_id=data.get("curso_id")
        )
        
        db.session.add(quiz)
        db.session.commit()
        
        return jsonify({"success": True, "msg": "Quiz creado exitosamente", "quiz": quiz.to_dict()}), 201
    except Exception as e:
        db.session.rollback()
        logger.error(f"ERROR crear_quiz: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@admin_bp.route("/quizzes/<int:quiz_id>", methods=["PUT"])
@profe_o_admin_required
def actualizar_quiz(quiz_id):
    """Actualizar un quiz existente"""
    try:
        quiz = Quiz.query.get(quiz_id)
        if not quiz:
            return jsonify({"success": False, "error": "Quiz no encontrado"}), 404
        
        # Verificar permisos si es profesor
        user_id = get_current_user_id()
        usuario = Usuario.query.get(user_id)
        
        if normalizar_rol(usuario.rol) == "profe":
            if quiz.curso and quiz.curso.instructor != usuario.nombre:
                return jsonify({"success": False, "error": "No tienes permiso para editar este quiz"}), 403
        
        data = request.get_json() or {}
        
        if data.get("titulo") is not None:
            quiz.titulo = data.get("titulo")
        if data.get("curso_id") is not None:
            curso = Curso.query.get(data.get("curso_id"))
            if not curso:
                return jsonify({"success": False, "error": "Curso no encontrado"}), 404
            
            # Verificar permisos para el nuevo curso si es profesor
            if normalizar_rol(usuario.rol) == "profe" and curso.instructor != usuario.nombre:
                return jsonify({"success": False, "error": "No tienes permiso para asignar quizzes a este curso"}), 403
            
            quiz.curso_id = data.get("curso_id")
        if data.get("instrucciones") is not None:
            quiz.instrucciones = data.get("instrucciones")
        
        if data.get("descripcion") is not None:
            quiz.descripcion = data.get("descripcion")
        if data.get("tiempo_limite") is not None:
            quiz.tiempo_limite = data.get("tiempo_limite")
        if data.get("intentos_permitidos") is not None:
            quiz.intentos_permitidos = data.get("intentos_permitidos")
        if data.get("calificacion_minima") is not None:
            quiz.calificacion_minima = data.get("calificacion_minima")
        if data.get("fecha_apertura") is not None:
            try:
                quiz.fecha_apertura = datetime.fromisoformat(data.get("fecha_apertura").replace('Z', '+00:00'))
            except:
                quiz.fecha_apertura = None
        if data.get("fecha_cierre") is not None:
            try:
                quiz.fecha_cierre = datetime.fromisoformat(data.get("fecha_cierre").replace('Z', '+00:00'))
            except:
                quiz.fecha_cierre = None
        
        if "mostrar_respuestas" in data:
            quiz.mostrar_respuestas = bool(data.get("mostrar_respuestas"))
        if "mostrar_calificacion" in data:
            quiz.mostrar_calificacion = bool(data.get("mostrar_calificacion"))
        if "activo" in data:
            quiz.activo = bool(data.get("activo"))
        
        db.session.commit()
        
        return jsonify({"success": True, "msg": "Quiz actualizado exitosamente", "quiz": quiz.to_dict()}), 200
    except Exception as e:
        db.session.rollback()
        logger.error(f"ERROR actualizar_quiz: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@admin_bp.route("/quizzes/<int:quiz_id>", methods=["DELETE"])
@profe_o_admin_required
def eliminar_quiz(quiz_id):
    """Eliminar un quiz"""
    try:
        quiz = Quiz.query.get(quiz_id)
        if not quiz:
            return jsonify({"success": False, "error": "Quiz no encontrado"}), 404
        
        # Verificar permisos si es profesor
        user_id = get_current_user_id()
        usuario = Usuario.query.get(user_id)
        
        if normalizar_rol(usuario.rol) == "profe":
            if quiz.curso and quiz.curso.instructor != usuario.nombre:
                return jsonify({"success": False, "error": "No tienes permiso para eliminar este quiz"}), 403
        
        # Primero eliminar todas las preguntas y opciones
        for pregunta in quiz.preguntas:
            for opcion in pregunta.opciones:
                db.session.delete(opcion)
            db.session.delete(pregunta)
        
        # Eliminar intentos
        IntentoQuiz.query.filter_by(quiz_id=quiz_id).delete()
        
        db.session.delete(quiz)
        db.session.commit()
        
        return jsonify({"success": True, "msg": "Quiz eliminado exitosamente"}), 200
    except Exception as e:
        db.session.rollback()
        logger.error(f"ERROR eliminar_quiz: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

# ---------------------------
# PREGUNTAS DE QUIZZES - MEJORADO
# ---------------------------
@admin_bp.route("/quizzes/<int:quiz_id>/preguntas", methods=["GET"])
@profe_o_admin_required
def listar_preguntas_quiz(quiz_id):
    """Listar todas las preguntas de un quiz"""
    try:
        quiz = Quiz.query.get(quiz_id)
        if not quiz:
            return jsonify({"success": False, "error": "Quiz no encontrado"}), 404
        
        # Verificar permisos si es profesor
        user_id = get_current_user_id()
        usuario = Usuario.query.get(user_id)
        
        if normalizar_rol(usuario.rol) == "profe":
            if quiz.curso and quiz.curso.instructor != usuario.nombre:
                return jsonify({"success": False, "error": "No tienes permiso para ver las preguntas de este quiz"}), 403
        
        preguntas = PreguntaQuiz.query.filter_by(quiz_id=quiz_id).order_by(PreguntaQuiz.id.asc()).all()
        
        preguntas_data = []
        for pregunta in preguntas:
            pregunta_dict = pregunta.to_dict(include_opciones=True)
            preguntas_data.append(pregunta_dict)
        
        return jsonify({"success": True, "preguntas": preguntas_data}), 200
    except Exception as e:
        logger.error(f"ERROR listar_preguntas_quiz: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@admin_bp.route("/preguntas", methods=["POST"])
@profe_o_admin_required
def crear_pregunta():
    """Crear una nueva pregunta para un quiz"""
    try:
        data = request.get_json() or {}
        
        if not data.get("texto"):
            return jsonify({"success": False, "error": "El texto de la pregunta es requerido"}), 400
        if not data.get("quiz_id"):
            return jsonify({"success": False, "error": "El quiz es requerido"}), 400
        if not data.get("tipo"):
            return jsonify({"success": False, "error": "El tipo de pregunta es requerido"}), 400
        
        quiz = Quiz.query.get(data.get("quiz_id"))
        if not quiz:
            return jsonify({"success": False, "error": "Quiz no encontrado"}), 404
        
        # Verificar permisos si es profesor
        user_id = get_current_user_id()
        usuario = Usuario.query.get(user_id)
        
        if normalizar_rol(usuario.rol) == "profe":
            if quiz.curso and quiz.curso.instructor != usuario.nombre:
                return jsonify({"success": False, "error": "No tienes permiso para crear preguntas en este quiz"}), 403
        
        pregunta = PreguntaQuiz(
            quiz_id=data.get("quiz_id"),
            texto=data.get("texto"),
            tipo=data.get("tipo"),
            puntuacion=data.get("puntuacion", 1.0),
            activa=data.get("activa", True),
            descripcion=data.get("descripcion", ""),
            retroalimentacion=data.get("retroalimentacion", "")
        )
        
        db.session.add(pregunta)
        db.session.flush()  # Para obtener el ID
        
        # Crear opciones si es necesario
        opciones_data = data.get("opciones", [])
        if pregunta.tipo != "respuesta_corta":
            if not opciones_data:
                return jsonify({"success": False, "error": "Se requieren opciones para este tipo de pregunta"}), 400
            
            for opcion_data in opciones_data:
                opcion = OpcionPregunta(
                    pregunta_id=pregunta.id,
                    texto=opcion_data.get("texto"),
                    es_correcta=bool(opcion_data.get("es_correcta", False)),
                    orden=opcion_data.get("orden", 0),
                    retroalimentacion=opcion_data.get("retroalimentacion", "")
                )
                db.session.add(opcion)
        
        db.session.commit()
        
        return jsonify({"success": True, "msg": "Pregunta creada exitosamente", "pregunta": pregunta.to_dict(include_opciones=True)}), 201
    except Exception as e:
        db.session.rollback()
        logger.error(f"ERROR crear_pregunta: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@admin_bp.route("/preguntas/<int:pregunta_id>", methods=["GET"])
@profe_o_admin_required
def obtener_pregunta(pregunta_id):
    """Obtener una pregunta específica con sus opciones"""
    try:
        pregunta = PreguntaQuiz.query.get(pregunta_id)
        if not pregunta:
            return jsonify({"success": False, "error": "Pregunta no encontrada"}), 404
        
        # Verificar permisos si es profesor
        user_id = get_current_user_id()
        usuario = Usuario.query.get(user_id)
        
        if normalizar_rol(usuario.rol) == "profe":
            if pregunta.quiz.curso and pregunta.quiz.curso.instructor != usuario.nombre:
                return jsonify({"success": False, "error": "No tienes permiso para ver esta pregunta"}), 403
        
        return jsonify({"success": True, "pregunta": pregunta.to_dict(include_opciones=True)}), 200
    except Exception as e:
        logger.error(f"ERROR obtener_pregunta: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@admin_bp.route("/preguntas/<int:pregunta_id>", methods=["PUT"])
@profe_o_admin_required
def actualizar_pregunta(pregunta_id):
    """Actualizar una pregunta existente"""
    try:
        pregunta = PreguntaQuiz.query.get(pregunta_id)
        if not pregunta:
            return jsonify({"success": False, "error": "Pregunta no encontrada"}), 404
        
        # Verificar permisos si es profesor
        user_id = get_current_user_id()
        usuario = Usuario.query.get(user_id)
        
        if normalizar_rol(usuario.rol) == "profe":
            if pregunta.quiz.curso and pregunta.quiz.curso.instructor != usuario.nombre:
                return jsonify({"success": False, "error": "No tienes permiso para editar esta pregunta"}), 403
        
        data = request.get_json() or {}
        
        if data.get("texto") is not None:
            pregunta.texto = data.get("texto")
        if data.get("tipo") is not None:
            pregunta.tipo = data.get("tipo")
        if data.get("puntuacion") is not None:
            pregunta.puntuacion = data.get("puntuacion")
        if data.get("descripcion") is not None:
            pregunta.descripcion = data.get("descripcion")
        if data.get("retroalimentacion") is not None:
            pregunta.retroalimentacion = data.get("retroalimentacion")
        if "activa" in data:
            pregunta.activa = bool(data.get("activa"))
        
        # Actualizar opciones si se proporcionan
        if "opciones" in data and pregunta.tipo != "respuesta_corta":
            # Eliminar opciones existentes
            for opcion in pregunta.opciones:
                db.session.delete(opcion)
            
            # Crear nuevas opciones
            for idx, opcion_data in enumerate(data.get("opciones", [])):
                opcion = OpcionPregunta(
                    pregunta_id=pregunta.id,
                    texto=opcion_data.get("texto"),
                    es_correcta=bool(opcion_data.get("es_correcta", False)),
                    orden=opcion_data.get("orden", idx),
                    retroalimentacion=opcion_data.get("retroalimentacion", "")
                )
                db.session.add(opcion)
        
        db.session.commit()
        
        return jsonify({"success": True, "msg": "Pregunta actualizada exitosamente", "pregunta": pregunta.to_dict(include_opciones=True)}), 200
    except Exception as e:
        db.session.rollback()
        logger.error(f"ERROR actualizar_pregunta: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@admin_bp.route("/preguntas/<int:pregunta_id>", methods=["DELETE"])
@profe_o_admin_required
def eliminar_pregunta(pregunta_id):
    """Eliminar una pregunta"""
    try:
        pregunta = PreguntaQuiz.query.get(pregunta_id)
        if not pregunta:
            return jsonify({"success": False, "error": "Pregunta no encontrada"}), 404
        
        # Verificar permisos si es profesor
        user_id = get_current_user_id()
        usuario = Usuario.query.get(user_id)
        
        if normalizar_rol(usuario.rol) == "profe":
            if pregunta.quiz.curso and pregunta.quiz.curso.instructor != usuario.nombre:
                return jsonify({"success": False, "error": "No tienes permiso para eliminar esta pregunta"}), 403
        
        # Eliminar opciones primero
        for opcion in pregunta.opciones:
            db.session.delete(opcion)
        
        db.session.delete(pregunta)
        db.session.commit()
        
        return jsonify({"success": True, "msg": "Pregunta eliminada exitosamente"}), 200
    except Exception as e:
        db.session.rollback()
        logger.error(f"ERROR eliminar_pregunta: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

# ---------------------------
# INTENTOS DE QUIZ - NUEVO ENDPOINT
# ---------------------------
@admin_bp.route("/quizzes/<int:quiz_id>/intentos", methods=["GET"])
@profe_o_admin_required
def listar_intentos_quiz(quiz_id):
    """Listar todos los intentos de un quiz"""
    try:
        quiz = Quiz.query.get(quiz_id)
        if not quiz:
            return jsonify({"success": False, "error": "Quiz no encontrado"}), 404
        
        # Verificar permisos si es profesor
        user_id = get_current_user_id()
        usuario = Usuario.query.get(user_id)
        
        if normalizar_rol(usuario.rol) == "profe":
            if quiz.curso and quiz.curso.instructor != usuario.nombre:
                return jsonify({"success": False, "error": "No tienes permiso para ver los intentos de este quiz"}), 403
        
        intentos = IntentoQuiz.query.filter_by(quiz_id=quiz_id).order_by(IntentoQuiz.fecha_inicio.desc()).all()
        
        intentos_data = []
        for intento in intentos:
            intento_dict = intento.to_dict()
            if intento.usuario:
                intento_dict["usuario_nombre"] = intento.usuario.nombre
                intento_dict["usuario_email"] = intento.usuario.email
            
            # Extraer calificación del JSON de respuestas
            if intento.respuestas and isinstance(intento.respuestas, dict):
                intento_dict["calificacion"] = intento.respuestas.get("calificacion", 0)
            
            intentos_data.append(intento_dict)
        
        return jsonify({"success": True, "intentos": intentos_data}), 200
    except Exception as e:
        logger.error(f"ERROR listar_intentos_quiz: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

# ---------------------------
# TAREAS
# ---------------------------
@admin_bp.route("/modulos/<int:modulo_id>/tareas", methods=["GET"])
@profe_o_admin_required
def listar_tareas_modulo(modulo_id):
    """Listar todas las tareas de un módulo"""
    try:
        modulo = Modulo.query.get(modulo_id)
        if not modulo:
            return jsonify({"success": False, "error": "Módulo no encontrado"}), 404
        
        # Verificar permisos si es profesor
        user_id = get_current_user_id()
        usuario = Usuario.query.get(user_id)
        
        if normalizar_rol(usuario.rol) == "profe":
            curso = Curso.query.get(modulo.curso_id)
            if curso and curso.instructor != usuario.nombre:
                return jsonify({"success": False, "error": "No tienes permiso para ver las tareas de este módulo"}), 403
        
        tareas = Tarea.query.filter_by(modulo_id=modulo_id).order_by(Tarea.orden.asc()).all()
        
        return jsonify({"success": True, "tareas": [t.to_dict() for t in tareas]}), 200
    except Exception as e:
        logger.error(f"ERROR listar_tareas_modulo: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@admin_bp.route("/modulos/<int:modulo_id>/tareas", methods=["POST"])
@profe_o_admin_required
def crear_tarea(modulo_id):
    """Crear una nueva tarea"""
    try:
        modulo = Modulo.query.get(modulo_id)
        if not modulo:
            return jsonify({"success": False, "error": "Módulo no encontrado"}), 404
        
        # Verificar permisos si es profesor
        user_id = get_current_user_id()
        usuario = Usuario.query.get(user_id)
        
        if normalizar_rol(usuario.rol) == "profe":
            curso = Curso.query.get(modulo.curso_id)
            if curso and curso.instructor != usuario.nombre:
                return jsonify({"success": False, "error": "No tienes permiso para crear tareas en este módulo"}), 403
        
        data = request.get_json() or {}
        
        if not data.get("titulo"):
            return jsonify({"success": False, "error": "El título de la tarea es requerido"}), 400
        
        # Determinar orden
        ultima_tarea = Tarea.query.filter_by(modulo_id=modulo_id).order_by(Tarea.orden.desc()).first()
        orden = (ultima_tarea.orden + 1) if ultima_tarea else 1
        
        tarea = Tarea(
            modulo_id=modulo_id,
            titulo=data.get("titulo"),
            descripcion=data.get("descripcion", ""),
            tipo=data.get("tipo", "archivo"),
            puntos_maximos=data.get("puntos_maximos", 100),
            fecha_limite=data.get("fecha_limite"),
            orden=orden,
            activo=data.get("activo", True)
        )
        
        db.session.add(tarea)
        db.session.commit()
        
        return jsonify({"success": True, "msg": "Tarea creada exitosamente", "tarea": tarea.to_dict()}), 201
    except Exception as e:
        db.session.rollback()
        logger.error(f"ERROR crear_tarea: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@admin_bp.route("/tareas/<int:tarea_id>", methods=["GET"])
@profe_o_admin_required
def obtener_tarea(tarea_id):
    """Obtener una tarea específica"""
    try:
        tarea = Tarea.query.get(tarea_id)
        if not tarea:
            return jsonify({"success": False, "error": "Tarea no encontrada"}), 404
        
        # Verificar permisos si es profesor
        user_id = get_current_user_id()
        usuario = Usuario.query.get(user_id)
        
        if normalizar_rol(usuario.rol) == "profe":
            modulo = Modulo.query.get(tarea.modulo_id)
            if modulo:
                curso = Curso.query.get(modulo.curso_id)
                if curso and curso.instructor != usuario.nombre:
                    return jsonify({"success": False, "error": "No tienes permiso para ver esta tarea"}), 403
        
        return jsonify({"success": True, "tarea": tarea.to_dict()}), 200
    except Exception as e:
        logger.error(f"ERROR obtener_tarea: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@admin_bp.route("/tareas/<int:tarea_id>", methods=["PUT"])
@profe_o_admin_required
def actualizar_tarea(tarea_id):
    """Actualizar una tarea existente"""
    try:
        tarea = Tarea.query.get(tarea_id)
        if not tarea:
            return jsonify({"success": False, "error": "Tarea no encontrada"}), 404
        
        # Verificar permisos si es profesor
        user_id = get_current_user_id()
        usuario = Usuario.query.get(user_id)
        
        if normalizar_rol(usuario.rol) == "profe":
            modulo = Modulo.query.get(tarea.modulo_id)
            if modulo:
                curso = Curso.query.get(modulo.curso_id)
                if curso and curso.instructor != usuario.nombre:
                    return jsonify({"success": False, "error": "No tienes permiso para editar esta tarea"}), 403
        
        data = request.get_json() or {}
        
        if data.get("titulo") is not None:
            tarea.titulo = data.get("titulo")
        if data.get("descripcion") is not None:
            tarea.descripcion = data.get("descripcion")
        if data.get("tipo") is not None:
            tarea.tipo = data.get("tipo")
        if data.get("puntos_maximos") is not None:
            tarea.puntos_maximos = data.get("puntos_maximos")
        if data.get("fecha_limite") is not None:
            if data.get("fecha_limite") == "":
                tarea.fecha_limite = None
            else:
                tarea.fecha_limite = data.get("fecha_limite")
        if data.get("orden") is not None:
            tarea.orden = data.get("orden")
        if "activo" in data:
            tarea.activo = bool(data.get("activo"))
        
        db.session.commit()
        
        return jsonify({"success": True, "msg": "Tarea actualizada exitosamente", "tarea": tarea.to_dict()}), 200
    except Exception as e:
        db.session.rollback()
        logger.error(f"ERROR actualizar_tarea: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@admin_bp.route("/tareas/<int:tarea_id>", methods=["DELETE"])
@profe_o_admin_required
def eliminar_tarea(tarea_id):
    """Eliminar una tarea"""
    try:
        tarea = Tarea.query.get(tarea_id)
        if not tarea:
            return jsonify({"success": False, "error": "Tarea no encontrada"}), 404
        
        # Verificar permisos si es profesor
        user_id = get_current_user_id()
        usuario = Usuario.query.get(user_id)
        
        if normalizar_rol(usuario.rol) == "profe":
            modulo = Modulo.query.get(tarea.modulo_id)
            if modulo:
                curso = Curso.query.get(modulo.curso_id)
                if curso and curso.instructor != usuario.nombre:
                    return jsonify({"success": False, "error": "No tienes permiso para eliminar esta tarea"}), 403
        
        db.session.delete(tarea)
        db.session.commit()
        
        # Reordenar tareas restantes
        tareas = Tarea.query.filter_by(modulo_id=tarea.modulo_id).order_by(Tarea.orden.asc()).all()
        for idx, t in enumerate(tareas, start=1):
            t.orden = idx
        db.session.commit()
        
        return jsonify({"success": True, "msg": "Tarea eliminada exitosamente"}), 200
    except Exception as e:
        db.session.rollback()
        logger.error(f"ERROR eliminar_tarea: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

# ---------------------------
# ENTREGAS (CALIFICACIÓN) - MEJORADO PARA ARCHIVOS
# ---------------------------
@admin_bp.route("/entregas-pendientes", methods=["GET"])
@profe_o_admin_required
def listar_entregas_pendientes():
    """Listar entregas pendientes de calificar con soporte para archivos"""
    try:
        user_id = get_current_user_id()
        usuario = Usuario.query.get(user_id)
        
        # Construir consulta base
        query = Entrega.query
        
        if normalizar_rol(usuario.rol) == "profe":
            # Profesor solo ve entregas de sus cursos
            query = query.join(Tarea).join(Modulo).join(Curso).filter(Curso.instructor == usuario.nombre)
        
        # Filtrar por estado si se proporciona
        estado = request.args.get("estado")
        if estado:
            query = query.filter(Entrega.estado == estado)
        
        # Filtrar por curso si se proporciona
        curso_id = request.args.get("curso_id")
        if curso_id:
            query = query.join(Tarea).join(Modulo).filter(Modulo.curso_id == curso_id)
        
        entregas = query.order_by(Entrega.fecha_entrega.desc()).all()
        
        entregas_data = []
        for entrega in entregas:
            entrega_dict = entrega.to_dict()
            
            # Agregar información adicional
            if entrega.usuario:
                entrega_dict["usuario_nombre"] = entrega.usuario.nombre
                entrega_dict["usuario_email"] = entrega.usuario.email
            
            if entrega.tarea:
                entrega_dict["tarea_titulo"] = entrega.tarea.titulo
                entrega_dict["tarea_puntos_maximos"] = entrega.tarea.puntos_maximos
                
                if entrega.tarea.modulo:
                    entrega_dict["modulo_titulo"] = entrega.tarea.modulo.titulo
                    
                    if entrega.tarea.modulo.curso:
                        entrega_dict["curso_nombre"] = entrega.tarea.modulo.curso.nombre
                        entrega_dict["curso_instructor"] = entrega.tarea.modulo.curso.instructor
                        entrega_dict["curso_id"] = entrega.tarea.modulo.curso.id
            
            # Detectar si es archivo subido (URL interna) o enlace externo
            if entrega.archivo_url:
                if entrega.archivo_url.startswith('/api/curso/uploads/'):
                    entrega_dict["tipo_archivo"] = "archivo_local"
                    # Extraer nombre del archivo
                    filename = entrega.archivo_url.split('/')[-1]
                    entrega_dict["nombre_archivo"] = filename
                    entrega_dict["extension"] = filename.split('.')[-1] if '.' in filename else ''
                else:
                    entrega_dict["tipo_archivo"] = "enlace_externo"
                    entrega_dict["nombre_archivo"] = "Enlace externo"
            
            entregas_data.append(entrega_dict)
        
        return jsonify({"success": True, "entregas": entregas_data}), 200
    except Exception as e:
        logger.error(f"ERROR listar_entregas_pendientes: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@admin_bp.route("/entregas/<int:entrega_id>", methods=["GET"])
@profe_o_admin_required
def obtener_entrega(entrega_id):
    """Obtener una entrega específica con toda su información"""
    try:
        entrega = Entrega.query.get(entrega_id)
        if not entrega:
            return jsonify({"success": False, "error": "Entrega no encontrada"}), 404
        
        # Verificar permisos si es profesor
        user_id = get_current_user_id()
        usuario = Usuario.query.get(user_id)
        
        if normalizar_rol(usuario.rol) == "profe":
            if entrega.tarea and entrega.tarea.modulo and entrega.tarea.modulo.curso:
                if entrega.tarea.modulo.curso.instructor != usuario.nombre:
                    return jsonify({"success": False, "error": "No tienes permiso para ver esta entrega"}), 403
        
        entrega_dict = entrega.to_dict()
        
        # Agregar información adicional
        if entrega.usuario:
            entrega_dict["usuario_nombre"] = entrega.usuario.nombre
            entrega_dict["usuario_email"] = entrega.usuario.email
            entrega_dict["usuario_id"] = entrega.usuario.id
        
        if entrega.tarea:
            entrega_dict["tarea_titulo"] = entrega.tarea.titulo
            entrega_dict["tarea_descripcion"] = entrega.tarea.descripcion
            entrega_dict["tarea_puntos_maximos"] = entrega.tarea.puntos_maximos
            entrega_dict["tarea_tipo"] = entrega.tarea.tipo
            
            if entrega.tarea.modulo:
                entrega_dict["modulo_titulo"] = entrega.tarea.modulo.titulo
                entrega_dict["modulo_id"] = entrega.tarea.modulo.id
                
                if entrega.tarea.modulo.curso:
                    entrega_dict["curso_nombre"] = entrega.tarea.modulo.curso.nombre
                    entrega_dict["curso_instructor"] = entrega.tarea.modulo.curso.instructor
                    entrega_dict["curso_id"] = entrega.tarea.modulo.curso.id
        
        # Detectar tipo de archivo
        if entrega.archivo_url:
            if entrega.archivo_url.startswith('/api/curso/uploads/'):
                entrega_dict["tipo_archivo"] = "archivo_local"
                filename = entrega.archivo_url.split('/')[-1]
                entrega_dict["nombre_archivo"] = filename
                entrega_dict["extension"] = filename.split('.')[-1] if '.' in filename else ''
            else:
                entrega_dict["tipo_archivo"] = "enlace_externo"
        
        return jsonify({"success": True, "entrega": entrega_dict}), 200
    except Exception as e:
        logger.error(f"ERROR obtener_entrega: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@admin_bp.route("/entregas/<int:entrega_id>/calificar", methods=["PUT"])
@profe_o_admin_required
def calificar_entrega(entrega_id):
    """Calificar una entrega"""
    try:
        entrega = Entrega.query.get(entrega_id)
        if not entrega:
            return jsonify({"success": False, "error": "Entrega no encontrada"}), 404
        
        # Verificar permisos si es profesor
        user_id = get_current_user_id()
        usuario = Usuario.query.get(user_id)
        
        if normalizar_rol(usuario.rol) == "profe":
            if entrega.tarea and entrega.tarea.modulo and entrega.tarea.modulo.curso:
                if entrega.tarea.modulo.curso.instructor != usuario.nombre:
                    return jsonify({"success": False, "error": "No tienes permiso para calificar esta entrega"}), 403
        
        data = request.get_json() or {}
        
        if "calificacion" not in data:
            return jsonify({"success": False, "error": "La calificación es requerida"}), 400
        
        # Validar calificación
        calificacion = float(data.get("calificacion"))
        puntos_maximos = entrega.tarea.puntos_maximos if entrega.tarea else 100
        
        if calificacion < 0 or calificacion > puntos_maximos:
            return jsonify({"success": False, "error": f"La calificación debe estar entre 0 y {puntos_maximos}"}), 400
        
        entrega.calificacion = calificacion
        entrega.estado = data.get("estado", "calificado")
        entrega.comentario_profesor = data.get("comentario_profesor", "")
        entrega.fecha_calificacion = datetime.utcnow()
        
        # Verificar si el estudiante aprobó
        porcentaje = (calificacion / puntos_maximos) * 100
        if porcentaje >= 60:  # Umbral de aprobación
            entrega.aprobado = True
        else:
            entrega.aprobado = False
        
        db.session.commit()
        
        return jsonify({
            "success": True, 
            "msg": "Entrega calificada exitosamente", 
            "entrega": entrega.to_dict()
        }), 200
    except Exception as e:
        db.session.rollback()
        logger.error(f"ERROR calificar_entrega: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

# ---------------------------
# PAGOS (SOLO ADMIN)
# ---------------------------
@admin_bp.route("/pagos", methods=["GET"])
@solo_admin_required
def listar_pagos():
    """Listar todos los pagos (solo admin)"""
    try:
        pagos = OrdenPago.query.order_by(OrdenPago.payment_date.desc()).all()
        
        pagos_data = []
        for pago in pagos:
            pago_dict = pago.to_dict()
            
            # Agregar información adicional
            if pago.usuario:
                pago_dict["usuario"] = pago.usuario.nombre
            
            pagos_data.append(pago_dict)
        
        return jsonify({"success": True, "pagos": pagos_data}), 200
    except Exception as e:
        logger.error(f"ERROR listar_pagos: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

# ---------------------------
# REPORTES (SOLO ADMIN)
# ---------------------------
@admin_bp.route("/reportes", methods=["GET"])
@solo_admin_required
def generar_reportes():
    """Generar reportes de pagos (solo admin)"""
    try:
        inicio = request.args.get("inicio")
        fin = request.args.get("fin")
        
        query = OrdenPago.query
        
        if inicio:
            try:
                fecha_inicio = datetime.fromisoformat(inicio)
                query = query.filter(OrdenPago.payment_date >= fecha_inicio)
            except:
                pass
        
        if fin:
            try:
                fecha_fin = datetime.fromisoformat(fin)
                query = query.filter(OrdenPago.payment_date <= fecha_fin)
            except:
                pass
        
        pagos = query.order_by(OrdenPago.payment_date.desc()).all()
        
        reportes_data = []
        for pago in pagos:
            reporte = {
                "id": pago.id,
                "order_id": pago.order_id,
                "usuario": pago.usuario.nombre if pago.usuario else "Usuario desconocido",
                "amount": float(pago.amount),
                "status": pago.status,
                "payment_date": pago.payment_date.isoformat() if pago.payment_date else None,
                "curso": "Curso no especificado"
            }
            
            # Intentar obtener información del curso
            if pago.metadata:
                try:
                    metadata = pago.metadata
                    if isinstance(metadata, str):
                        import json
                        metadata = json.loads(metadata)
                    
                    if "curso_nombre" in metadata:
                        reporte["curso"] = metadata["curso_nombre"]
                except:
                    pass
            
            reportes_data.append(reporte)
        
        return jsonify({"success": True, "reportes": reportes_data}), 200
    except Exception as e:
        logger.error(f"ERROR generar_reportes: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

# =====================================================
# 🔹 ADMIN - GESTIÓN DE EMISORA - CORREGIDA Y FUNCIONAL
# =====================================================

@admin_bp.route("/emisora/estadisticas", methods=["GET"])
@profe_o_admin_required
def estadisticas_emisora():
    """Obtener estadísticas de la emisora"""
    try:
        total_programas = EmisoraPrograma.query.count()
        programas_activos = EmisoraPrograma.query.filter_by(activo=True).count()
        total_preguntas = EmisoraPregunta.query.count()
        preguntas_pendientes = EmisoraPregunta.query.filter_by(estado='pendiente').count()
        preguntas_respondidas = EmisoraPregunta.query.filter_by(estado='respondida').count()
        total_participantes = EmisoraParticipante.query.count()
        participantes_pendientes = EmisoraParticipante.query.filter_by(estado='pendiente').count()
        participantes_aprobados = EmisoraParticipante.query.filter_by(estado='aprobado').count()
        
        return jsonify({
            "success": True,
            "estadisticas": {
                "total_programas": total_programas,
                "programas_activos": programas_activos,
                "total_preguntas": total_preguntas,
                "preguntas_pendientes": preguntas_pendientes,
                "preguntas_respondidas": preguntas_respondidas,
                "total_participantes": total_participantes,
                "participantes_pendientes": participantes_pendientes,
                "participantes_aprobados": participantes_aprobados
            }
        }), 200
        
    except Exception as e:
        logger.error(f"ERROR estadisticas_emisora: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@admin_bp.route("/emisora/programas", methods=["GET"])
@profe_o_admin_required
def listar_programas_emisora():
    """Listar todos los programas de la emisora"""
    try:
        programas = EmisoraPrograma.query.order_by(EmisoraPrograma.orden.asc()).all()
        
        programas_data = []
        for programa in programas:
            programa_info = {
                "id": programa.id,
                "nombre": programa.nombre,
                "descripcion": programa.descripcion,
                "categoria": programa.categoria,
                "dias_semana": programa.dias_semana,
                "hora_inicio": str(programa.hora_inicio) if programa.hora_inicio else "",
                "hora_fin": str(programa.hora_fin) if programa.hora_fin else "",
                "icono": programa.icono,
                "color": programa.color,
                "orden": programa.orden,
                "youtube_url": programa.youtube_url,
                "permite_preguntas": programa.permite_preguntas,
                "permite_participacion": programa.permite_participacion,
                "activo": programa.activo
            }
            
            # Manejo seguro de created_at
            try:
                if hasattr(programa, 'created_at') and programa.created_at:
                    if isinstance(programa.created_at, datetime):
                        programa_info["created_at"] = programa.created_at.strftime("%Y-%m-%d %H:%M:%S")
                    else:
                        programa_info["created_at"] = str(programa.created_at)
                else:
                    programa_info["created_at"] = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
            except:
                programa_info["created_at"] = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
            
            programas_data.append(programa_info)
        
        return jsonify({
            "success": True, 
            "programas": programas_data
        }), 200
        
    except Exception as e:
        logger.error(f"ERROR listar_programas_emisora: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@admin_bp.route("/emisora/programas/<int:programa_id>", methods=["GET"])
@profe_o_admin_required
def obtener_programa_emisora(programa_id):
    """Obtener un programa específico"""
    try:
        programa = EmisoraPrograma.query.get(programa_id)
        if not programa:
            return jsonify({"success": False, "error": "Programa no encontrado"}), 404
        
        programa_data = {
            "id": programa.id,
            "nombre": programa.nombre,
            "descripcion": programa.descripcion,
            "categoria": programa.categoria,
            "dias_semana": programa.dias_semana,
            "hora_inicio": str(programa.hora_inicio) if programa.hora_inicio else "",
            "hora_fin": str(programa.hora_fin) if programa.hora_fin else "",
            "icono": programa.icono,
            "color": programa.color,
            "orden": programa.orden,
            "youtube_url": programa.youtube_url,
            "permite_preguntas": programa.permite_preguntas,
            "permite_participacion": programa.permite_participacion,
            "activo": programa.activo
        }
        
        return jsonify({
            "success": True, 
            "programa": programa_data
        }), 200
        
    except Exception as e:
        logger.error(f"ERROR obtener_programa_emisora: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@admin_bp.route("/emisora/programas", methods=["POST"])
@profe_o_admin_required
def crear_programa_emisora():
    """Crear un nuevo programa"""
    try:
        data = request.get_json() or {}
        print(f"DEBUG: Datos recibidos para crear programa: {data}")
        
        # Validaciones
        required_fields = ["nombre", "descripcion", "categoria", "dias_semana", "hora_inicio", "hora_fin"]
        for field in required_fields:
            if not data.get(field):
                return jsonify({"success": False, "error": f"El campo {field} es requerido"}), 400
        
        # Determinar orden
        ultimo_programa = EmisoraPrograma.query.order_by(EmisoraPrograma.orden.desc()).first()
        orden = (ultimo_programa.orden + 1) if ultimo_programa else 1
        
        # Crear objeto programa
        programa = EmisoraPrograma(
            nombre=data["nombre"],
            descripcion=data["descripcion"],
            categoria=data["categoria"],
            dias_semana=data["dias_semana"],
            hora_inicio=data["hora_inicio"],
            hora_fin=data["hora_fin"],
            icono=data.get("icono", "fas fa-microphone"),
            color=data.get("color", "#4ecdc4"),
            orden=orden,
            youtube_url=data.get("youtube_url", "https://www.youtube.com/live/jfKfPfyJRdk"),
            permite_preguntas=data.get("permite_preguntas", False),
            permite_participacion=data.get("permite_participacion", False),
            activo=data.get("activo", True)
        )
        
        db.session.add(programa)
        db.session.commit()
        
        return jsonify({
            "success": True, 
            "msg": "Programa creado exitosamente",
            "programa_id": programa.id
        }), 201
        
    except Exception as e:
        db.session.rollback()
        logger.error(f"ERROR crear_programa_emisora: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@admin_bp.route("/emisora/programas/<int:programa_id>", methods=["PUT"])
@profe_o_admin_required
def actualizar_programa_emisora(programa_id):
    """Actualizar un programa existente"""
    try:
        data = request.get_json() or {}
        print(f"DEBUG: Datos recibidos para actualizar programa {programa_id}: {data}")
        
        programa = EmisoraPrograma.query.get(programa_id)
        if not programa:
            return jsonify({"success": False, "error": "Programa no encontrado"}), 404
        
        # Actualizar campos
        if "nombre" in data:
            programa.nombre = data["nombre"]
        if "descripcion" in data:
            programa.descripcion = data["descripcion"]
        if "categoria" in data:
            programa.categoria = data["categoria"]
        if "dias_semana" in data:
            programa.dias_semana = data["dias_semana"]
        if "hora_inicio" in data:
            programa.hora_inicio = data["hora_inicio"]
        if "hora_fin" in data:
            programa.hora_fin = data["hora_fin"]
        if "icono" in data:
            programa.icono = data["icono"]
        if "color" in data:
            programa.color = data["color"]
        if "orden" in data:
            programa.orden = data["orden"]
        if "youtube_url" in data:
            programa.youtube_url = data["youtube_url"]
        if "permite_preguntas" in data:
            programa.permite_preguntas = data["permite_preguntas"]
        if "permite_participacion" in data:
            programa.permite_participacion = data["permite_participacion"]
        if "activo" in data:
            programa.activo = data["activo"]
        
        db.session.commit()
        
        return jsonify({
            "success": True, 
            "msg": "Programa actualizado exitosamente"
        }), 200
        
    except Exception as e:
        db.session.rollback()
        logger.error(f"ERROR actualizar_programa_emisora: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@admin_bp.route("/emisora/programas/<int:programa_id>", methods=["DELETE"])
@profe_o_admin_required
def eliminar_programa_emisora(programa_id):
    """Eliminar un programa"""
    try:
        programa = EmisoraPrograma.query.get(programa_id)
        if not programa:
            return jsonify({"success": False, "error": "Programa no encontrado"}), 404
        
        db.session.delete(programa)
        db.session.commit()
        
        return jsonify({
            "success": True, 
            "msg": "Programa eliminado exitosamente"
        }), 200
        
    except Exception as e:
        db.session.rollback()
        logger.error(f"ERROR eliminar_programa_emisora: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@admin_bp.route("/emisora/preguntas/pendientes", methods=["GET"])
@profe_o_admin_required
def listar_preguntas_pendientes():
    """Listar preguntas pendientes de responder"""
    try:
        preguntas = EmisoraPregunta.query.filter_by(
            estado='pendiente'
        ).order_by(EmisoraPregunta.fecha_pregunta.desc()).all()
        
        preguntas_data = []
        for pregunta in preguntas:
            usuario = Usuario.query.get(pregunta.usuario_id)
            programa = EmisoraPrograma.query.get(pregunta.programa_id)
            
            fecha_pregunta = ""
            try:
                if hasattr(pregunta, 'fecha_pregunta') and pregunta.fecha_pregunta:
                    if isinstance(pregunta.fecha_pregunta, datetime):
                        fecha_pregunta = pregunta.fecha_pregunta.strftime("%d/%m/%Y %H:%M")
                    else:
                        fecha_pregunta = str(pregunta.fecha_pregunta)
            except:
                fecha_pregunta = "Fecha no disponible"
            
            preguntas_data.append({
                "id": pregunta.id,
                "programa": programa.nombre if programa else "Programa desconocido",
                "usuario": usuario.nombre if usuario and not pregunta.anonima else "Anónimo",
                "usuario_email": usuario.email if usuario and not pregunta.anonima else "",
                "pregunta": pregunta.pregunta,
                "anonima": pregunta.anonima,
                "fecha_pregunta": fecha_pregunta,
                "programa_id": pregunta.programa_id
            })
        
        return jsonify({
            "success": True, 
            "preguntas": preguntas_data
        }), 200
        
    except Exception as e:
        logger.error(f"ERROR listar_preguntas_pendientes: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@admin_bp.route("/emisora/preguntas/<int:pregunta_id>/responder", methods=["PUT"])
@profe_o_admin_required
def responder_pregunta_emisora(pregunta_id):
    """Responder una pregunta"""
    try:
        data = request.get_json() or {}
        
        if not data.get("respuesta"):
            return jsonify({"success": False, "error": "La respuesta es requerida"}), 400
        
        pregunta = EmisoraPregunta.query.get(pregunta_id)
        if not pregunta:
            return jsonify({"success": False, "error": "Pregunta no encontrada"}), 404
        
        pregunta.respuesta = data.get("respuesta")
        pregunta.estado = "respondida"
        pregunta.fecha_respuesta = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify({
            "success": True, 
            "msg": "Pregunta respondida exitosamente"
        }), 200
        
    except Exception as e:
        db.session.rollback()
        logger.error(f"ERROR responder_pregunta_emisora: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@admin_bp.route("/emisora/participantes/pendientes", methods=["GET"])
@profe_o_admin_required
def listar_participantes_pendientes():
    """Listar solicitudes de participación pendientes"""
    try:
        participantes = EmisoraParticipante.query.filter_by(
            estado='pendiente'
        ).order_by(EmisoraParticipante.fecha_solicitud.desc()).all()
        
        participantes_data = []
        for participante in participantes:
            usuario = Usuario.query.get(participante.usuario_id)
            programa = EmisoraPrograma.query.get(participante.programa_id)
            
            fecha_solicitud = ""
            try:
                if hasattr(participante, 'fecha_solicitud') and participante.fecha_solicitud:
                    if isinstance(participante.fecha_solicitud, datetime):
                        fecha_solicitud = participante.fecha_solicitud.strftime("%d/%m/%Y")
                    else:
                        fecha_solicitud = str(participante.fecha_solicitud)
            except:
                fecha_solicitud = "Fecha no disponible"
            
            participantes_data.append({
                "id": participante.id,
                "programa": programa.nombre if programa else "Programa desconocido",
                "usuario": usuario.nombre if usuario else "Usuario desconocido",
                "usuario_email": usuario.email if usuario else "",
                "tipo": participante.tipo,
                "titulo": participante.titulo,
                "descripcion": participante.descripcion,
                "fecha_solicitud": fecha_solicitud,
                "programa_id": participante.programa_id,
                "archivo_url": participante.archivo_url
            })
        
        return jsonify({
            "success": True, 
            "participantes": participantes_data
        }), 200
        
    except Exception as e:
        logger.error(f"ERROR listar_participantes_pendientes: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@admin_bp.route("/emisora/participantes/<int:participante_id>/aprobar", methods=["PUT"])
@profe_o_admin_required
def aprobar_participante(participante_id):
    """Aprobar solicitud de participación"""
    try:
        participante = EmisoraParticipante.query.get(participante_id)
        if not participante:
            return jsonify({"success": False, "error": "Solicitud no encontrada"}), 404
        
        participante.estado = "aprobado"
        participante.fecha_respuesta = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify({
            "success": True, 
            "msg": "Solicitud aprobada exitosamente"
        }), 200
        
    except Exception as e:
        db.session.rollback()
        logger.error(f"ERROR aprobar_participante: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@admin_bp.route("/emisora/participantes/<int:participante_id>/rechazar", methods=["PUT"])
@profe_o_admin_required
def rechazar_participante(participante_id):
    """Rechazar solicitud de participación"""
    try:
        data = request.get_json() or {}
        
        participante = EmisoraParticipante.query.get(participante_id)
        if not participante:
            return jsonify({"success": False, "error": "Solicitud no encontrada"}), 404
        
        participante.estado = "rechazado"
        participante.comentario_admin = data.get("comentario", "")
        participante.fecha_respuesta = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify({
            "success": True, 
            "msg": "Solicitud rechazada exitosamente"
        }), 200
        
    except Exception as e:
        db.session.rollback()
        logger.error(f"ERROR rechazar_participante: {e}")
        return jsonify({"success": False, "error": str(e)}), 500