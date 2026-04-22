
from datetime import datetime
from api import db

# ========================================
# MODELOS CRM
# ========================================

class Lead(db.Model):
    """Prospectos interesados en cursos"""
    __tablename__ = 'leads'
    
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), index=True)
    telefono = db.Column(db.String(20))
    whatsapp = db.Column(db.String(20))
    
    # Información de origen
    origen = db.Column(db.String(50), default='web')  # web, whatsapp, llamada, referido, bot
    utm_source = db.Column(db.String(100))
    utm_campaign = db.Column(db.String(100))
    pagina_origen = db.Column(db.String(200))  # URL de donde llegó
    
    # Estado del lead
    estado = db.Column(db.String(20), default='nuevo')  # nuevo, contactado, interesado, convertido, perdido
    lead_score = db.Column(db.Integer, default=0)  # 0-100
    temperatura = db.Column(db.String(10), default='frio')  # frio, tibio, caliente
    
    # Intereses
    curso_interes_id = db.Column(db.Integer, db.ForeignKey('curso.id'))
    modalidad_interes = db.Column(db.String(50))  # basica, continuada, homologable
    presupuesto_estimado = db.Column(db.Float)
    
    # Asignación y seguimiento
    asignado_a = db.Column(db.Integer, db.ForeignKey('usuario.id'))
    prioridad = db.Column(db.String(10), default='media')  # baja, media, alta
    
    # Notas y contexto
    notas = db.Column(db.Text)
    preferencia_contacto = db.Column(db.String(20))  # llamada, whatsapp, email
    mejor_horario = db.Column(db.String(50))
    
    # Timestamps
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    fecha_ultimo_contacto = db.Column(db.DateTime)
    fecha_proxima_accion = db.Column(db.DateTime)
    fecha_conversion = db.Column(db.DateTime)
    
    # Conversión
    usuario_convertido_id = db.Column(db.Integer, db.ForeignKey('usuario.id'))
    
    # Relaciones
    actividades = db.relationship('ActividadCRM', backref='lead', lazy=True, cascade='all, delete-orphan')
    conversaciones_bot = db.relationship('ConversacionBot', backref='lead', lazy=True)
    curso_interes = db.relationship('Curso', foreign_keys=[curso_interes_id], backref='leads_interesados')
    
    def calcular_score(self):
        """Calcular lead score automáticamente"""
        score = 0
        
        # Datos completos (+30)
        if self.email: score += 10
        if self.telefono: score += 10
        if self.whatsapp: score += 10
        
        # Origen (+20)
        if self.origen == 'referido': score += 20
        elif self.origen == 'llamada': score += 15
        elif self.origen == 'whatsapp': score += 10
        
        # Interacciones (+30)
        total_actividades = len(self.actividades)
        if total_actividades > 0: score += min(total_actividades * 5, 30)
        
        # Interés en curso específico (+10)
        if self.curso_interes_id: score += 10
        
        # Presupuesto definido (+10)
        if self.presupuesto_estimado: score += 10
        
        self.lead_score = min(score, 100)
        
        # Actualizar temperatura
        if self.lead_score >= 70:
            self.temperatura = 'caliente'
        elif self.lead_score >= 40:
            self.temperatura = 'tibio'
        else:
            self.temperatura = 'frio'
    
    def to_dict(self):
        return {
            'id': self.id,
            'nombre': self.nombre,
            'email': self.email,
            'telefono': self.telefono,
            'whatsapp': self.whatsapp,
            'origen': self.origen,
            'estado': self.estado,
            'lead_score': self.lead_score,
            'temperatura': self.temperatura,
            'curso_interes': self.curso_interes.to_dict() if self.curso_interes else None,
            'modalidad_interes': self.modalidad_interes,
            'prioridad': self.prioridad,
            'fecha_creacion': self.fecha_creacion.isoformat() if self.fecha_creacion else None,
            'fecha_ultimo_contacto': self.fecha_ultimo_contacto.isoformat() if self.fecha_ultimo_contacto else None,
            'fecha_proxima_accion': self.fecha_proxima_accion.isoformat() if self.fecha_proxima_accion else None,
            'total_actividades': len(self.actividades) if self.actividades else 0
        }


class ActividadCRM(db.Model):
    """Registro de todas las interacciones con leads/clientes"""
    __tablename__ = 'actividades_crm'
    
    id = db.Column(db.Integer, primary_key=True)
    tipo = db.Column(db.String(20), nullable=False)  # llamada, email, whatsapp, reunion, tarea, nota, bot
    subtipo = db.Column(db.String(50))  # entrante, saliente, perdida, automatico
    
    # Relaciones
    lead_id = db.Column(db.Integer, db.ForeignKey('leads.id'))
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuario.id'))  # Cliente/Estudiante
    
    # Contenido
    asunto = db.Column(db.String(200))
    descripcion = db.Column(db.Text)
    resultado = db.Column(db.String(50))  # exitoso, sin_respuesta, reagendar, interesado, no_interesado
    
    # Datos específicos
    duracion_minutos = db.Column(db.Integer)  # Para llamadas
    llamada_id = db.Column(db.Integer, db.ForeignKey('voip_calls.id'))  # Integración VoIP
    
    # Estado (para tareas)
    estado = db.Column(db.String(20), default='completada')  # pendiente, completada, cancelada
    fecha_vencimiento = db.Column(db.DateTime)
    
    # Timestamps
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    creado_por_id = db.Column(db.Integer, db.ForeignKey('usuario.id'))
    
    # Relaciones
    llamada_voip = db.relationship('VoIPCall', foreign_keys=[llamada_id], backref='actividad_crm')
    creado_por = db.relationship('Usuario', foreign_keys=[creado_por_id], backref='actividades_creadas')
    
    def to_dict(self):
        return {
            'id': self.id,
            'tipo': self.tipo,
            'subtipo': self.subtipo,
            'asunto': self.asunto,
            'descripcion': self.descripcion,
            'resultado': self.resultado,
            'estado': self.estado,
            'duracion_minutos': self.duracion_minutos,
            'fecha_creacion': self.fecha_creacion.isoformat() if self.fecha_creacion else None,
            'fecha_vencimiento': self.fecha_vencimiento.isoformat() if self.fecha_vencimiento else None,
            'creado_por': self.creado_por.nombre if self.creado_por else None
        }


class Pipeline(db.Model):
    """Estados del embudo de ventas"""
    __tablename__ = 'pipeline_estados'
    
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    descripcion = db.Column(db.Text)
    orden = db.Column(db.Integer, default=0)
    color = db.Column(db.String(7), default='#3498db')  # Hex color
    es_final = db.Column(db.Boolean, default=False)
    tipo_final = db.Column(db.String(20))  # ganado, perdido
    activo = db.Column(db.Boolean, default=True)
    
    # Relaciones
    oportunidades = db.relationship('Oportunidad', backref='estado_pipeline', lazy=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'nombre': self.nombre,
            'descripcion': self.descripcion,
            'orden': self.orden,
            'color': self.color,
            'es_final': self.es_final,
            'tipo_final': self.tipo_final,
            'total_oportunidades': len(self.oportunidades) if self.oportunidades else 0
        }


class Oportunidad(db.Model):
    """Oportunidades de venta/inscripción"""
    __tablename__ = 'oportunidades'
    
    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(200), nullable=False)
    
    # Relaciones
    lead_id = db.Column(db.Integer, db.ForeignKey('leads.id'))
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuario.id'))
    curso_id = db.Column(db.Integer, db.ForeignKey('curso.id'))
    pipeline_estado_id = db.Column(db.Integer, db.ForeignKey('pipeline_estados.id'))
    
    # Valor
    valor_estimado = db.Column(db.Float, default=0.0)
    probabilidad = db.Column(db.Integer, default=50)  # 0-100%
    tipo_suscripcion = db.Column(db.String(50))  # basica, continuada, homologable
    periodo = db.Column(db.String(20))  # mensual, semestral, anual
    
    # Fechas
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    fecha_cierre_estimada = db.Column(db.DateTime)
    fecha_cierre_real = db.Column(db.DateTime)
    
    # Seguimiento
    asignado_a = db.Column(db.Integer, db.ForeignKey('usuario.id'))
    notas = db.Column(db.Text)
    motivo_perdida = db.Column(db.String(200))
    
    # Relaciones
    lead = db.relationship('Lead', backref='oportunidades')
    curso = db.relationship('Curso', backref='oportunidades')
    usuario_asignado = db.relationship('Usuario', foreign_keys=[asignado_a], backref='oportunidades_asignadas')
    
    def to_dict(self):
        return {
            'id': self.id,
            'titulo': self.titulo,
            'lead': self.lead.to_dict() if self.lead else None,
            'curso': self.curso.to_dict() if self.curso else None,
            'estado': self.estado_pipeline.nombre if self.estado_pipeline else None,
            'valor_estimado': self.valor_estimado,
            'probabilidad': self.probabilidad,
            'tipo_suscripcion': self.tipo_suscripcion,
            'fecha_creacion': self.fecha_creacion.isoformat() if self.fecha_creacion else None,
            'fecha_cierre_estimada': self.fecha_cierre_estimada.isoformat() if self.fecha_cierre_estimada else None,
            'asignado_a': self.usuario_asignado.nombre if self.usuario_asignado else None
        }


# ========================================
# MODELOS BOT
# ========================================

class ConversacionBot(db.Model):
    """Historial de conversaciones del bot"""
    __tablename__ = 'conversaciones_bot'
    
    id = db.Column(db.Integer, primary_key=True)
    
    # Identificación
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuario.id'))
    lead_id = db.Column(db.Integer, db.ForeignKey('leads.id'))
    session_id = db.Column(db.String(100), index=True)
    
    # Canal
    canal = db.Column(db.String(20))  # whatsapp, web, telegram, voz
    telefono = db.Column(db.String(20))
    whatsapp_id = db.Column(db.String(50))  # ID de WhatsApp
    
    # Contenido
    mensaje_usuario = db.Column(db.Text)
    respuesta_bot = db.Column(db.Text)
    intent = db.Column(db.String(50))  # consulta_curso, inscripcion, precio, horario, etc
    confianza = db.Column(db.Float)  # 0-1 confianza del NLP
    
    # Contexto
    contexto = db.Column(db.JSON)  # Estado de la conversación
    
    # Metadata
    requiere_humano = db.Column(db.Boolean, default=False)
    transferido_a = db.Column(db.Integer, db.ForeignKey('usuario.id'))
    satisfaccion = db.Column(db.Integer)  # 1-5
    resuelto = db.Column(db.Boolean, default=False)
    
    # Timestamps
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relaciones
    usuario = db.relationship('Usuario', foreign_keys=[usuario_id], backref='conversaciones_bot')
    agente = db.relationship('Usuario', foreign_keys=[transferido_a], backref='conversaciones_atendidas')
    
    def to_dict(self):
        return {
            'id': self.id,
            'canal': self.canal,
            'mensaje_usuario': self.mensaje_usuario,
            'respuesta_bot': self.respuesta_bot,
            'intent': self.intent,
            'requiere_humano': self.requiere_humano,
            'fecha_creacion': self.fecha_creacion.isoformat() if self.fecha_creacion else None
        }


class IntentBot(db.Model):
    """Intenciones y respuestas del bot"""
    __tablename__ = 'intents_bot'
    
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(50), unique=True, nullable=False)
    descripcion = db.Column(db.Text)
    
    # Patrones de entrada (para entrenamiento)
    patrones = db.Column(db.JSON)  # Lista de frases ejemplo
    
    # Respuestas
    respuestas = db.Column(db.JSON)  # Lista de posibles respuestas
    
    # Acciones
    requiere_datos = db.Column(db.JSON)  # Qué datos necesita capturar
    accion = db.Column(db.String(50))  # mostrar_cursos, crear_lead, inscribir, etc
    
    # Configuración
    activo = db.Column(db.Boolean, default=True)
    prioridad = db.Column(db.Integer, default=0)
    
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    fecha_actualizacion = db.Column(db.DateTime, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'nombre': self.nombre,
            'descripcion': self.descripcion,
            'patrones': self.patrones,
            'respuestas': self.respuestas,
            'activo': self.activo
        }


class ConfiguracionBot(db.Model):
    """Configuración general del bot"""
    __tablename__ = 'configuracion_bot'
    
    id = db.Column(db.Integer, primary_key=True)
    clave = db.Column(db.String(50), unique=True, nullable=False)
    valor = db.Column(db.Text)
    tipo = db.Column(db.String(20), default='texto')  # texto, json, boolean, numero
    descripcion = db.Column(db.String(200))
    categoria = db.Column(db.String(50))  # general, whatsapp, web, respuestas
    activo = db.Column(db.Boolean, default=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'clave': self.clave,
            'valor': self.valor,
            'tipo': self.tipo,
            'descripcion': self.descripcion
        }


class WhatsAppMensaje(db.Model):
    """Log de mensajes de WhatsApp"""
    __tablename__ = 'whatsapp_mensajes'
    
    id = db.Column(db.Integer, primary_key=True)
    message_sid = db.Column(db.String(100), unique=True)
    
    # Identificación
    from_number = db.Column(db.String(20), index=True)
    to_number = db.Column(db.String(20))
    
    # Contenido
    body = db.Column(db.Text)
    media_url = db.Column(db.String(500))  # URL de imagen/video/audio
    media_type = db.Column(db.String(50))
    
    # Estado
    status = db.Column(db.String(20))  # sent, delivered, read, failed
    direction = db.Column(db.String(10))  # inbound, outbound
    
    # Relaciones
    lead_id = db.Column(db.Integer, db.ForeignKey('leads.id'))
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuario.id'))
    conversacion_id = db.Column(db.Integer, db.ForeignKey('conversaciones_bot.id'))
    
    # Timestamps
    fecha_envio = db.Column(db.DateTime, default=datetime.utcnow)
    fecha_entrega = db.Column(db.DateTime)
    
    # Relaciones
    lead = db.relationship('Lead', backref='mensajes_whatsapp')
    usuario = db.relationship('Usuario', backref='mensajes_whatsapp')
    
    def to_dict(self):
        return {
            'id': self.id,
            'from_number': self.from_number,
            'body': self.body,
            'status': self.status,
            'direction': self.direction,
            'fecha_envio': self.fecha_envio.isoformat() if self.fecha_envio else None
        }