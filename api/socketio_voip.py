"""
Manejadores de SocketIO para VoIP
"""

from flask_socketio import emit
from flask import request
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

connected_users = {}

def init_socketio_handlers(socketio):
    """Inicializa los manejadores de SocketIO"""
    
    @socketio.on('connect')
    def handle_connect():
        user_id = request.sid
        connected_users[user_id] = {
            'sid': user_id,
            'connected_at': datetime.now().isoformat()
        }
        logger.info(f"Cliente VoIP conectado: {user_id}")
        emit('connection_response', {'status': 'connected'})

    @socketio.on('disconnect')
    def handle_disconnect():
        user_id = request.sid
        if user_id in connected_users:
            del connected_users[user_id]
        logger.info(f"Cliente VoIP desconectado: {user_id}")

    @socketio.on('get_users')
    def handle_get_users():
        users = list(connected_users.keys())
        logger.info(f"Usuarios online: {len(users)}")
        emit('users_list', {'users': users})

    @socketio.on_error()
    def error_handler(e):
        logger.error(f"Error en SocketIO: {e}")
        emit('error', {'error': str(e)})

    logger.info("Manejadores SocketIO listos")
