import re

def validar_email(email):
    """Valida formato básico de correo electrónico"""
    patron = r'^[^\s@]+@[^\s@]+\.[^\s@]+$'
    return re.match(patron, email) is not None

def validar_password(password):
    """
    Valida contraseña mínima.
    Devuelve (True, '') si es válida, o (False, mensaje) si no lo es.
    """
    if len(password) < 6:
        return False, 'La contraseña debe tener al menos 6 caracteres'
    # Puedes agregar más reglas aquí (números, mayúsculas, símbolos...)
    return True, ''
from functools import wraps
from flask_jwt_extended import get_jwt_identity, jwt_required
from flask import jsonify

def admin_required():
    """Decorador para proteger rutas solo para administradores"""
    def decorator(fn):
        @wraps(fn)
        @jwt_required()
        def wrapper(*args, **kwargs):
            identidad = get_jwt_identity()
            if identidad.get('rol') != 'admin':
                return jsonify({"msg": "Acceso denegado, solo administradores"}), 403
            return fn(*args, **kwargs)
        return wrapper
    return decorator
