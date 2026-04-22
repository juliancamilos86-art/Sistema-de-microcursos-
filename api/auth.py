from flask import Blueprint, jsonify, request, session
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from datetime import timedelta
from . import db
from .models import Usuario
from .jwt_utils import get_current_user_id
from .utils import validar_email, validar_password

# ============================================================
# 🔹 CONFIGURACIÓN DEL BLUEPRINT
# ============================================================

auth_bp = Blueprint('auth_bp', __name__, url_prefix='/api/auth')

# Duración del token JWT y sesión
JWT_EXPIRES = timedelta(hours=24)
SESSION_LIFETIME = timedelta(hours=24)


# ============================================================
# 🔹 UTILIDADES INTERNAS
# ============================================================

def create_user_session(usuario):
    """
    Crear sesión de Flask con datos del usuario.
    Esto permite navegación HTML sin necesidad de JWT en cada request.
    """
    session.permanent = True
    session['usuario'] = {
        'id': usuario.id,
        'nombre': usuario.nombre,
        'email': usuario.email,
        'rol': usuario.rol,
        'tipo_suscripcion': usuario.tipo_suscripcion
    }
    print(f"✅ Sesión creada para usuario: {usuario.id} ({usuario.email})")


def create_jwt_token(usuario):
    """
    Crear token JWT con información adicional del usuario.
    """
    access_token = create_access_token(
        identity=str(usuario.id),
        additional_claims={
            "rol": usuario.rol,
            "nombre": usuario.nombre,
            "email": usuario.email
        },
        expires_delta=JWT_EXPIRES
    )
    print(f"✅ Token JWT generado para usuario: {usuario.id}")
    return access_token
#============================================================
# 🔹 NUEVO ENDPOINT DE AUTENTICACIÓN
# ============================================================
@auth_bp.route("/api/auth/me", methods=["GET"])
@jwt_required()
def get_current_user_info():
    """Obtener información del usuario actual - NUEVO ENDPOINT"""
    try:
        identidad = get_jwt_identity()
        
        # Manejar diferentes formatos de identidad
        if isinstance(identidad, dict):
            usuario_id = identidad.get('id', identidad)
        else:
            usuario_id = identidad
            
        usuario = Usuario.query.get(usuario_id)
        
        if not usuario:
            return jsonify({'success': False, 'error': 'Usuario no encontrado'}), 404
        
        return jsonify({
            'success': True,
            'usuario': {
                'id': usuario.id,
                'nombre': usuario.nombre,
                'email': usuario.email,
                'rol': usuario.rol
            }
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500
    
# ============================================================
# 🔹 REGISTRO DE USUARIOS
# ============================================================

@auth_bp.route('/register', methods=['POST'])
def register():
    """
    Registrar un nuevo usuario en el sistema.
    
    Body JSON:
    {
        "nombre": "Juan Pérez",
        "email": "juan@ejemplo.com",
        "password": "password123",
        "rol": "user" (opcional, default: "user")
    }
    """
    try:
        data = request.get_json()
        
        # Validar campos requeridos
        nombre = data.get('nombre', '').strip()
        email = data.get('email', '').strip().lower()
        password = data.get('password', '')
        rol = data.get('rol', 'user')

        if not all([nombre, email, password]):
            return jsonify({
                'success': False,
                'msg': 'Todos los campos son obligatorios'
            }), 400

        # Validar email
        if not validar_email(email):
            return jsonify({
                'success': False,
                'msg': 'Correo electrónico inválido'
            }), 400

        # Validar contraseña
        valido, mensaje = validar_password(password)
        if not valido:
            return jsonify({
                'success': False,
                'msg': mensaje
            }), 400

        # Verificar si el email ya existe
        if Usuario.query.filter_by(email=email).first():
            return jsonify({
                'success': False,
                'msg': 'El correo electrónico ya está registrado'
            }), 409

        # Crear nuevo usuario
        nuevo_usuario = Usuario(
            nombre=nombre,
            email=email,
            rol=rol
        )
        nuevo_usuario.set_password(password)

        db.session.add(nuevo_usuario)
        db.session.commit()
        
        print(f"✅ Usuario registrado: {nuevo_usuario.id} ({email})")

        return jsonify({
            'success': True,
            'msg': 'Usuario registrado exitosamente',
            'usuario': nuevo_usuario.to_dict()
        }), 201

    except Exception as e:
        db.session.rollback()
        print(f"❌ Error en registro: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'msg': 'Error interno del servidor'
        }), 500


# ============================================================
# 🔹 INICIO DE SESIÓN (AUTENTICACIÓN DUAL)
# ============================================================

@auth_bp.route('/login', methods=['POST'])
def login():
    """
    Iniciar sesión con autenticación dual (Sesión + JWT).
    
    - Crea sesión de Flask para navegación HTML
    - Genera token JWT para llamadas API
    
    Body JSON:
    {
        "email": "usuario@ejemplo.com",
        "password": "password123"
    }
    """
    try:
        # Obtener datos del request (JSON o form-data)
        data = request.get_json() or request.form
        email = data.get("email", "").strip().lower()
        password = data.get("password", "")

        # Validar campos
        if not email or not password:
            return jsonify({
                "success": False,
                "msg": "Email y contraseña son requeridos"
            }), 400

        # Buscar usuario
        usuario = Usuario.query.filter_by(email=email).first()

        # Verificar credenciales
        if not usuario or not usuario.check_password(password):
            print(f"⚠️ Intento de login fallido: {email}")
            return jsonify({
                "success": False,
                "msg": "Credenciales inválidas"
            }), 401

        # Verificar que el usuario esté activo
        if not usuario.activo:
            return jsonify({
                "success": False,
                "msg": "Usuario desactivado. Contacta al administrador"
            }), 403

        # ✅ CREAR SESIÓN DE FLASK (para navegación HTML)
        create_user_session(usuario)

        # ✅ CREAR TOKEN JWT (para APIs)
        access_token = create_jwt_token(usuario)

        print(f"✅ Login exitoso - Usuario: {usuario.id} ({email}) - Rol: {usuario.rol}")

        return jsonify({
            "success": True,
            "message": f"Bienvenido {usuario.nombre}",
            "msg": f"Bienvenido {usuario.nombre}",  # Compatibilidad
            "usuario": usuario.to_dict(),
            "access_token": access_token
        }), 200

    except Exception as e:
        print(f"❌ Error en login: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            "success": False,
            "msg": "Error interno del servidor"
        }), 500


# ============================================================
# 🔹 OBTENER PERFIL DEL USUARIO AUTENTICADO
# ============================================================

@auth_bp.route('/perfil', methods=['GET'])
@jwt_required()
def perfil():
    """
    Obtener información completa del perfil del usuario autenticado.
    Requiere token JWT en el header Authorization.
    """
    try:
        # Obtener ID desde JWT
        identidad = get_jwt_identity()
        usuario_id = int(identidad)
        
        usuario = Usuario.query.get(usuario_id)

        if not usuario:
            return jsonify({
                'success': False,
                'msg': 'Usuario no encontrado'
            }), 404

        return jsonify({
            'success': True,
            'usuario': usuario.to_dict()
        }), 200

    except Exception as e:
        print(f"❌ Error en perfil: {str(e)}")
        return jsonify({
            'success': False,
            'msg': 'Error al obtener perfil'
        }), 500


# ============================================================
# 🔹 OBTENER DATOS BÁSICOS DEL USUARIO (/me)
# ============================================================

@auth_bp.route('/me', methods=['GET'])
@jwt_required()
def get_current_user():
    """
    Endpoint simplificado para obtener datos básicos del usuario autenticado.
    Usado por el frontend para verificar sesión y mostrar info en navbar.
    """
    try:
        user_id = get_current_user_id()
        usuario = Usuario.query.get(user_id)
        
        if not usuario:
            return jsonify({
                "success": False,
                "msg": "Usuario no encontrado"
            }), 404
        
        return jsonify({
            "success": True,
            "id": usuario.id,
            "user_id": usuario.id,  # Compatibilidad
            "email": usuario.email,
            "nombre": usuario.nombre,
            "rol": usuario.rol,
            "tipo_suscripcion": usuario.tipo_suscripcion,
            "suscripcion_activa": usuario.tiene_suscripcion_activa()
        }), 200
        
    except Exception as e:
        print(f"❌ Error en /me: {str(e)}")
        return jsonify({
            "success": False,
            "msg": f"Error al obtener usuario: {str(e)}"
        }), 500


# ============================================================
# 🔹 CERRAR SESIÓN
# ============================================================

@auth_bp.route('/logout', methods=['POST'])
def logout():
    """
    Cerrar sesión del usuario.
    Limpia la sesión de Flask (el token JWT no se puede invalidar directamente).
    """
    try:
        # Obtener info del usuario antes de limpiar la sesión
        usuario_info = session.get('usuario', {})
        usuario_id = usuario_info.get('id', 'desconocido')
        
        # Limpiar sesión
        session.clear()
        
        print(f"✅ Logout exitoso - Usuario: {usuario_id}")
        
        return jsonify({
            "success": True,
            "msg": "Sesión cerrada correctamente"
        }), 200
        
    except Exception as e:
        print(f"❌ Error en logout: {str(e)}")
        return jsonify({
            "success": False,
            "msg": "Error al cerrar sesión"
        }), 500


# ============================================================
# 🔹 VERIFICAR SESIÓN ACTIVA
# ============================================================

@auth_bp.route('/check-session', methods=['GET'])
def check_session():
    """
    Verificar si existe una sesión activa de Flask.
    Útil para el frontend para decidir si mostrar login o dashboard.
    """
    usuario_session = session.get('usuario')
    
    if usuario_session:
        return jsonify({
            "success": True,
            "authenticated": True,
            "usuario": usuario_session
        }), 200
    else:
        return jsonify({
            "success": False,
            "authenticated": False,
            "msg": "No hay sesión activa"
        }), 401


# ============================================================
# 🔹 REFRESCAR TOKEN JWT
# ============================================================

@auth_bp.route('/refresh-token', methods=['POST'])
@jwt_required()
def refresh_token():
    """
    Generar un nuevo token JWT para el usuario autenticado.
    Útil cuando el token está por expirar.
    """
    try:
        user_id = get_current_user_id()
        usuario = Usuario.query.get(user_id)
        
        if not usuario:
            return jsonify({
                "success": False,
                "msg": "Usuario no encontrado"
            }), 404
        
        # Generar nuevo token
        new_token = create_jwt_token(usuario)
        
        return jsonify({
            "success": True,
            "access_token": new_token,
            "msg": "Token renovado exitosamente"
        }), 200
        
    except Exception as e:
        print(f"❌ Error en refresh-token: {str(e)}")
        return jsonify({
            "success": False,
            "msg": "Error al renovar token"
        }), 500


# ============================================================
# 🔹 CAMBIAR CONTRASEÑA
# ============================================================

@auth_bp.route('/change-password', methods=['POST'])
@jwt_required()
def change_password():
    """
    Cambiar la contraseña del usuario autenticado.
    
    Body JSON:
    {
        "current_password": "antigua123",
        "new_password": "nueva456"
    }
    """
    try:
        user_id = get_current_user_id()
        usuario = Usuario.query.get(user_id)
        
        if not usuario:
            return jsonify({
                "success": False,
                "msg": "Usuario no encontrado"
            }), 404
        
        data = request.get_json()
        current_password = data.get('current_password')
        new_password = data.get('new_password')
        
        # Validar campos
        if not current_password or not new_password:
            return jsonify({
                "success": False,
                "msg": "Contraseña actual y nueva son requeridas"
            }), 400
        
        # Verificar contraseña actual
        if not usuario.check_password(current_password):
            return jsonify({
                "success": False,
                "msg": "Contraseña actual incorrecta"
            }), 401
        
        # Validar nueva contraseña
        valido, mensaje = validar_password(new_password)
        if not valido:
            return jsonify({
                "success": False,
                "msg": mensaje
            }), 400
        
        # Cambiar contraseña
        usuario.set_password(new_password)
        db.session.commit()
        
        print(f"✅ Contraseña cambiada - Usuario: {user_id}")
        
        return jsonify({
            "success": True,
            "msg": "Contraseña actualizada exitosamente"
        }), 200
        
    except Exception as e:
        db.session.rollback()
        print(f"❌ Error en change-password: {str(e)}")
        return jsonify({
            "success": False,
            "msg": "Error al cambiar contraseña"
        }), 500


# ============================================================
# 🔹 MANEJO DE ERRORES DEL BLUEPRINT
# ============================================================

@auth_bp.errorhandler(400)
def bad_request(error):
    return jsonify({"success": False, "msg": "Petición inválida"}), 400

@auth_bp.errorhandler(401)
def unauthorized(error):
    return jsonify({"success": False, "msg": "No autorizado"}), 401

@auth_bp.errorhandler(500)
def internal_error(error):
    return jsonify({"success": False, "msg": "Error interno del servidor"}), 500

# Función para verificar token sin requerirlo
def get_current_user_optional():
    try:
        verify_jwt_in_request(optional=True)
        user_id = get_jwt_identity()
        if user_id:
            from api.models import Usuario
            return Usuario.query.get(int(user_id))
    except:
        pass
    return None

# Decorador para rutas públicas con token opcional
def jwt_optional(f):
    def wrapper(*args, **kwargs):
        try:
            verify_jwt_in_request(optional=True)
        except:
            pass
        return f(*args, **kwargs)
    wrapper.__name__ = f.__name__
    return wrapper
