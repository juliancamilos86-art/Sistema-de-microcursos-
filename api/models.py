from . import db
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from flask_login import UserMixin
# ======================
# MODELO USUARIO (Actualizado)
# ======================
class Usuario(db.Model, UserMixin):
    __tablename__ = 'usuario'
    
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password = db.Column(db.String(200), nullable=False)
    rol = db.Column(db.String(20), default="user")
    tipo_suscripcion = db.Column(db.String(50), default=None)
    fecha_suscripcion = db.Column(db.DateTime, default=None)
    fecha_expiracion = db.Column(db.DateTime, default=None)
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    activo = db.Column(db.Boolean, default=True)
    
    # Relaciones existentes
    inscripciones = db.relationship('Inscripcion', back_populates='usuario', lazy=True, cascade="all, delete-orphan")
    pagos = db.relationship('Pago', back_populates='usuario', lazy=True, cascade="all, delete-orphan")
    certificados = db.relationship('Certificado', back_populates='usuario', lazy=True, cascade="all, delete-orphan")
    ordenes_pago = db.relationship('OrdenPago', back_populates='usuario', lazy=True, cascade="all, delete-orphan")
    entregas = db.relationship('Entrega', back_populates='usuario', lazy=True, cascade="all, delete-orphan")
    progresos_modulo = db.relationship('ProgresoModulo', back_populates='usuario', lazy=True, cascade="all, delete-orphan")
    intentos_quiz = db.relationship('IntentoQuiz', back_populates='usuario', lazy=True, cascade="all, delete-orphan")
    calificaciones_curso = db.relationship('CalificacionCurso', back_populates='usuario', lazy=True, cascade="all, delete-orphan")
    emisora_preguntas = db.relationship('EmisoraPregunta', back_populates='usuario', lazy=True, cascade="all, delete-orphan")
    emisora_participaciones = db.relationship('EmisoraParticipante', back_populates='usuario', lazy=True, cascade="all, delete-orphan")
    
    # NUEVAS RELACIONES: Sistema de avatar cuántico
    perfil = db.relationship('PerfilUsuario', back_populates='usuario', uselist=False, lazy=True, cascade="all, delete-orphan")
    componentes_desbloqueados = db.relationship('UsuarioComponentes', back_populates='usuario', lazy=True, cascade="all, delete-orphan")
    evolucion_avatar = db.relationship('EvolucionAvatarNeural', back_populates='usuario', uselist=False, lazy=True, cascade="all, delete-orphan")
    patrones_aprendizaje = db.relationship('PatronesAprendizajeAvatar', back_populates='usuario', uselist=False, lazy=True, cascade="all, delete-orphan")
    
    def set_password(self, password):
        self.password = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password, password)
    
    def tiene_suscripcion_activa(self):
        if not self.fecha_expiracion:
            return False
        return datetime.utcnow() < self.fecha_expiracion
    
    def to_dict(self):
        return {
            'id': self.id,
            'nombre': self.nombre,
            'email': self.email,
            'rol': self.rol,
            'tipo_suscripcion': self.tipo_suscripcion,
            'suscripcion_activa': self.tiene_suscripcion_activa(),
            'fecha_expiracion': self.fecha_expiracion.isoformat() if self.fecha_expiracion else None,
            'fecha_creacion': self.fecha_creacion.isoformat() if self.fecha_creacion else None,
            'activo': self.activo
        }

   
    def to_dict_completo(self):
        datos = self.to_dict()
        if self.perfil:
            datos['perfil'] = self.perfil.to_dict()
        if self.evolucion_avatar:
            datos['evolucion_avatar'] = self.evolucion_avatar.to_dict()
        return datos

# ======================
# MODELO PERFIL USUARIO
# ======================
class PerfilUsuario(db.Model):
    __tablename__ = 'perfil_usuario'
    
    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuario.id'), unique=True, nullable=False)
    
    # Datos personales
    telefono = db.Column(db.String(20))
    fecha_nacimiento = db.Column(db.Date)
    ubicacion = db.Column(db.String(150))
    biografia = db.Column(db.Text)
    
    # Avatar personalizado
    avatar_url = db.Column(db.String(500))
    avatar_data = db.Column(db.JSON, default=lambda: {
        'version': 'ultra-unico-full-v1',
        'tipo': 'personalizado',
        'componentes': {
            'base': 'humanoide-1',
            'piel': 'tono-1',
            'ojos': 'estandar-azul',
            'cabello': 'corto-negro',
            'ropa': 'casual-azul',
            'accesorios': [],
            'fondo': 'gradiente-simple'
        },
        'hash_unico': None,
        'fecha_creacion': None
    })
    
    # Preferencias
    intereses = db.Column(db.JSON, default=list)
    tema_preferido = db.Column(db.String(50), default='light')
    idioma = db.Column(db.String(10), default='es')
    
    # Auditoría
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    ultima_actualizacion = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relaciones
    usuario = db.relationship('Usuario', back_populates='perfil')
    historial = db.relationship('HistorialPerfil', back_populates='perfil', lazy=True, cascade="all, delete-orphan")
    
    def to_dict(self):
        return {
            'id': self.id,
            'telefono': self.telefono,
            'fecha_nacimiento': self.fecha_nacimiento.isoformat() if self.fecha_nacimiento else None,
            'ubicacion': self.ubicacion,
            'biografia': self.biografia,
            'avatar_url': self.avatar_url,
            'avatar_data': self.avatar_data,
            'intereses': self.intereses,
            'tema_preferido': self.tema_preferido,
            'idioma': self.idioma,
            'fecha_creacion': self.fecha_creacion.isoformat(),
            'ultima_actualizacion': self.ultima_actualizacion.isoformat()
        }

# ======================
# MODELO HISTORIAL PERFIL
# ======================
class HistorialPerfil(db.Model):
    __tablename__ = 'historial_perfil'
    
    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuario.id'), nullable=False)
    perfil_id = db.Column(db.Integer, db.ForeignKey('perfil_usuario.id'), nullable=False)
    
    # Información del cambio
    campo_modificado = db.Column(db.String(50))
    valor_anterior = db.Column(db.Text)
    valor_nuevo = db.Column(db.Text)
    
    # Metadatos
    ip_address = db.Column(db.String(45))
    user_agent = db.Column(db.Text)
    
    # Auditoría
    fecha_cambio = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relaciones
    usuario = db.relationship('Usuario')
    perfil = db.relationship('PerfilUsuario', back_populates='historial')
    
    def to_dict(self):
        return {
            'id': self.id,
            'usuario_id': self.usuario_id,
            'campo_modificado': self.campo_modificado,
            'valor_anterior': self.valor_anterior,
            'valor_nuevo': self.valor_nuevo,
            'fecha_cambio': self.fecha_cambio.isoformat(),
            'ip_address': self.ip_address
        }

# ======================
# MODELO COMPONENTES AVATAR
# ======================
class ComponenteAvatar(db.Model):
    __tablename__ = 'componentes_avatar'
    
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    categoria = db.Column(db.String(50), nullable=False)
    tipo = db.Column(db.String(50), nullable=False)
    descripcion = db.Column(db.Text)
    
    # Datos del componente
    url_imagen = db.Column(db.String(500))
    datos_svg = db.Column(db.Text)
    color_default = db.Column(db.String(20))
    coleccion = db.Column(db.String(50))
    
    # Disponibilidad y precio
    disponible = db.Column(db.Boolean, default=True)
    premium = db.Column(db.Boolean, default=False)
    precio_puntos = db.Column(db.Integer, default=0)
    rareza = db.Column(db.String(20), default='comun')
    
    # Auditoría
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relaciones
    usuarios_desbloqueados = db.relationship('UsuarioComponentes', back_populates='componente', lazy=True, cascade="all, delete-orphan")
    
    def to_dict(self):
        return {
            'id': self.id,
            'nombre': self.nombre,
            'categoria': self.categoria,
            'tipo': self.tipo,
            'descripcion': self.descripcion,
            'url_imagen': self.url_imagen,
            'color_default': self.color_default,
            'premium': self.premium,
            'precio_puntos': self.precio_puntos,
            'coleccion': self.coleccion,
            'rareza': self.rareza,
            'disponible': self.disponible
        }

# ======================
# MODELO USUARIO COMPONENTES
# ======================
class UsuarioComponentes(db.Model):
    __tablename__ = 'usuario_componentes'
    
    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuario.id'), nullable=False)
    componente_id = db.Column(db.Integer, db.ForeignKey('componentes_avatar.id'), nullable=False)
    
    # Metadatos
    fecha_desbloqueo = db.Column(db.DateTime, default=datetime.utcnow)
    metodo_desbloqueo = db.Column(db.String(50))
    puntos_usados = db.Column(db.Integer, default=0)
    
    # Auditoría
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relaciones
    usuario = db.relationship('Usuario', back_populates='componentes_desbloqueados')
    componente = db.relationship('ComponenteAvatar', back_populates='usuarios_desbloqueados')
    
    def to_dict(self):
        return {
            'id': self.id,
            'usuario_id': self.usuario_id,
            'componente_id': self.componente_id,
            'fecha_desbloqueo': self.fecha_desbloqueo.isoformat(),
            'metodo_desbloqueo': self.metodo_desbloqueo,
            'puntos_usados': self.puntos_usados
        }

# ======================
# MODELO ESTADOS CONCIENCIA DIGITAL
# ======================
class EstadosConcienciaDigital(db.Model):
    __tablename__ = 'estados_conciencia_digital'
    
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), unique=True, nullable=False)
    codigo_color = db.Column(db.String(20), nullable=False)
    intensidad_min = db.Column(db.Integer, default=0)
    intensidad_max = db.Column(db.Integer, default=100)
    descripcion = db.Column(db.Text)
    
    # Efectos visuales
    efecto_particulas = db.Column(db.String(50))
    velocidad_animacion = db.Column(db.Float, default=1.0)
    opacidad = db.Column(db.Float, default=1.0)
    
    # Estado del sistema
    activo = db.Column(db.Boolean, default=True)
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relaciones
    evoluciones = db.relationship('EvolucionAvatarNeural', back_populates='estado_conciencia', lazy=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'nombre': self.nombre,
            'codigo_color': self.codigo_color,
            'intensidad_min': self.intensidad_min,
            'intensidad_max': self.intensidad_max,
            'descripcion': self.descripcion,
            'efecto_particulas': self.efecto_particulas,
            'velocidad_animacion': self.velocidad_animacion,
            'opacidad': self.opacidad,
            'activo': self.activo
        }

# ======================
# MODELO PATRONES APRENDIZAJE AVATAR
# ======================
class PatronesAprendizajeAvatar(db.Model):
    __tablename__ = 'patrones_aprendizaje_avatar'
    
    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuario.id'), unique=True, nullable=False)
    
    # Patrones de actividad
    patron_lectura = db.Column(db.Float, default=0)
    patron_escritura = db.Column(db.Float, default=0)
    patron_programacion = db.Column(db.Float, default=0)
    patron_diseno = db.Column(db.Float, default=0)
    patron_investigacion = db.Column(db.Float, default=0)
    patron_colaboracion = db.Column(db.Float, default=0)
    patron_gaming = db.Column(db.Float, default=0)
    patron_creativo = db.Column(db.Float, default=0)
    
    # Tendencias
    horario_activo = db.Column(db.String(50))
    dias_activos = db.Column(db.JSON)
    velocidad_aprendizaje = db.Column(db.Float, default=1.0)
    retencion_conocimiento = db.Column(db.Float, default=0.7)
    
    # Preferencias
    temas_favoritos = db.Column(db.JSON)
    formato_preferido = db.Column(db.String(50))
    estilo_aprendizaje = db.Column(db.String(50))
    umbral_atencion = db.Column(db.Integer, default=45)
    
    # Metadatos avanzados
    nivel_frustracion = db.Column(db.Float, default=0)
    satisfaccion_aprendizaje = db.Column(db.Float, default=0)
    coeficiente_curiosidad = db.Column(db.Float, default=0.5)
    
    # Auditoría
    ultima_actualizacion = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relaciones
    usuario = db.relationship('Usuario', back_populates='patrones_aprendizaje')
    
    def to_dict(self):
        return {
            'id': self.id,
            'usuario_id': self.usuario_id,
            'patron_lectura': self.patron_lectura,
            'patron_escritura': self.patron_escritura,
            'patron_programacion': self.patron_programacion,
            'patron_diseno': self.patron_diseno,
            'patron_investigacion': self.patron_investigacion,
            'patron_colaboracion': self.patron_colaboracion,
            'patron_gaming': self.patron_gaming,
            'patron_creativo': self.patron_creativo,
            'velocidad_aprendizaje': self.velocidad_aprendizaje,
            'estilo_aprendizaje': self.estilo_aprendizaje,
            'coeficiente_curiosidad': self.coeficiente_curiosidad
        }

# ======================
# MODELO EVOLUCION AVATAR NEURAL
# ======================
class EvolucionAvatarNeural(db.Model):
    __tablename__ = 'evolucion_avatar_neural'
    
    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuario.id'), unique=True, nullable=False)
    avatar_hash = db.Column(db.String(64), unique=True, nullable=False)
    
    # Estadísticas de evolución
    nivel_evolucion = db.Column(db.Integer, default=1)
    experiencia_total = db.Column(db.BigInteger, default=0)
    puntos_conciencia = db.Column(db.Integer, default=0)
    puntos_creatividad = db.Column(db.Integer, default=0)
    puntos_logica = db.Column(db.Integer, default=0)
    puntos_intuicion = db.Column(db.Integer, default=0)
    
    # Mutaciones y habilidades
    mutaciones_desbloqueadas = db.Column(db.JSON)
    habilidades_especiales = db.Column(db.JSON)
    transformaciones_logradas = db.Column(db.JSON)
    
    # Historial evolutivo
    ancestros_digitales = db.Column(db.JSON)
    lineas_temporales = db.Column(db.JSON)
    realidades_visitadas = db.Column(db.JSON)
    
    # Estado actual
    estado_conciencia_id = db.Column(db.Integer, db.ForeignKey('estados_conciencia_digital.id'))
    bioma_digital = db.Column(db.String(100), default='matrix-base')
    frecuencia_resonancia = db.Column(db.Float, default=432.0)
    
    # Metadatos
    fecha_nacimiento_digital = db.Column(db.DateTime, default=datetime.utcnow)
    ultima_evolucion = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    siguiente_evolucion = db.Column(db.DateTime)
    
    # Relaciones
    usuario = db.relationship('Usuario', back_populates='evolucion_avatar')
    estado_conciencia = db.relationship('EstadosConcienciaDigital', back_populates='evoluciones')
    
    def to_dict(self):
        return {
            'id': self.id,
            'usuario_id': self.usuario_id,
            'avatar_hash': self.avatar_hash,
            'nivel_evolucion': self.nivel_evolucion,
            'experiencia_total': self.experiencia_total,
            'puntos_conciencia': self.puntos_conciencia,
            'puntos_creatividad': self.puntos_creatividad,
            'puntos_logica': self.puntos_logica,
            'puntos_intuicion': self.puntos_intuicion,
            'bioma_digital': self.bioma_digital,
            'frecuencia_resonancia': self.frecuencia_resonancia,
            'mutaciones_desbloqueadas': self.mutaciones_desbloqueadas,
            'habilidades_especiales': self.habilidades_especiales,
            'estado_conciencia': self.estado_conciencia.to_dict() if self.estado_conciencia else None
        }
# ==========================
# MODELO CURSO (principal)
# ==========================
class Curso(db.Model):
    __tablename__ = 'curso'
    
    id = db.Column(db.Integer, primary_key=True)
    codigo = db.Column(db.String(20), unique=True, nullable=False)
    nombre = db.Column(db.String(150), nullable=False)
    descripcion = db.Column(db.Text, nullable=True)
    modalidad = db.Column(db.String(50), nullable=False, default='basica')
    duracion_horas = db.Column(db.Integer, default=0)
    nivel = db.Column(db.String(50), default='Básico')
    instructor = db.Column(db.String(100), nullable=True)
    precio = db.Column(db.Float, default=0)
    tiene_insignia = db.Column(db.Boolean, default=False)
    imagen_url = db.Column(db.String(200), nullable=True)
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    activo = db.Column(db.Boolean, default=True)
    
    # Campos de rating
    rating_promedio = db.Column(db.Float, default=0.0)
    total_calificaciones = db.Column(db.Integer, default=0)
    
    # Relaciones
    inscripciones = db.relationship('Inscripcion', back_populates='curso', lazy=True, cascade="all, delete-orphan")
    modulos = db.relationship('Modulo', back_populates='curso', lazy=True, cascade="all, delete-orphan")
    certificados = db.relationship('Certificado', back_populates='curso', lazy=True, cascade="all, delete-orphan")
    quizzes = db.relationship('Quiz', back_populates='curso', lazy=True, cascade="all, delete-orphan")
    calificaciones = db.relationship('CalificacionCurso', back_populates='curso', lazy=True, cascade="all, delete-orphan")
    
    def to_dict(self, include_inscripciones=False, include_modulos=False, include_quizzes=False):
        total_estudiantes = len(self.inscripciones) if self.inscripciones else 0
        
        data = {
            'id': self.id,
            'codigo': self.codigo,
            'nombre': self.nombre,
            'descripcion': self.descripcion,
            'modalidad': self.modalidad,
            'nivel': self.nivel,
            'instructor': self.instructor,
            'duracion': self.duracion_horas,  
            'precio': self.precio or 0,
            'tiene_insignia': bool(self.tiene_insignia),
            'imagen_url': self.imagen_url or 'https://via.placeholder.com/400x200?text=Curso+Uniagraria',
            'total_estudiantes': total_estudiantes,
            'activo': self.activo,
            'fecha_creacion': self.fecha_creacion.isoformat() if self.fecha_creacion else None,
            'rating_promedio': round(self.rating_promedio, 1) if self.rating_promedio else 0.0,
            'total_calificaciones': self.total_calificaciones or 0
        }
        
        if include_modulos:
            modulos_ordenados = sorted(self.modulos, key=lambda m: m.orden or 0)
            data['modulos'] = [m.to_dict() for m in modulos_ordenados]
        
        if include_inscripciones:
            data['inscripciones'] = [
                {
                    'id': i.id,
                    'usuario_id': i.usuario_id,
                    'progreso': i.progreso,
                    'completado': i.completado
                }
                for i in self.inscripciones
            ]
            
        if include_quizzes:
            data['quizzes'] = [q.to_dict() for q in self.quizzes]
        
        return data




# ==========================
# MODELO MÓDULO
# ==========================
class Modulo(db.Model):
    __tablename__ = 'modulos'
    
    id = db.Column(db.Integer, primary_key=True)
    curso_id = db.Column(db.Integer, db.ForeignKey('curso.id'), nullable=False)
    titulo = db.Column(db.String(200), nullable=False)
    descripcion = db.Column(db.Text, nullable=True)
    orden = db.Column(db.Integer, default=1)
    contenido_url = db.Column(db.String(500), nullable=True)
    video_url = db.Column(db.String(500), nullable=True)
    duracion_minutos = db.Column(db.Integer, default=0) 
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    activo = db.Column(db.Boolean, default=True)
    tipo_contenido = db.Column(db.String(50), default='video')
    
    # NUEVOS CAMPOS PARA CONTROL DE ACCESO
    requiere_suscripcion = db.Column(db.Boolean, default=False)
    es_gratuito = db.Column(db.Boolean, default=True)
    orden_desbloqueo = db.Column(db.Integer, default=0)  # 0 = siempre disponible
    
    # Relaciones
    curso = db.relationship('Curso', back_populates='modulos')
    tareas = db.relationship('Tarea', back_populates='modulo', lazy=True, cascade="all, delete-orphan")
    recursos = db.relationship('Recurso', back_populates='modulo', lazy=True, cascade="all, delete-orphan")
    
    def to_dict(self, usuario=None, curso=None):
        data = {
            'id': self.id,
            'curso_id': self.curso_id,
            'titulo': self.titulo,
            'descripcion': self.descripcion,
            'orden': self.orden,
            'contenido_url': self.contenido_url,
            'video_url': self.video_url,
            'duracion_minutos': self.duracion_minutos,
            'tipo_contenido': self.tipo_contenido,
            'requiere_suscripcion': self.requiere_suscripcion,
            'es_gratuito': self.es_gratuito,
            'orden_desbloqueo': self.orden_desbloqueo,
            'activo': self.activo,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
        
        # Determinar si está desbloqueado para el usuario
        if usuario and curso:
            data['desbloqueado'] = self.esta_desbloqueado(usuario, curso)
        else:
            data['desbloqueado'] = self.es_gratuito and self.orden_desbloqueo == 0
        
        return data
    
    def esta_desbloqueado(self, usuario, curso):
        """
        Determina si el módulo está desbloqueado para el usuario
        """
        # Si es gratuito y no requiere suscripción
        if self.es_gratuito and not self.requiere_suscripcion:
            return True
        
        # Si requiere suscripción, verificar si el usuario tiene suscripción activa
        if self.requiere_suscripcion:
            if not usuario.tiene_suscripcion_activa():
                return False
        
        # Verificar progreso del usuario en el curso
        if self.orden_desbloqueo > 0:
            # Obtener el progreso del usuario
            inscripcion = Inscripcion.query.filter_by(
                usuario_id=usuario.id,
                curso_id=curso.id
            ).first()
            
            if inscripcion and inscripcion.progreso >= self.orden_desbloqueo:
                return True
            else:
                return False
        
        return True


# ==========================
# MODELO CALIFICACION CURSO (para tabla 'curso')
# ==========================
class CalificacionCurso(db.Model):
    __tablename__ = 'calificacion_curso'
    
    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuario.id'), nullable=False)
    curso_id = db.Column(db.Integer, db.ForeignKey('curso.id'), nullable=False)
    inscripcion_id = db.Column(db.Integer, db.ForeignKey('inscripcion.id'), nullable=True)
    rating = db.Column(db.Integer, nullable=False)  # 1-5 estrellas
    comentario = db.Column(db.Text, nullable=True)
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    fecha_actualizacion = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    activo = db.Column(db.Boolean, default=True)
    
    # Relaciones
    usuario = db.relationship('Usuario', back_populates='calificaciones_curso')
    curso = db.relationship('Curso', back_populates='calificaciones')
    inscripcion = db.relationship('Inscripcion')
    
    __table_args__ = (
        db.UniqueConstraint('usuario_id', 'curso_id', name='unique_calificacion_usuario_curso'),
    )
    
    def to_dict(self, include_usuario=False):
        data = {
            'id': self.id,
            'usuario_id': self.usuario_id,
            'curso_id': self.curso_id,
            'inscripcion_id': self.inscripcion_id,
            'rating': self.rating,
            'comentario': self.comentario,
            'fecha_creacion': self.fecha_creacion.isoformat() if self.fecha_creacion else None,
            'fecha_actualizacion': self.fecha_actualizacion.isoformat() if self.fecha_actualizacion else None,
            'activo': self.activo
        }
        
        if include_usuario and self.usuario:
            data['usuario'] = {
                'id': self.usuario.id,
                'nombre': self.usuario.nombre,
                'email': self.usuario.email,
                'iniciales': self.usuario.nombre[:2].upper() if self.usuario.nombre else 'US'
            }
        
        return data




# ==========================
# MODELO INSCRIPCIÓN
# ==========================
class Inscripcion(db.Model):
    __tablename__ = 'inscripcion'
    
    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey("usuario.id"), nullable=False)
    curso_id = db.Column(db.Integer, db.ForeignKey("curso.id"), nullable=False)
    fecha_inscripcion = db.Column(db.DateTime, default=datetime.utcnow)
    completado = db.Column(db.Boolean, default=False)
    progreso = db.Column(db.Integer, default=0)
    fecha_completado = db.Column(db.DateTime, nullable=True)
    calificacion = db.Column(db.Float, nullable=True)
    
    # Relaciones
    usuario = db.relationship('Usuario', back_populates='inscripciones')
    curso = db.relationship('Curso', back_populates='inscripciones')
    
    __table_args__ = (
        db.UniqueConstraint('usuario_id', 'curso_id', name='unique_inscripcion'),
    )
    
    def to_dict(self, include_curso=False):
        data = {
            'id': self.id,
            'usuario_id': self.usuario_id,
            'curso_id': self.curso_id,
            'fecha_inscripcion': self.fecha_inscripcion.isoformat() if self.fecha_inscripcion else None,
            'completado': self.completado,
            'progreso': self.progreso,
            'fecha_completado': self.fecha_completado.isoformat() if self.fecha_completado else None,
            'calificacion': self.calificacion
        }
        if include_curso and self.curso:
            data['curso'] = {
                'id': self.curso.id,
                'nombre': self.curso.nombre,
                'descripcion': self.curso.descripcion,
                'imagen_url': self.curso.imagen_url,
                'instructor': self.curso.instructor,
                'duracion': self.curso.duracion_horas,
                'precio': self.curso.precio
            }
        return data


# ==========================
# MODELO PAGO
# ==========================
class Pago(db.Model):
    __tablename__ = 'pago'
    
    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuario.id'), nullable=False)
    tipo_suscripcion = db.Column(db.String(50), nullable=False)
    periodo = db.Column(db.String(20), nullable=False)
    monto = db.Column(db.Float, nullable=False)
    metodo_pago = db.Column(db.String(50), nullable=True)
    referencia_pago = db.Column(db.String(100), unique=True, nullable=False)
    estado = db.Column(db.String(20), default='pendiente')
    fecha_pago = db.Column(db.DateTime, default=datetime.utcnow)
    
    usuario = db.relationship('Usuario', back_populates='pagos')
    
    def to_dict(self):
        return {
            'id': self.id,
            'usuario_id': self.usuario_id,
            'tipo_suscripcion': self.tipo_suscripcion,
            'periodo': self.periodo,
            'monto': self.monto,
            'metodo_pago': self.metodo_pago,
            'referencia_pago': self.referencia_pago,
            'estado': self.estado,
            'fecha_pago': self.fecha_pago.isoformat() if self.fecha_pago else None
        }


# ==========================
# MODELO CERTIFICADO
# ==========================
class Certificado(db.Model):
    __tablename__ = 'certificado'
    
    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuario.id'), nullable=False)
    curso_id = db.Column(db.Integer, db.ForeignKey('curso.id'), nullable=False)
    inscripcion_id = db.Column(db.Integer, db.ForeignKey('inscripcion.id'), nullable=True)
    codigo_certificado = db.Column(db.String(50), unique=True, nullable=False)
    fecha_emision = db.Column(db.DateTime, default=datetime.utcnow)
    url_certificado = db.Column(db.String(200), nullable=True)
    
    usuario = db.relationship('Usuario', back_populates='certificados')
    curso = db.relationship('Curso', back_populates='certificados')
    inscripcion = db.relationship('Inscripcion')
    
    def to_dict(self):
        return {
            'id': self.id,
            'usuario_id': self.usuario_id,
            'curso_id': self.curso_id,
            'inscripcion_id': self.inscripcion_id,  
            'curso_nombre': self.curso.nombre if self.curso else None,
            'codigo_certificado': self.codigo_certificado,
            'fecha_emision': self.fecha_emision.isoformat() if self.fecha_emision else None,
            'url_certificado': self.url_certificado
        }


# ==========================
# MODELO ORDEN DE PAGO
# ==========================
class OrdenPago(db.Model):
    __tablename__ = 'orden_pago'
    
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.String(100), unique=True, nullable=False, index=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuario.id'), nullable=False)
    plan = db.Column(db.String(50), nullable=False)
    period = db.Column(db.String(20), nullable=False)
    amount = db.Column(db.Integer, nullable=False)
    status = db.Column(db.String(20), default='pending')
    transaction_id = db.Column(db.String(100), nullable=True)
    signature = db.Column(db.String(255), nullable=True)
    payment_method = db.Column(db.String(50), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    payment_date = db.Column(db.DateTime, nullable=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    extra_data = db.Column(db.Text, nullable=True)
    
    usuario = db.relationship('Usuario', back_populates='ordenes_pago')
    
    def to_dict(self):
        return {
            'id': self.id,
            'order_id': self.order_id,
            'usuario_id': self.usuario_id,
            'plan': self.plan,
            'period': self.period,
            'amount': self.amount,
            'status': self.status,
            'transaction_id': self.transaction_id,
            'payment_method': self.payment_method,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'payment_date': self.payment_date.isoformat() if self.payment_date else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }


# ==========================
# MODELO PROGRESO MÓDULO
# ==========================
class ProgresoModulo(db.Model):
    __tablename__ = 'progreso_modulo'
    
    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuario.id'), nullable=False)
    curso_id = db.Column(db.Integer, db.ForeignKey('curso.id'), nullable=False)
    modulo_id = db.Column(db.Integer, db.ForeignKey('modulos.id'), nullable=False)
    completado = db.Column(db.Boolean, default=False)
    fecha_inicio = db.Column(db.DateTime, default=datetime.utcnow)
    fecha_completado = db.Column(db.DateTime)
    tiempo_dedicado_minutos = db.Column(db.Integer, default=0)
    
    # Relaciones
    usuario = db.relationship('Usuario', back_populates='progresos_modulo')
    curso = db.relationship('Curso')
    modulo = db.relationship('Modulo')
    
    def to_dict(self):
        return {
            'id': self.id,
            'usuario_id': self.usuario_id,
            'curso_id': self.curso_id,
            'modulo_id': self.modulo_id,
            'completado': self.completado,
            'fecha_inicio': self.fecha_inicio.isoformat() if self.fecha_inicio else None,
            'fecha_completado': self.fecha_completado.isoformat() if self.fecha_completado else None,
            'tiempo_dedicado_minutos': self.tiempo_dedicado_minutos
        }


# ==========================
# MODELO TAREA
# ==========================
class Tarea(db.Model):
    __tablename__ = 'tareas'
    
    id = db.Column(db.Integer, primary_key=True)
    modulo_id = db.Column(db.Integer, db.ForeignKey('modulos.id'), nullable=False)
    titulo = db.Column(db.String(200), nullable=False)
    descripcion = db.Column(db.Text)
    tipo = db.Column(db.String(50), default='archivo')  
    fecha_limite = db.Column(db.DateTime)
    puntos_maximos = db.Column(db.Integer, default=100)
    orden = db.Column(db.Integer, default=0)
    activo = db.Column(db.Boolean, default=True)
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relaciones
    modulo = db.relationship('Modulo', back_populates='tareas')
    entregas = db.relationship('Entrega', back_populates='tarea', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'modulo_id': self.modulo_id,
            'titulo': self.titulo,
            'descripcion': self.descripcion,
            'tipo': self.tipo,
            'fecha_limite': self.fecha_limite.isoformat() if self.fecha_limite else None,
            'puntos_maximos': self.puntos_maximos,
            'orden': self.orden,
            'activo': self.activo,
            'fecha_creacion': self.fecha_creacion.isoformat() if self.fecha_creacion else None
        }


# ==========================
# MODELO ENTREGA
# ==========================
class Entrega(db.Model):
    __tablename__ = 'entrega'
    
    id = db.Column(db.Integer, primary_key=True)
    tarea_id = db.Column(db.Integer, db.ForeignKey('tareas.id'), nullable=False)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuario.id'), nullable=False)
    archivo_url = db.Column(db.String(500))
    contenido_texto = db.Column(db.Text)
    comentario = db.Column(db.Text)
    fecha_entrega = db.Column(db.DateTime, default=datetime.utcnow)
    calificacion = db.Column(db.Float)
    comentario_profesor = db.Column(db.Text)
    estado = db.Column(db.String(50), default='entregado')
    fecha_calificacion = db.Column(db.DateTime)
    
    # Relaciones
    tarea = db.relationship('Tarea', back_populates='entregas')
    usuario = db.relationship('Usuario', back_populates='entregas')
    
    def to_dict(self):
        return {
            'id': self.id,
            'tarea_id': self.tarea_id,
            'usuario_id': self.usuario_id,
            'archivo_url': self.archivo_url,
            'contenido_texto': self.contenido_texto,
            'comentario': self.comentario,
            'fecha_entrega': self.fecha_entrega.isoformat() if self.fecha_entrega else None,
            'calificacion': self.calificacion,
            'comentario_profesor': self.comentario_profesor,
            'estado': self.estado,
            'fecha_calificacion': self.fecha_calificacion.isoformat() if self.fecha_calificacion else None
        }


# ==========================
# MODELO ENTREGA MÓDULO
# ==========================
class EntregaModulo(db.Model):
    __tablename__ = 'entregas_modulo'
    
    id = db.Column(db.Integer, primary_key=True)
    estudiante_id = db.Column(db.Integer, db.ForeignKey('usuario.id'), nullable=False)
    modulo_id = db.Column(db.Integer, db.ForeignKey('modulos.id'), nullable=False)
    curso_id = db.Column(db.Integer, db.ForeignKey('curso.id'), nullable=False)
    
    contenido_texto = db.Column(db.Text)
    archivo_url = db.Column(db.String(500))
    contenido_json = db.Column(db.JSON)  
    
    estado = db.Column(db.String(50), default='pendiente')
    max_calificacion = db.Column(db.Float, default=100.0)
    retroalimentacion = db.Column(db.Text)
    
    fecha_envio = db.Column(db.DateTime, default=datetime.utcnow)
    fecha_revision = db.Column(db.DateTime)
    fecha_limite = db.Column(db.DateTime)
    
    intento_numero = db.Column(db.Integer, default=1)
    es_reenvio = db.Column(db.Boolean, default=False)
    
    ip_envio = db.Column(db.String(50))
    user_agent = db.Column(db.Text)
    tiempo_dedicado = db.Column(db.Integer)
    
    # Relaciones
    estudiante = db.relationship('Usuario')
    modulo = db.relationship('Modulo')
    curso = db.relationship('Curso')
    
    def __repr__(self):
        return f'<EntregaModulo {self.id}: Est{self.estudiante_id}-Mod{self.modulo_id}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'estudiante_id': self.estudiante_id,
            'modulo_id': self.modulo_id,
            'curso_id': self.curso_id,
            'estado': self.estado,
            'fecha_envio': self.fecha_envio.isoformat() if self.fecha_envio else None,
            'intento_numero': self.intento_numero
        }


# ==========================
# MODELO RECURSO
# ==========================
class Recurso(db.Model):
    __tablename__ = 'recursos'
    
    id = db.Column(db.Integer, primary_key=True)
    modulo_id = db.Column(db.Integer, db.ForeignKey('modulos.id'), nullable=False)
    titulo = db.Column(db.String(200), nullable=False)
    descripcion = db.Column(db.Text)
    tipo = db.Column(db.String(50))  
    archivo_url = db.Column(db.String(500))
    tamaño_kb = db.Column(db.Integer)
    orden = db.Column(db.Integer, default=0)
    activo = db.Column(db.Boolean, default=True)
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relación
    modulo = db.relationship('Modulo', back_populates='recursos')
    
    def to_dict(self):
        return {
            'id': self.id,
            'modulo_id': self.modulo_id,
            'titulo': self.titulo,
            'descripcion': self.descripcion,
            'tipo': self.tipo,
            'archivo_url': self.archivo_url,
            'tamaño_kb': self.tamaño_kb,
            'orden': self.orden,
            'activo': self.activo,
            'fecha_creacion': self.fecha_creacion.isoformat() if self.fecha_creacion else None
        }


# ==========================
# MODELO FORO MENSAJE
# ==========================
class ForoMensaje(db.Model):
    __tablename__ = 'foro_mensajes'
    
    id = db.Column(db.Integer, primary_key=True)
    curso_id = db.Column(db.Integer, db.ForeignKey('curso.id'), nullable=False)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuario.id'), nullable=False)
    padre_id = db.Column(db.Integer, db.ForeignKey('foro_mensajes.id'))
    contenido = db.Column(db.Text, nullable=False)
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    fecha_edicion = db.Column(db.DateTime)
    editado = db.Column(db.Boolean, default=False)
    activo = db.Column(db.Boolean, default=True)
    
    # Relaciones
    respuestas = db.relationship('ForoMensaje', backref=db.backref('padre', remote_side=[id]), lazy=True)
    usuario = db.relationship('Usuario')
    curso = db.relationship('Curso')
    
    def to_dict(self):
        return {
            'id': self.id,
            'curso_id': self.curso_id,
            'usuario_id': self.usuario_id,
            'padre_id': self.padre_id,
            'contenido': self.contenido,
            'fecha_creacion': self.fecha_creacion.isoformat() if self.fecha_creacion else None,
            'fecha_edicion': self.fecha_edicion.isoformat() if self.fecha_edicion else None,
            'editado': self.editado,
            'activo': self.activo
        }


# ==========================
# MODELO QUIZ
# ==========================
class Quiz(db.Model):
    __tablename__ = 'quizzes'
    
    id = db.Column(db.Integer, primary_key=True)
    curso_id = db.Column(db.Integer, db.ForeignKey('curso.id'), nullable=False)
    titulo = db.Column(db.String(200), nullable=False)
    descripcion = db.Column(db.Text)
    instrucciones = db.Column(db.Text)
    tiempo_limite = db.Column(db.Integer)  
    intentos_permitidos = db.Column(db.Integer, default=1)
    fecha_apertura = db.Column(db.DateTime)
    fecha_cierre = db.Column(db.DateTime)
    calificacion_minima = db.Column(db.Float, default=60.0)  
    mostrar_respuestas = db.Column(db.Boolean, default=False)
    mostrar_calificacion = db.Column(db.Boolean, default=True)
    activo = db.Column(db.Boolean, default=True)
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relaciones
    curso = db.relationship('Curso', back_populates='quizzes')
    preguntas = db.relationship('PreguntaQuiz', back_populates='quiz', cascade='all, delete-orphan')
    intentos = db.relationship('IntentoQuiz', back_populates='quiz', cascade='all, delete-orphan')
    
    def to_dict(self, include_preguntas=False):
        data = {
            'id': self.id,
            'curso_id': self.curso_id,
            'titulo': self.titulo,
            'descripcion': self.descripcion,
            'instrucciones': self.instrucciones,
            'tiempo_limite': self.tiempo_limite,
            'intentos_permitidos': self.intentos_permitidos,
            'fecha_apertura': self.fecha_apertura.isoformat() if self.fecha_apertura else None,
            'fecha_cierre': self.fecha_cierre.isoformat() if self.fecha_cierre else None,
            'calificacion_minima': self.calificacion_minima,
            'mostrar_respuestas': self.mostrar_respuestas,
            'mostrar_calificacion': self.mostrar_calificacion,
            'activo': self.activo,
            'fecha_creacion': self.fecha_creacion.isoformat() if self.fecha_creacion else None,
            'total_preguntas': len(self.preguntas),
            'total_intentos': len(self.intentos)
        }
        
        if include_preguntas:
            data['preguntas'] = [p.to_dict(include_opciones=True) for p in sorted(self.preguntas, key=lambda x: x.orden or 0)]
        
        return data


# ==========================
# MODELO PREGUNTA QUIZ
# ==========================
class PreguntaQuiz(db.Model):
    __tablename__ = 'preguntas_quiz'
    
    TIPOS = {
        'opcion_unica': 'Opción Única',
        'opcion_multiple': 'Opción Múltiple',
        'verdadero_falso': 'Verdadero/Falso',
        'respuesta_corta': 'Respuesta Corta'
    }
    
    id = db.Column(db.Integer, primary_key=True)
    quiz_id = db.Column(db.Integer, db.ForeignKey('quizzes.id'), nullable=False)
    tipo = db.Column(db.String(50), nullable=False, default='opcion_unica')
    texto = db.Column(db.Text, nullable=False)
    descripcion = db.Column(db.Text)
    puntuacion = db.Column(db.Float, default=1.0)
    orden = db.Column(db.Integer, default=0)
    retroalimentacion = db.Column(db.Text)
    activa = db.Column(db.Boolean, default=True)
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relaciones
    quiz = db.relationship('Quiz', back_populates='preguntas')
    opciones = db.relationship('OpcionPregunta', back_populates='pregunta', cascade='all, delete-orphan')
    
    def to_dict(self, include_opciones=False):
        data = {
            'id': self.id,
            'quiz_id': self.quiz_id,
            'tipo': self.tipo,
            'tipo_nombre': self.TIPOS.get(self.tipo, self.tipo),
            'texto': self.texto,
            'descripcion': self.descripcion,
            'puntuacion': self.puntuacion,
            'orden': self.orden,
            'retroalimentacion': self.retroalimentacion,
            'activa': self.activa,
            'fecha_creacion': self.fecha_creacion.isoformat() if self.fecha_creacion else None,
            'total_opciones': len(self.opciones)
        }
        
        if include_opciones:
            data['opciones'] = [o.to_dict() for o in sorted(self.opciones, key=lambda x: x.orden or 0)]
        
        return data


# ==========================
# MODELO OPCIÓN PREGUNTA
# ==========================
class OpcionPregunta(db.Model):
    __tablename__ = 'opciones_pregunta'
    
    id = db.Column(db.Integer, primary_key=True)
    pregunta_id = db.Column(db.Integer, db.ForeignKey('preguntas_quiz.id'), nullable=False)
    texto = db.Column(db.Text, nullable=False)
    es_correcta = db.Column(db.Boolean, default=False)
    orden = db.Column(db.Integer, default=0)
    retroalimentacion = db.Column(db.Text)
    
    # Relación
    pregunta = db.relationship('PreguntaQuiz', back_populates='opciones')
    
    def to_dict(self):
        return {
            'id': self.id,
            'pregunta_id': self.pregunta_id,
            'texto': self.texto,
            'es_correcta': self.es_correcta,
            'orden': self.orden,
            'retroalimentacion': self.retroalimentacion
        }


# ==========================
# MODELO INTENTO QUIZ
# ==========================
class IntentoQuiz(db.Model):
    __tablename__ = 'intentos_quiz'
    
    id = db.Column(db.Integer, primary_key=True)
    quiz_id = db.Column(db.Integer, db.ForeignKey('quizzes.id'), nullable=False)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuario.id'), nullable=False)
    numero_intento = db.Column(db.Integer, nullable=False)
    fecha_inicio = db.Column(db.DateTime, default=datetime.utcnow)
    fecha_fin = db.Column(db.DateTime)
    tiempo_utilizado = db.Column(db.Integer)  
    estado = db.Column(db.String(20), default='en_progreso')  
    aprobado = db.Column(db.Boolean)
    respuestas = db.Column(db.JSON)
    
    # Relaciones
    quiz = db.relationship('Quiz', back_populates='intentos')
    usuario = db.relationship('Usuario', back_populates='intentos_quiz')
    
    def to_dict(self):
        return {
            'id': self.id,
            'quiz_id': self.quiz_id,
            'usuario_id': self.usuario_id,
            'numero_intento': self.numero_intento,
            'fecha_inicio': self.fecha_inicio.isoformat() if self.fecha_inicio else None,
            'fecha_fin': self.fecha_fin.isoformat() if self.fecha_fin else None,
            'tiempo_utilizado': self.tiempo_utilizado,
            'estado': self.estado,
            'aprobado': self.aprobado,
            'total_respuestas': len(self.respuestas) if self.respuestas else 0
        }


# ==========================
# MODELO CONTENIDO MÓDULO
# ==========================
class ContenidoModulo(db.Model):
    __tablename__ = 'contenidos_modulo'
    
    id = db.Column(db.Integer, primary_key=True)
    modulo_id = db.Column(db.Integer, db.ForeignKey('modulos.id'), nullable=False)
    tipo = db.Column(db.String(50), default='texto') 
    contenido = db.Column(db.Text)
    url = db.Column(db.String(500))
    orden = db.Column(db.Integer, default=0)
    duracion_minutos = db.Column(db.Integer, default=0)
    activo = db.Column(db.Boolean, default=True)
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relación
    modulo = db.relationship('Modulo')
    
    def to_dict(self):
        return {
            'id': self.id,
            'modulo_id': self.modulo_id,
            'tipo': self.tipo,
            'contenido': self.contenido,
            'url': self.url,
            'orden': self.orden,
            'duracion_minutos': self.duracion_minutos,
            'activo': self.activo,
            'fecha_creacion': self.fecha_creacion.isoformat() if self.fecha_creacion else None
        }


# ==========================
# MODELOS EMISORA
# ==========================
class EmisoraPrograma(db.Model):
    __tablename__ = 'emisora_programas'
    
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    descripcion = db.Column(db.Text, nullable=False)
    icono = db.Column(db.String(50), default='fas fa-microphone')
    color = db.Column(db.String(7), default='#4ecdc4')
    dias_semana = db.Column(db.String(100))  
    hora_inicio = db.Column(db.String(10), nullable=False) 
    hora_fin = db.Column(db.String(10), nullable=False)
    categoria = db.Column(db.String(50), nullable=False)
    permite_preguntas = db.Column(db.Boolean, default=False)
    permite_participacion = db.Column(db.Boolean, default=False)
    youtube_url = db.Column(db.String(500))
    youtube_id = db.Column(db.String(100))
    activo = db.Column(db.Boolean, default=True)
    orden = db.Column(db.Integer, default=0)
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)


class EmisoraPregunta(db.Model):
    __tablename__ = 'emisora_preguntas'
    
    id = db.Column(db.Integer, primary_key=True)
    programa_id = db.Column(db.Integer, db.ForeignKey('emisora_programas.id'))
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuario.id'))
    pregunta = db.Column(db.Text, nullable=False)
    respuesta = db.Column(db.Text)
    fecha_pregunta = db.Column(db.DateTime, default=datetime.utcnow)
    fecha_respuesta = db.Column(db.DateTime)
    anonima = db.Column(db.Boolean, default=False)
    estado = db.Column(db.String(20), default='pendiente')
    
    # Relaciones
    usuario = db.relationship('Usuario', back_populates='emisora_preguntas')
    programa = db.relationship('EmisoraPrograma')
    
    def to_dict(self):
        return {
            'id': self.id,
            'programa_id': self.programa_id,
            'usuario_id': self.usuario_id,
            'pregunta': self.pregunta,
            'respuesta': self.respuesta,
            'fecha_pregunta': self.fecha_pregunta.isoformat() if self.fecha_pregunta else None,
            'fecha_respuesta': self.fecha_respuesta.isoformat() if self.fecha_respuesta else None,
            'anonima': self.anonima,
            'estado': self.estado
        }


class EmisoraParticipante(db.Model):
    __tablename__ = 'emisora_participantes'
    
    id = db.Column(db.Integer, primary_key=True)
    programa_id = db.Column(db.Integer, db.ForeignKey('emisora_programas.id'))
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuario.id'))
    tipo = db.Column(db.String(50), nullable=False)
    titulo = db.Column(db.String(200), nullable=False)
    descripcion = db.Column(db.Text, nullable=False)
    archivo_url = db.Column(db.String(500))
    estado = db.Column(db.String(20), default='pendiente')
    fecha_solicitud = db.Column(db.DateTime, default=datetime.utcnow)
    fecha_aprobacion = db.Column(db.DateTime)
    
    # Relaciones
    usuario = db.relationship('Usuario', back_populates='emisora_participaciones')
    programa = db.relationship('EmisoraPrograma')
    
    def to_dict(self):
        return {
            'id': self.id,
            'programa_id': self.programa_id,
            'usuario_id': self.usuario_id,
            'tipo': self.tipo,
            'titulo': self.titulo,
            'descripcion': self.descripcion,
            'archivo_url': self.archivo_url,
            'estado': self.estado,
            'fecha_solicitud': self.fecha_solicitud.isoformat() if self.fecha_solicitud else None,
            'fecha_aprobacion': self.fecha_aprobacion.isoformat() if self.fecha_aprobacion else None
        }
