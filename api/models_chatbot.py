# models_chatbot.py - Modelos de datos para el chatbot
from datetime import datetime
from . import db

class ChatbotConversation(db.Model):
    """Modelo para almacenar conversaciones del chatbot"""
    __tablename__ = 'chatbot_conversations'
    
    id = db.Column(db.String(100), primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=True)
    conversation_data = db.Column(db.JSON)
    start_time = db.Column(db.DateTime, default=datetime.utcnow)
    end_time = db.Column(db.DateTime, nullable=True)
    message_count = db.Column(db.Integer, default=0)
    average_sentiment = db.Column(db.Float, nullable=True)
    topics = db.Column(db.JSON, nullable=True)
    user_satisfaction = db.Column(db.Integer, nullable=True)  # 1-5
    
    # Relaciones
    user = db.relationship('Usuario', backref=db.backref('chatbot_conversations', lazy=True))
    
    def __repr__(self):
        return f'<ChatbotConversation {self.id}>'
    
    def to_dict(self):
        """Convertir a diccionario"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'start_time': self.start_time.isoformat() if self.start_time else None,
            'end_time': self.end_time.isoformat() if self.end_time else None,
            'message_count': self.message_count,
            'average_sentiment': self.average_sentiment,
            'topics': self.topics,
            'user_satisfaction': self.user_satisfaction
        }

class ChatbotFeedback(db.Model):
    """Modelo para feedback del chatbot"""
    __tablename__ = 'chatbot_feedback'
    
    id = db.Column(db.Integer, primary_key=True)
    conversation_id = db.Column(db.String(100), db.ForeignKey('chatbot_conversations.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=True)
    rating = db.Column(db.Integer, nullable=False)  # 1-5
    feedback_type = db.Column(db.String(50), nullable=False)  # accuracy, helpfulness, speed, clarity, other
    comments = db.Column(db.Text, nullable=True)
    response_time = db.Column(db.Float, nullable=True)  # segundos
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relaciones
    conversation = db.relationship('ChatbotConversation', backref=db.backref('feedbacks', lazy=True))
    user = db.relationship('Usuario', backref=db.backref('chatbot_feedback', lazy=True))
    
    def __repr__(self):
        return f'<ChatbotFeedback {self.id}>'
    
    def to_dict(self):
        """Convertir a diccionario"""
        return {
            'id': self.id,
            'conversation_id': self.conversation_id,
            'user_id': self.user_id,
            'rating': self.rating,
            'feedback_type': self.feedback_type,
            'comments': self.comments,
            'response_time': self.response_time,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class ChatbotAnalytics(db.Model):
    """Modelo para analytics del chatbot"""
    __tablename__ = 'chatbot_analytics'
    
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Date, nullable=False, index=True)
    total_conversations = db.Column(db.Integer, default=0)
    total_messages = db.Column(db.Integer, default=0)
    average_response_time = db.Column(db.Float, default=0.0)
    average_sentiment = db.Column(db.Float, default=0.0)
    common_topics = db.Column(db.JSON, nullable=True)
    user_satisfaction_avg = db.Column(db.Float, nullable=True)
    unique_users = db.Column(db.Integer, default=0)
    peak_hour = db.Column(db.Integer, nullable=True)
    
    def __repr__(self):
        return f'<ChatbotAnalytics {self.date}>'
    
    def to_dict(self):
        """Convertir a diccionario"""
        return {
            'id': self.id,
            'date': self.date.isoformat() if self.date else None,
            'total_conversations': self.total_conversations,
            'total_messages': self.total_messages,
            'average_response_time': self.average_response_time,
            'average_sentiment': self.average_sentiment,
            'common_topics': self.common_topics,
            'user_satisfaction_avg': self.user_satisfaction_avg,
            'unique_users': self.unique_users,
            'peak_hour': self.peak_hour
        }

class ChatbotKnowledgeEntry(db.Model):
    """Entradas en la base de conocimiento del chatbot"""
    __tablename__ = 'chatbot_knowledge'
    
    id = db.Column(db.Integer, primary_key=True)
    category = db.Column(db.String(50), nullable=False, index=True)
    subcategory = db.Column(db.String(50), nullable=True)
    question = db.Column(db.String(500), nullable=False)
    answer = db.Column(db.Text, nullable=False)
    keywords = db.Column(db.JSON, nullable=True)
    usage_count = db.Column(db.Integer, default=0)
    last_used = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    priority = db.Column(db.Integer, default=1)  # 1-5, mayor = más importante
    
    def __repr__(self):
        return f'<ChatbotKnowledgeEntry {self.id}: {self.question[:50]}...>'
    
    def to_dict(self):
        """Convertir a diccionario"""
        return {
            'id': self.id,
            'category': self.category,
            'subcategory': self.subcategory,
            'question': self.question,
            'answer': self.answer,
            'keywords': self.keywords,
            'usage_count': self.usage_count,
            'last_used': self.last_used.isoformat() if self.last_used else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'is_active': self.is_active,
            'priority': self.priority
        }

class ChatbotUserProfile(db.Model):
    """Perfil de usuario para el chatbot"""
    __tablename__ = 'chatbot_user_profiles'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), unique=True, nullable=False)
    preferred_topics = db.Column(db.JSON, nullable=True)
    conversation_style = db.Column(db.String(50), default='balanced')  # concise, detailed, friendly, professional
    learning_preferences = db.Column(db.JSON, nullable=True)
    last_interaction = db.Column(db.DateTime, nullable=True)
    total_interactions = db.Column(db.Integer, default=0)
    average_sentiment = db.Column(db.Float, default=0.0)
    feedback_score = db.Column(db.Float, default=0.0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relaciones
    user = db.relationship('Usuario', backref=db.backref('chatbot_profile', uselist=False))
    
    def __repr__(self):
        return f'<ChatbotUserProfile {self.user_id}>'
    
    def to_dict(self):
        """Convertir a diccionario"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'preferred_topics': self.preferred_topics,
            'conversation_style': self.conversation_style,
            'learning_preferences': self.learning_preferences,
            'last_interaction': self.last_interaction.isoformat() if self.last_interaction else None,
            'total_interactions': self.total_interactions,
            'average_sentiment': self.average_sentiment,
            'feedback_score': self.feedback_score,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

# Funciones de utilidad
def init_chatbot_models(app):
    """Inicializar modelos del chatbot"""
    with app.app_context():
        db.create_all()
        print("✅ Modelos del chatbot inicializados")
        
        # Crear algunas entradas de conocimiento por defecto
        default_knowledge = [
            {
                'category': 'general',
                'question': '¿Qué es Uniagraria?',
                'answer': 'Uniagraria es una universidad dedicada a la formación de profesionales competentes con sentido humano y compromiso social.',
                'keywords': ['universidad', 'qué es', 'información']
            },
            {
                'category': 'courses',
                'question': '¿Cómo me inscribo en un curso?',
                'answer': 'Para inscribirte en un curso: 1. Ve al catálogo de cursos 2. Selecciona el curso 3. Haz clic en "Inscribirse" 4. Confirma la inscripción.',
                'keywords': ['inscribir', 'matricular', 'registrar', 'curso']
            },
            {
                'category': 'technical',
                'question': '¿Qué hago si no puedo acceder a la plataforma?',
                'answer': 'Si no puedes acceder: 1. Verifica tu conexión a internet 2. Limpia la caché del navegador 3. Intenta en otro navegador 4. Contacta a soporte técnico.',
                'keywords': ['acceso', 'login', 'entrar', 'problema']
            }
        ]
        
        for entry in default_knowledge:
            if not ChatbotKnowledgeEntry.query.filter_by(question=entry['question']).first():
                knowledge_entry = ChatbotKnowledgeEntry(**entry)
                db.session.add(knowledge_entry)
        
        db.session.commit()
        print(f"✅ {len(default_knowledge)} entradas de conocimiento creadas")

__all__ = [
    'ChatbotConversation',
    'ChatbotFeedback',
    'ChatbotAnalytics',
    'ChatbotKnowledgeEntry',
    'ChatbotUserProfile',
    'init_chatbot_models'
]