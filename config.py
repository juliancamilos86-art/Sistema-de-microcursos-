import os
from datetime import timedelta

class Config:
    """Configuración de la aplicación Flask"""
    
    # Clave secreta para sesiones y JWT
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'clave-super-secreta-cambiar-en-produccion'
    
    # Configuración de Base de Datos SQLite
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'mysql+pymysql://root:1234@db:3306/microcursos_uniagraria'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Configuración JWT
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY') or 'jwt-secret-key-cambiar'
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=24)
    JWT_TOKEN_LOCATION = ['headers']
    JWT_HEADER_NAME = 'Authorization'
    JWT_HEADER_TYPE = 'Bearer'
    
    # CORS
    CORS_HEADERS = 'Content-Type'
    
    # Configuración VoIP - Twilio
    TWILIO_ACCOUNT_SID = os.environ.get('TWILIO_ACCOUNT_SID')
    TWILIO_AUTH_TOKEN = os.environ.get('TWILIO_AUTH_TOKEN')
    TWILIO_PHONE_NUMBER = os.environ.get('TWILIO_PHONE_NUMBER')
    TWILIO_TWIML_APP_SID = os.environ.get('TWILIO_TWIML_APP_SID')
    
    # Configuración WebRTC/STUN/TURN
    STUN_SERVER = os.environ.get('STUN_SERVER') or 'stun:stun.l.google.com:19302'
    TURN_SERVER = os.environ.get('TURN_SERVER')
    TURN_USERNAME = os.environ.get('TURN_USERNAME')
    TURN_PASSWORD = os.environ.get('TURN_PASSWORD')
    
    # Configuración SocketIO
    SOCKETIO_MESSAGE_QUEUE = os.environ.get('SOCKETIO_MESSAGE_QUEUE')
    SOCKETIO_CORS_ALLOWED_ORIGINS = "*"
