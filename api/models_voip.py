from datetime import datetime
from api import db

class VoIPCall(db.Model):
    """Modelo para registro de llamadas VoIP"""
    __tablename__ = 'voip_calls'
    
    id = db.Column(db.Integer, primary_key=True)
    call_sid = db.Column(db.String(100), unique=True)
    from_number = db.Column(db.String(20))
    to_number = db.Column(db.String(20))
    direction = db.Column(db.String(20))
    status = db.Column(db.String(20))
    start_time = db.Column(db.DateTime, default=datetime.utcnow)
    answer_time = db.Column(db.DateTime, nullable=True)
    end_time = db.Column(db.DateTime, nullable=True)
    duration = db.Column(db.Integer, default=0)
    user_id = db.Column(db.Integer, db.ForeignKey('usuario.id'), nullable=True)
    client_name = db.Column(db.String(200))
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'call_sid': self.call_sid,
            'from_number': self.from_number,
            'to_number': self.to_number,
            'direction': self.direction,
            'status': self.status,
            'start_time': self.start_time.isoformat() if self.start_time else None,
            'duration': self.duration,
            'user_id': self.user_id,
            'client_name': self.client_name,
            'notes': self.notes
        }

class VoIPDevice(db.Model):
    """Modelo para dispositivos VoIP registrados"""
    __tablename__ = 'voip_devices'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('usuario.id'))
    device_name = db.Column(db.String(100))
    device_token = db.Column(db.String(200), unique=True)
    is_online = db.Column(db.Boolean, default=False)
    last_seen = db.Column(db.DateTime, default=datetime.utcnow)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'device_name': self.device_name,
            'is_online': self.is_online,
            'last_seen': self.last_seen.isoformat() if self.last_seen else None
        }

class VoIPConfiguration(db.Model):
    """Configuración VoIP por usuario"""
    __tablename__ = 'voip_configurations'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('usuario.id'), unique=True)
    record_calls = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'record_calls': self.record_calls
        }
