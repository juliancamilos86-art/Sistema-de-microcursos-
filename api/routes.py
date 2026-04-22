from flask import render_template, session, redirect, url_for
from flask import Blueprint, jsonify, request
from api.models import Curso, Inscripcion, Usuario
from api import db
from flask_jwt_extended import jwt_required
from werkzeug.security import generate_password_hash, check_password_hash
from api.jwt_utils import create_token, get_current_user_id, admin_required

main_bp = Blueprint("main", __name__)

# ============================================
# RUTAS DE VISTAS (PÁGINAS HTML)
# ============================================

@main_bp.route('/')
def index():
    return redirect(url_for('auth_bp.login'))

@main_bp.route("/login-page", methods=["GET"])
def login_page():
    session.clear()
    return render_template("login.html")

@main_bp.route("/register-page", methods=["GET"])
def register_page():
    return render_template("register.html")

@main_bp.route("/dashboard-page", methods=["GET"])
@jwt_required()
def dashboard_page():
    return render_template("dashboard.html")

@main_bp.route("/cursos-page", methods=["GET"])
@jwt_required()
def cursos_page():
    return render_template("cursos.html")

@main_bp.route("/admin-page", methods=["GET"])
@jwt_required()
def admin_page():
    return render_template("admin.html")

@main_bp.route("/mis-cursos-page", methods=["GET"])
@jwt_required()
def mis_cursos_page():
    return render_template("mis-cursos.html")


# ============================================
# API - AUTENTICACIÓN
# ============================================

@main_bp.route("/api/auth/register", methods=["POST"])
def register():
    try:
        data = request.json
        if not data.get("nombre") or not data.get("email") or not data.get("password"):
            return jsonify({"msg": "Todos los campos son requeridos"}), 400

        if "@" not in data["email"]:
            return jsonify({"msg": "Email inválido"}), 400

        if len(data["password"]) < 6:
            return jsonify({"msg": "La contraseña debe tener al menos 6 caracteres"}), 400

        if Usuario.query.filter_by(email=data["email"]).first():
            return jsonify({"msg": "El email ya está registrado"}), 400

        nuevo_usuario = Usuario(
            nombre=data["nombre"],
            email=data["email"],
            rol=data.get("rol", "user")
        )
        nuevo_usuario.set_password(data["password"])
        db.session.add(nuevo_usuario)
        db.session.commit()

        return jsonify({"msg": "Usuario registrado correctamente", "usuario": nuevo_usuario.to_dict()}), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({"msg": f"Error al registrar usuario: {str(e)}"}), 500


@main_bp.route("/api/auth/login", methods=["POST"])
def login():
    try:
        data = request.json
        if not data.get("email") or not data.get("password"):
            return jsonify({"msg": "Email y contraseña son requeridos"}), 400

        usuario = Usuario.query.filter_by(email=data["email"]).first()
        if not usuario or not usuario.check_password(data["password"]):
            return jsonify({"msg": "Email o contraseña incorrectos"}), 401

        access_token = create_token(usuario)
        return jsonify({"msg": f"Bienvenido {usuario.nombre}", "access_token": access_token, "usuario": usuario.to_dict()}), 200

    except Exception as e:
        return jsonify({"msg": f"Error al iniciar sesión: {str(e)}"}), 500


@main_bp.route("/api/auth/profile", methods=["GET"])
@jwt_required()
def profile():
    try:
        user_id = get_current_user_id()
        usuario = Usuario.query.get(user_id)
        if not usuario:
            return jsonify({"msg": "Usuario no encontrado"}), 404

        return jsonify({"usuario": usuario.to_dict()}), 200

    except Exception as e:
        return jsonify({"msg": f"Error al obtener perfil: {str(e)}"}), 500


@main_bp.route("/api/auth/me", methods=["GET"])
@jwt_required()
def get_current_user():
    try:
        user_id = get_current_user_id()
        usuario = Usuario.query.get(user_id)
        if not usuario:
            return jsonify({"msg": "Usuario no encontrado"}), 404

        return jsonify({
            "id": usuario.id,
            "user_id": usuario.id,
            "email": usuario.email,
            "nombre": usuario.nombre,
            "rol": usuario.rol,
            "tipo_suscripcion": usuario.tipo_suscripcion
        }), 200

    except Exception as e:
        return jsonify({"msg": f"Error al obtener usuario: {str(e)}"}), 500





# ============================================
# API - INSCRIPCIONES (Método alternativo legacy)
# ============================================

@main_bp.route("/api/inscribir/<int:curso_id>", methods=["POST"])
@jwt_required()
def inscribir(curso_id):
    """Método legacy - Usar /api/inscripciones en su lugar"""
    try:
        user_id = get_current_user_id()
        usuario = Usuario.query.get(user_id)
        curso = Curso.query.get(curso_id)

        if not curso:
            return jsonify({"msg": "Curso no encontrado"}), 404
        if not curso.activo:
            return jsonify({"msg": "Este curso no está disponible"}), 400

        if Inscripcion.query.filter_by(usuario_id=usuario.id, curso_id=curso.id).first():
            return jsonify({"msg": "Ya estás inscrito en este curso"}), 400

        inscripcion = Inscripcion(usuario_id=usuario.id, curso_id=curso.id, progreso=0, completado=False)
        db.session.add(inscripcion)
        db.session.commit()

        return jsonify({"msg": f"Te has inscrito exitosamente en {curso.nombre}", "inscripcion": inscripcion.to_dict()}), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({"msg": f"Error al inscribirse: {str(e)}"}), 500


@main_bp.route("/api/desinscribir/<int:curso_id>", methods=["DELETE"])
@jwt_required()
def desinscribir(curso_id):
    try:
        user_id = get_current_user_id()
        inscripcion = Inscripcion.query.filter_by(usuario_id=user_id, curso_id=curso_id).first()
        if not inscripcion:
            return jsonify({"msg": "No estás inscrito en este curso"}), 404

        db.session.delete(inscripcion)
        db.session.commit()
        return jsonify({"msg": "Te has desinscrito del curso exitosamente"}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({"msg": f"Error al desinscribirse: {str(e)}"}), 500


# ============================================
# API - ADMIN - CRUD CURSOS
# ============================================

@main_bp.route("/api/admin/cursos", methods=["POST"])
@jwt_required()
@admin_required()
def crear_curso():
    try:
        data = request.json
        if not data.get("nombre"):
            return jsonify({"msg": "El nombre del curso es requerido"}), 400

        # Generar código automático
        ultimo_curso = Curso.query.order_by(Curso.id.desc()).first()
        nuevo_id = (ultimo_curso.id + 1) if ultimo_curso else 1
        codigo = f"CURSO-{str(nuevo_id).zfill(6)}"

        curso = Curso(
            codigo=codigo,
            nombre=data["nombre"],
            descripcion=data.get("descripcion", ""),
            modalidad=data.get("modalidad", "basica"),
            duracion_horas=data.get("duracion_horas", 0),
            nivel=data.get("nivel", "Básico"),
            instructor=data.get("instructor", ""),
            precio=data.get("precio", 0),
            tiene_insignia=data.get("tiene_insignia", False),
            activo=data.get("activo", True)
        )
        db.session.add(curso)
        db.session.commit()
        return jsonify({"msg": "Curso creado exitosamente", "curso": curso.to_dict()}), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({"msg": f"Error al crear curso: {str(e)}"}), 500


@main_bp.route("/api/admin/cursos/<int:curso_id>", methods=["PUT"])
@jwt_required()
@admin_required()
def actualizar_curso(curso_id):
    try:
        curso = Curso.query.get(curso_id)
        if not curso:
            return jsonify({"msg": "Curso no encontrado"}), 404

        data = request.json
        curso.nombre = data.get("nombre", curso.nombre)
        curso.descripcion = data.get("descripcion", curso.descripcion)
        curso.modalidad = data.get("modalidad", curso.modalidad)
        curso.duracion_horas = data.get("duracion_horas", curso.duracion_horas)
        curso.nivel = data.get("nivel", curso.nivel)
        curso.instructor = data.get("instructor", curso.instructor)
        curso.precio = data.get("precio", curso.precio)
        curso.tiene_insignia = data.get("tiene_insignia", curso.tiene_insignia)
        curso.activo = data.get("activo", curso.activo)
        db.session.commit()

        return jsonify({"msg": "Curso actualizado exitosamente", "curso": curso.to_dict()}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({"msg": f"Error al actualizar curso: {str(e)}"}), 500


@main_bp.route("/api/admin/cursos/<int:curso_id>", methods=["DELETE"])
@jwt_required()
@admin_required()
def eliminar_curso(curso_id):
    try:
        curso = Curso.query.get(curso_id)
        if not curso:
            return jsonify({"msg": "Curso no encontrado"}), 404

        db.session.delete(curso)
        db.session.commit()
        return jsonify({"msg": "Curso eliminado exitosamente"}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({"msg": f"Error al eliminar curso: {str(e)}"}), 500


# ============================================
# API - ADMIN - USUARIOS Y ESTADÍSTICAS
# ============================================

@main_bp.route("/api/admin/usuarios", methods=["GET"])
@jwt_required()
@admin_required()
def listar_usuarios():
    try:
        usuarios = Usuario.query.all()
        return jsonify({"usuarios": [usuario.to_dict() for usuario in usuarios]}), 200
    except Exception as e:
        return jsonify({"msg": f"Error al obtener usuarios: {str(e)}"}), 500


@main_bp.route("/api/admin/estadisticas", methods=["GET"])
@jwt_required()
@admin_required()
def estadisticas():
    try:
        return jsonify({
            "total_usuarios": Usuario.query.count(),
            "total_cursos": Curso.query.count(),
            "cursos_activos": Curso.query.filter_by(activo=True).count(),
            "total_inscripciones": Inscripcion.query.count()
        }), 200

    except Exception as e:
        return jsonify({"msg": f"Error al obtener estadísticas: {str(e)}"}), 500


@main_bp.route("/api/admin/usuarios/<int:user_id>", methods=["PUT"])
@jwt_required()
@admin_required()
def actualizar_usuario(user_id):
    usuario = Usuario.query.get(user_id)
    if not usuario:
        return jsonify({"msg": "Usuario no encontrado"}), 404

    data = request.json
    usuario.nombre = data.get("nombre", usuario.nombre)
    usuario.email = data.get("email", usuario.email)
    usuario.rol = data.get("rol", usuario.rol)
    if data.get("password"):
        usuario.set_password(data["password"])

    db.session.commit()
    return jsonify({"msg": "Usuario actualizado exitosamente", "usuario": usuario.to_dict()}), 200


@main_bp.route("/api/admin/usuarios/<int:user_id>", methods=["DELETE"])
@jwt_required()
@admin_required()
def eliminar_usuario(user_id):
    usuario = Usuario.query.get(user_id)
    if not usuario:
        return jsonify({"msg": "Usuario no encontrado"}), 404
    db.session.delete(usuario)
    db.session.commit()
    return jsonify({"msg": "Usuario eliminado exitosamente"}), 200


@main_bp.route("/api/admin/suscripciones/<int:sus_id>", methods=["DELETE"])
@jwt_required()
@admin_required()
def eliminar_suscripcion(sus_id):
    sus = Inscripcion.query.get(sus_id)
    if not sus:
        return jsonify({"msg": "Suscripción no encontrada"}), 404
    db.session.delete(sus)
    db.session.commit()
    return jsonify({"msg": "Suscripción eliminada exitosamente"}), 200


# ============================================
# MANEJO DE ERRORES
# ============================================

@main_bp.errorhandler(404)
def not_found(error):
    return jsonify({"msg": "Recurso no encontrado"}), 404


@main_bp.errorhandler(500)
def internal_error(error):
    return jsonify({"msg": "Error interno del servidor"}), 500
# En api/routes.py (main_bp), agrega esta ruta:

@main_bp.route("/curso/<int:curso_id>", methods=["GET"])
def curso_page(curso_id):
    """Página para ver el contenido de un curso con sus módulos"""
    # Simplemente renderiza el template y pasa el curso_id
    # El JavaScript del template manejará la carga de datos con el token
    return render_template("curso.html", curso_id=curso_id)
# ============================================
# API - CURSOS
# ============================================

@main_bp.route("/api/cursos", methods=["GET"])
@jwt_required()
def get_cursos():
    """Obtener todos los cursos disponibles con paginación"""
    try:
        # Obtener parámetros de paginación
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 12, type=int)
        
        # Obtener cursos activos con paginación
        cursos_query = Curso.query.filter_by(activo=True)
        total_cursos = cursos_query.count()
        
        # Calcular offset y obtener cursos de la página actual
        offset = (page - 1) * per_page
        cursos = cursos_query.offset(offset).limit(per_page).all()
        
        # Calcular total de páginas
        total_pages = (total_cursos + per_page - 1) // per_page
        
        # Preparar respuesta
        cursos_data = []
        for curso in cursos:
            curso_dict = curso.to_dict()
            
            # Verificar si el usuario actual está inscrito
            user_id = get_current_user_id()
            if user_id:
                inscripcion = Inscripcion.query.filter_by(
                    usuario_id=user_id, 
                    curso_id=curso.id
                ).first()
                curso_dict['inscrito'] = inscripcion is not None
                if inscripcion:
                    curso_dict['progreso'] = inscripcion.progreso
                    curso_dict['completado'] = inscripcion.completado
            else:
                curso_dict['inscrito'] = False
            
            cursos_data.append(curso_dict)
        
        return jsonify({
            "success": True,
            "cursos": cursos_data,
            "pagination": {
                "page": page,
                "per_page": per_page,
                "total": total_cursos,
                "total_pages": total_pages,
                "has_next": page < total_pages,
                "has_prev": page > 1
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@main_bp.route("/api/mis-cursos", methods=["GET"])
@jwt_required()
def get_mis_cursos():
    """Obtener los cursos en los que el usuario está inscrito"""
    try:
        # Obtener el usuario actual
        user_id = get_current_user_id()
        
        if not user_id:
            return jsonify({
                "success": False,
                "error": "Usuario no autenticado"
            }), 401
        
        # Obtener las inscripciones del usuario con información del curso
        inscripciones = Inscripcion.query.filter_by(usuario_id=user_id).all()
        
        cursos_data = []
        for inscripcion in inscripciones:
            curso = Curso.query.get(inscripcion.curso_id)
            if curso:
                curso_dict = curso.to_dict()
                curso_dict.update({
                    'inscripcion_id': inscripcion.id,
                    'fecha_inscripcion': inscripcion.fecha_inscripcion.isoformat() if inscripcion.fecha_inscripcion else None,
                    'progreso': inscripcion.progreso,
                    'completado': inscripcion.completado,
                    'ultimo_acceso': inscripcion.ultimo_acceso.isoformat() if inscripcion.ultimo_acceso else None
                })
                cursos_data.append(curso_dict)
        
        return jsonify({
            "success": True,
            "cursos": cursos_data,
            "total": len(cursos_data)
        }), 200
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@main_bp.route("/api/dashboard/stats", methods=["GET"])
@jwt_required()
def get_dashboard_stats():
    """Obtener estadísticas para el dashboard"""
    try:
        # Obtener el usuario actual
        user_id = get_current_user_id()
        usuario = Usuario.query.get(user_id)
        
        if not usuario:
            return jsonify({
                "success": False,
                "error": "Usuario no encontrado"
            }), 404
        
        # Obtener estadísticas
        total_cursos = Curso.query.filter_by(activo=True).count()
        
        mis_cursos = Inscripcion.query.filter_by(usuario_id=user_id).count()
        
        cursos_completados = Inscripcion.query.filter_by(
            usuario_id=user_id, 
            completado=True
        ).count()
        
        return jsonify({
            "success": True,
            "stats": {
                "total_cursos": total_cursos,
                "mis_cursos": mis_cursos,
                "cursos_completados": cursos_completados,
                "tiene_suscripcion": bool(usuario.tipo_suscripcion)
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

# ============================================
# API - INSCRIPCIONES (ruta simplificada)
# ============================================

@main_bp.route("/api/inscripciones", methods=["POST"])
@jwt_required()
def crear_inscripcion():
    """Inscribirse a un curso"""
    try:
        data = request.json
        curso_id = data.get("curso_id")
        
        if not curso_id:
            return jsonify({
                "success": False,
                "error": "ID del curso es requerido"
            }), 400
        
        user_id = get_current_user_id()
        
        # Verificar si el curso existe
        curso = Curso.query.get(curso_id)
        if not curso:
            return jsonify({
                "success": False,
                "error": "Curso no encontrado"
            }), 404
        
        if not curso.activo:
            return jsonify({
                "success": False,
                "error": "Este curso no está disponible"
            }), 400
        
        # Verificar si ya está inscrito
        inscripcion_existente = Inscripcion.query.filter_by(
            usuario_id=user_id,
            curso_id=curso_id
        ).first()
        
        if inscripcion_existente:
            return jsonify({
                "success": False,
                "error": "Ya estás inscrito en este curso"
            }), 400
        
        # Crear nueva inscripción
        nueva_inscripcion = Inscripcion(
            usuario_id=user_id,
            curso_id=curso_id,
            progreso=0,
            completado=False
        )
        
        db.session.add(nueva_inscripcion)
        db.session.commit()
        
        return jsonify({
            "success": True,
            "message": f"Te has inscrito exitosamente en {curso.nombre}",
            "inscripcion": {
                "id": nueva_inscripcion.id,
                "curso_id": curso_id,
                "curso_nombre": curso.nombre,
                "progreso": 0,
                "fecha_inscripcion": nueva_inscripcion.fecha_inscripcion.isoformat()
            }
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500
    
@app.route('/curso/<int:curso_id>/contenido')
@login_required
def contenido_curso(curso_id):
    """Vista principal del contenido del curso"""
    curso = Curso.query.get_or_404(curso_id)
    
    # Verificar si el usuario está inscrito
    inscripcion = Inscripcion.query.filter_by(
        usuario_id=current_user.id,
        curso_id=curso.id
    ).first()
    
    # Si no está inscrito y el curso no es gratuito
    if not inscripcion and curso.precio > 0:
        flash('Debes inscribirte en este curso para ver el contenido', 'warning')
        return redirect(url_for('detalle_curso', curso_id=curso.id))
    
    # Obtener módulos del curso ordenados
    modulos = Modulo.query.filter_by(
        curso_id=curso.id,
        activo=True
    ).order_by(Modulo.orden).all()
    
    # Obtener módulos completados por el usuario
    modulos_completados_ids = []
    if inscripcion:
        progresos = ProgresoModulo.query.filter_by(
            usuario_id=current_user.id,
            curso_id=curso.id,
            completado=True
        ).all()
        modulos_completados_ids = [p.modulo_id for p in progresos]
    
    # Si hay módulos, redirigir al primero por defecto
    if modulos:
        primer_modulo = modulos[0]
        # Verificar si el primer módulo está desbloqueado
        if primer_modulo.esta_desbloqueado(current_user, curso):
            return redirect(url_for('ver_modulo_curso', 
                                  curso_id=curso.id, 
                                  modulo_id=primer_modulo.id))
    
    return render_template('curso/contenido.html',
                         curso=curso,
                         modulos=modulos,
                         inscripcion=inscripcion,
                         modulos_completados_ids=modulos_completados_ids)


@app.route('/curso/<int:curso_id>/modulo/<int:modulo_id>')
@login_required
def ver_modulo_curso(curso_id, modulo_id):
    """Vista para ver un módulo específico del curso"""
    curso = Curso.query.get_or_404(curso_id)
    modulo = Modulo.query.get_or_404(modulo_id)
    
    # Verificar que el módulo pertenezca al curso
    if modulo.curso_id != curso.id:
        abort(404)
    
    # Verificar si el usuario está inscrito
    inscripcion = Inscripcion.query.filter_by(
        usuario_id=current_user.id,
        curso_id=curso.id
    ).first()
    
    # Obtener todos los módulos del curso ordenados
    modulos = Modulo.query.filter_by(
        curso_id=curso.id,
        activo=True
    ).order_by(Modulo.orden).all()
    
    # Encontrar índice del módulo actual
    modulo_actual_index = next((i for i, m in enumerate(modulos) if m.id == modulo.id), 0)
    
    # Determinar módulos anterior y siguiente
    modulo_anterior = modulos[modulo_actual_index - 1] if modulo_actual_index > 0 else None
    modulo_siguiente = modulos[modulo_actual_index + 1] if modulo_actual_index < len(modulos) - 1 else None
    
    # Obtener módulos completados por el usuario
    modulos_completados_ids = []
    if inscripcion:
        progresos = ProgresoModulo.query.filter_by(
            usuario_id=current_user.id,
            curso_id=curso.id,
            completado=True
        ).all()
        modulos_completados_ids = [p.modulo_id for p in progresos]
    
    # Registrar progreso si el usuario está inscrito y el módulo está desbloqueado
    if inscripcion and modulo.esta_desbloqueado(current_user, curso):
        # Marcar como visto
        progreso = ProgresoModulo.query.filter_by(
            usuario_id=current_user.id,
            curso_id=curso.id,
            modulo_id=modulo.id
        ).first()
        
        if not progreso:
            progreso = ProgresoModulo(
                usuario_id=current_user.id,
                curso_id=curso.id,
                modulo_id=modulo.id,
                completado=True,
                fecha_completado=datetime.utcnow()
            )
            db.session.add(progreso)
        elif not progreso.completado:
            progreso.completado = True
            progreso.fecha_completado = datetime.utcnow()
        
        # Actualizar progreso general del curso
        modulos_completados = ProgresoModulo.query.filter_by(
            usuario_id=current_user.id,
            curso_id=curso.id,
            completado=True
        ).count()
        
        total_modulos = len(modulos)
        if total_modulos > 0:
            nuevo_progreso = int((modulos_completados / total_modulos) * 100)
            if nuevo_progreso > inscripcion.progreso:
                inscripcion.progreso = nuevo_progreso
                
                # Marcar como completado si llegó al 100%
                if nuevo_progreso >= 100 and not inscripcion.completado:
                    inscripcion.completado = True
                    inscripcion.fecha_completado = datetime.utcnow()
        
        db.session.commit()
    
    return render_template('curso/contenido.html',
                         curso=curso,
                         modulo_actual=modulo,
                         modulos=modulos,
                         modulo_anterior=modulo_anterior,
                         modulo_siguiente=modulo_siguiente,
                         inscripcion=inscripcion,
                         modulos_completados_ids=modulos_completados_ids)


@app.route('/registrar_progreso_video/<int:modulo_id>', methods=['POST'])
@login_required
def registrar_progreso_video(modulo_id):
    """Endpoint para registrar progreso de video"""
    modulo = Modulo.query.get_or_404(modulo_id)
    
    data = request.get_json()
    tiempo_visto = data.get('tiempo_visto', 0)
    
    # Actualizar tiempo dedicado
    progreso = ProgresoModulo.query.filter_by(
        usuario_id=current_user.id,
        modulo_id=modulo.id
    ).first()
    
    if progreso:
        progreso.tiempo_dedicado_minutos = tiempo_visto // 60
        db.session.commit()
    
    return jsonify({'success': True})

                                                    
@app.route('/perfil')
@app.route('/perfil/ver')
def redirigir_perfil():
    return redirect('/api/perfil/')

@app.route('/perfil/editar')
def redirigir_editar():
    return redirect('/api/perfil/editar')

@app.route('/perfil/avatar')
def redirigir_avatar():
    return redirect('/api/perfil/avatar/cuantico')