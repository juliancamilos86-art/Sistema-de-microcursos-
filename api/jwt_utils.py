"""
Utilidades para manejo de JWT
"""
from flask_jwt_extended import create_access_token as jwt_create_access_token
from flask_jwt_extended import get_jwt_identity, get_jwt
from functools import wraps
from flask import jsonify

def create_token(usuario):
    """
    Crear token JWT correctamente
    Args:
        usuario: Objeto Usuario de la base de datos
    Returns:
        str: Token JWT
    """
    access_token = jwt_create_access_token(
        identity=str(usuario.id),
        additional_claims={
            'rol': usuario.rol,
            'nombre': usuario.nombre,
            'email': usuario.email
        }
    )
    return access_token

def get_current_user_id():
    """
    Obtener el ID del usuario actual desde el JWT
    Returns:
        int: ID del usuario
    """
    identity = get_jwt_identity()
    return int(identity)

def get_current_user_claims():
    """
    Obtener los claims del usuario actual
    Returns:
        dict: Claims del usuario (rol, nombre, email)
    """
    claims = get_jwt()
    return {
        'id': get_current_user_id(),
        'rol': claims.get('rol'),
        'nombre': claims.get('nombre'),
        'email': claims.get('email', '')
    }

def admin_required():
    """
    Decorador para requerir rol de administrador
    """
    def wrapper(fn):
        @wraps(fn)
        def decorator(*args, **kwargs):
            from flask_jwt_extended import verify_jwt_in_request
            verify_jwt_in_request()
            user_claims = get_current_user_claims()
            
            if user_claims.get('rol') != 'admin':
                return jsonify({
                    'msg': 'Acceso denegado. Se requieren permisos de administrador.'
                }), 403
            return fn(*args, **kwargs)
        return decorator
    return wrapper

def jwt_required_with_user():
    """
    Decorador que inyecta el usuario actual en la función
    """
    def wrapper(fn):
        @wraps(fn)
        def decorator(*args, **kwargs):
            from flask_jwt_extended import verify_jwt_in_request
            verify_jwt_in_request()
            user_id = get_current_user_id()
            kwargs['current_user_id'] = user_id
            return fn(*args, **kwargs)
        return decorator
    return wrapper
