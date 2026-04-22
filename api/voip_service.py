from flask import current_app
import secrets

class VoIPService:
    """Servicio VoIP básico sin Twilio - Solo WebRTC P2P"""
    
    def __init__(self):
        self.enabled = False
        print("⚠️ VoIP Service: Modo WebRTC P2P (sin Twilio)")
    
    def generate_access_token(self, identity):
        """Generar token simple para WebRTC P2P"""
        return f"webrtc_token_{identity}_{secrets.token_urlsafe(16)}"
    
    def make_call(self, from_number, to_number, callback_url):
        """Simular llamada (sin Twilio)"""
        raise Exception("Llamadas externas requieren Twilio. Use llamadas P2P.")
    
    def get_call_details(self, call_sid):
        """Obtener detalles de llamada"""
        return {
            'sid': call_sid,
            'status': 'webrtc_only',
            'message': 'Solo llamadas P2P disponibles'
        }
    
    def end_call(self, call_sid):
        """Finalizar llamada"""
        pass
    
    def get_recordings(self, call_sid):
        """Obtener grabaciones"""
        return []

class WebRTCService:
    """Servicio para señalización WebRTC P2P"""
    
    @staticmethod
    def get_ice_servers():
        """Obtener configuración de servidores ICE (STUN/TURN)"""
        ice_servers = [
            {'urls': 'stun:stun.l.google.com:19302'},
            {'urls': 'stun:stun1.l.google.com:19302'},
            {'urls': 'stun:stun2.l.google.com:19302'}
        ]
        
        turn_server = current_app.config.get('TURN_SERVER')
        if turn_server:
            ice_servers.append({
                'urls': turn_server,
                'username': current_app.config.get('TURN_USERNAME'),
                'credential': current_app.config.get('TURN_PASSWORD')
            })
        
        return ice_servers
    
    @staticmethod
    def generate_room_id():
        """Generar ID único para sala de llamada"""
        return secrets.token_urlsafe(16)
