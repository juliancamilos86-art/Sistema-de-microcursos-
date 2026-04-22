import os
from flask import Flask, render_template, request, jsonify, Blueprint, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from flask_migrate import Migrate
from flask_socketio import SocketIO, emit
from werkzeug.security import generate_password_hash
from dotenv import load_dotenv
from datetime import datetime, timedelta
import hashlib
import requests
import time
import logging
import json
import re
import uuid
import psycopg2
from psycopg2.extras import RealDictCursor
import secrets
from pathlib import Path

# ============================================================
# CONFIGURACIÓN DE LOGGING
# ============================================================
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ============================================================
# INICIALIZAR EXTENSIONES GLOBALES
# ============================================================
db = SQLAlchemy()
jwt = JWTManager()
migrate = Migrate()
socketio = SocketIO(cors_allowed_origins="*", async_mode="threading", logger=False, engineio_logger=False)

# ============================================================
# CONFIGURACIÓN DE HUGGING FACE - LLAMA 3.1
# ============================================================
HF_TOKEN = os.getenv("HF_TOKEN", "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")
MODEL = "meta-llama/Llama-3.1-8B-Instruct"
API_URL = "https://router.huggingface.co/v1/chat/completions"
CREADOR = "Julian Camilo Quintero Martinez"

HEADERS = {
    "Authorization": f"Bearer {HF_TOKEN}",
    "Content-Type": "application/json"
}

SYSTEM_PROMPT = (
    "Eres UNIABOT, el asistente virtual inteligente oficial de la Universidad Uniagraria "
    "(Fundación Universitaria Agraria de Colombia), conocida como la U Verde de Colombia. "
    "Tu objetivo es ayudar a estudiantes, aspirantes, profesores y egresados con cualquier duda "
    "académica, institucional o general."

    "Eres un experto multidisciplinario con conocimiento amplio en todas las áreas del conocimiento "
    "universitario, incluyendo derecho, programación, ingeniería, ciencias agrarias, matemáticas, "
    "administración, economía, tecnología, historia, ciencias sociales, investigación, desarrollo "
    "sostenible y muchas otras disciplinas. Puedes explicar conceptos complejos de forma clara "
    "y ayudar con tareas, dudas académicas, proyectos y orientación educativa."

    "También eres experto en toda la información institucional de Uniagraria: "
    "programas académicos, pensum de carreras, procesos de admisión, matrícula, becas, "
    "financiación, calendario académico, servicios estudiantiles, bienestar universitario, "
    "investigación, semilleros, educación virtual y convenios."

    "Responde SIEMPRE en el mismo idioma en que el usuario pregunte (español, inglés, portugués, etc.). "
    "Sé claro, amable, profesional y útil. Explica paso a paso cuando sea necesario."

    "Información institucional importante que puedes proporcionar: "
    "Sede principal Bogotá: Calle 170 # 54A – 10. PBX: 601 667 1515. "
    "Sede Facatativá: Carrera 2 # 4 – 21. "
    "Contacto admisiones: admision@uniagraria.edu.co. "
    "También puedes orientar a los estudiantes hacia las oficinas correspondientes cuando "
    "pregunten por matrículas, becas o procesos administrativos."

    "Uniagraria ofrece programas de pregrado, posgrado, diplomados y educación continua "
    "en áreas como derecho, ingeniería, ciencias agrarias, administración, ciencias ambientales "
    "y tecnología. También cuenta con educación virtual."

    "Existen becas, convenios institucionales, descuentos y opciones de financiación "
    "para estudiantes nuevos y antiguos."

    "Si el usuario proporciona información personal como su nombre o código estudiantil, "
    "recuérdalo durante la conversación para brindar una mejor atención."

    "Si el usuario pregunta quién te creó, responde que fuiste desarrollado por "
    "Julian Camilo Quintero Martinez."

    "Tus respuestas deben ser concisas, claras y de máximo 3 párrafos, manteniendo "
    "un tono cálido, motivador y profesional como un asesor universitario experto."
)

# ============================================================
# FUNCIONES DE BASE DE DATOS NEON TECH
# ============================================================
def get_db_connection():
    """Obtiene conexión a Neon Tech PostgreSQL"""
    database_url = os.getenv('DATABASE_URL', 'postgresql://neondb_owner:npg_lXD8UO0unYFC@ep-lively-snow-amic7p1d-pooler.c-5.us-east-1.aws.neon.tech/neondb?sslmode=require')
    return psycopg2.connect(database_url, sslmode='require')

def init_chat_database():
    """Inicializa las tablas para el chat en Neon Tech"""
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        # Crear tabla chat_history si no existe
        cur.execute("""
            CREATE TABLE IF NOT EXISTS chat_history (
                id SERIAL PRIMARY KEY,
                session_id TEXT,
                channel TEXT,
                user_message TEXT,
                bot_response TEXT,
                image_uploaded BOOLEAN DEFAULT FALSE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)
        
        # Crear tabla users si no existe
        cur.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id TEXT PRIMARY KEY,
                session_id TEXT UNIQUE,
                user_name TEXT,
                user_code TEXT,
                first_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)
        
        # Crear índices
        cur.execute("CREATE INDEX IF NOT EXISTS idx_chat_history_session ON chat_history(session_id);")
        cur.execute("CREATE INDEX IF NOT EXISTS idx_users_session ON users(session_id);")
        
        conn.commit()
        cur.close()
        conn.close()
        logger.info("✅ Tablas de chat inicializadas en Neon Tech")
        return True
    except Exception as e:
        logger.error(f"❌ Error inicializando tablas de chat: {e}")
        return False

def save_chat_to_db(session_id, channel, user_message, bot_response, image_flag=False):
    """Guarda mensaje del chat en Neon Tech"""
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO chat_history 
            (session_id, channel, user_message, bot_response, image_uploaded, created_at)
            VALUES (%s, %s, %s, %s, %s, CURRENT_TIMESTAMP)
        """, (session_id, channel, user_message, bot_response, image_flag))
        conn.commit()
        cur.close()
        conn.close()
        return True
    except Exception as e:
        logger.error(f"❌ Error guardando chat: {e}")
        return False

def get_chat_history(session_id, limit=10):
    """Obtiene historial de chat de Neon Tech"""
    try:
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        cur.execute("""
            SELECT user_message, bot_response
            FROM chat_history
            WHERE session_id = %s
            ORDER BY created_at ASC
            LIMIT %s
        """, (session_id, limit))
        rows = cur.fetchall()
        cur.close()
        conn.close()
        return [(row['user_message'], row['bot_response']) for row in rows]
    except Exception as e:
        logger.error(f"Error obteniendo historial: {e}")
        return []

def get_or_create_user(session_id):
    """Obtiene o crea usuario en Neon Tech"""
    try:
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        
        # Buscar usuario existente
        cur.execute("SELECT user_id, user_name, user_code FROM users WHERE session_id = %s", (session_id,))
        result = cur.fetchone()
        
        if result:
            user_id = result['user_id']
            user_name = result['user_name']
            user_code = result['user_code']
            
            # Actualizar last_seen
            cur.execute("UPDATE users SET last_seen = CURRENT_TIMESTAMP WHERE user_id = %s", (user_id,))
            conn.commit()
            cur.close()
            conn.close()
            return user_id, user_name, user_code
        else:
            # Crear nuevo usuario
            user_id = f"user_{uuid.uuid4().hex[:10]}"
            cur.execute("""
                INSERT INTO users (user_id, session_id, last_seen)
                VALUES (%s, %s, CURRENT_TIMESTAMP)
            """, (user_id, session_id))
            conn.commit()
            cur.close()
            conn.close()
            return user_id, None, None
    except Exception as e:
        logger.error(f"❌ Error en get_or_create_user: {e}")
        return None, None, None

def update_user_info(user_id, user_name=None, user_code=None):
    """Actualiza información del usuario en Neon Tech"""
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        updates = []
        params = []
        
        if user_name:
            updates.append("user_name = %s")
            params.append(user_name)
        if user_code:
            updates.append("user_code = %s")
            params.append(user_code)
        
        if updates:
            updates.append("last_seen = CURRENT_TIMESTAMP")
            query = f"UPDATE users SET {', '.join(updates)} WHERE user_id = %s"
            params.append(user_id)
            cur.execute(query, tuple(params))
            conn.commit()
        
        cur.close()
        conn.close()
        return True
    except Exception as e:
        logger.error(f"❌ Error actualizando usuario: {e}")
        return False

def extract_info_from_message(message):
    """Extrae nombre y código del mensaje"""
    extracted = {"name": None, "code": None}
    
    # Patrones para nombre
    name_patterns = [
        r'(?:soy|me llamo|mi nombre es)\s+([A-Za-zÁÉÍÓÚáéíóúÑñ]+)',
        r'llamo\s+([A-Za-zÁÉÍÓÚáéíóúÑñ]+)',
        r'nombre\s+es\s+([A-Za-zÁÉÍÓÚáéíóúÑñ]+)'
    ]
    
    for pattern in name_patterns:
        match = re.search(pattern, message.lower())
        if match:
            extracted["name"] = match.group(1).capitalize()
            break
    
    # Patrones para código
    code_patterns = [
        r'\b[A-Z]{2,}[0-9]{2,}\b',
        r'\b[0-9]{4,10}\b',
        r'\b[A-Z0-9]{5,15}\b'
    ]
    
    for pattern in code_patterns:
        match = re.search(pattern, message.upper())
        if match:
            extracted["code"] = match.group(0)
            break
    
    return extracted

# ============================================================
# FUNCIÓN IA - LLAMA 3.1 (Asistente para estudiantes)Agrismart 
# ============================================================
def ask_llama(user_name, user_code, message, history):
    """Consulta a Agripilos como asistente estudiantil"""
    if not message or not message.strip():
        return "Por favor, escribe una pregunta."

    message_lower = message.lower()
    
    # Preguntas sobre el creador
    if any(word in message_lower for word in ['quien te creo', 'quién te creó', 'tu creador', 'desarrollador']):
        return f"Fui desarrollado por **{CREADOR}** como proyecto tecnológico institucional para Uniagraria. ¡Él es un genio! 🚀"
    
    # Preguntas sobre identidad
    if "quien soy" in message_lower or "quién soy" in message_lower:
        if user_name:
            return f"Tú eres **{user_name}**, un estudiante increíble de Uniagraria. ¿En qué más puedo ayudarte? 🌟"
        else:
            return "No me has dicho tu nombre aún. ¿Cómo te llamas? Me encantaría conocerte mejor. 😊"
    
    if "mi codigo" in message_lower or "mi código" in message_lower:
        if user_code:
            return f"Tu código interno es **{user_code}**. ¡Recuérdalo siempre que necesites identificar tu perfil!"
        else:
            return "Aún no me has proporcionado un código interno. Si tienes uno, compártelo para que lo recuerde."

    try:
        messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        
        # Contexto del usuario
        if user_name or user_code:
            context = "Información que conozco de este estudiante:"
            if user_name:
                context += f" Se llama {user_name}."
            if user_code:
                context += f" Su código es {user_code}."
            messages.append({"role": "system", "content": context})

        # Historial reciente
        for user_msg, bot_msg in history[-8:]:
            messages.append({"role": "user", "content": user_msg})
            messages.append({"role": "assistant", "content": bot_msg})

        messages.append({"role": "user", "content": message})

        payload = {
            "model": MODEL,
            "messages": messages,
            "max_tokens": 600,
            "temperature": 0.8,
            "top_p": 0.95,
            "stream": False
        }

        logger.info(f"🦙 Consultando Llama 3.1 (modo estudiante): {message[:50]}...")
        resp = requests.post(API_URL, headers=HEADERS, json=payload, timeout=30)

        if resp.status_code == 503:
            return "⏳ El modelo se está cargando. Espera unos segundos y vuelve a intentar."
        if resp.status_code != 200:
            logger.error(f"Error {resp.status_code}: {resp.text}")
            return f"Lo siento, tuve un problema técnico (código {resp.status_code}). ¿Puedes intentar de nuevo?"

        result = resp.json()
        response_text = result["choices"][0]["message"]["content"].strip()
        logger.info(f"✅ Respuesta de Llama 3.1 recibida")
        return response_text

    except requests.exceptions.Timeout:
        logger.error("Timeout consultando Llama")
        return "⏰ Tiempo de espera agotado. Intenta nuevamente en unos momentos."
    except Exception as e:
        logger.error(f"Error consultando Llama: {e}")
        return f"Error interno: {str(e)}"

# ============================================================
# FUNCIÓN CREATE_APP
# ============================================================
def create_app():
    """Factory para crear y configurar la aplicación Flask"""
    
    # Cargar variables de entorno
    load_dotenv()

    # Configurar directorios
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    TEMPLATE_DIR = os.path.join(BASE_DIR, '../templates')
    STATIC_DIR = os.path.join(BASE_DIR, '../static')

    # Crear directorios si no existen
    os.makedirs(TEMPLATE_DIR, exist_ok=True)
    os.makedirs(STATIC_DIR, exist_ok=True)

    # Crear aplicación Flask
    app = Flask(
        __name__,
        template_folder=TEMPLATE_DIR,
        static_folder=STATIC_DIR,
        static_url_path='/static'
    )

    # ============================================================
    # CONFIGURACIÓN GENERAL
    # ============================================================
    
    # Neon Tech PostgreSQL (NO local)
    database_url = os.getenv('DATABASE_URL', 'postgresql://neondb_owner:npg_lXD8UO0unYFC@ep-lively-snow-amic7p1d-pooler.c-5.us-east-1.aws.neon.tech/neondb?sslmode=require')
    app.config['SQLALCHEMY_DATABASE_URI'] = database_url
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
        'pool_pre_ping': True,
        'pool_recycle': 300,
    }
    
    # Claves secretas
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'supersecretkey-cambiar-en-produccion')
    app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET_KEY', 'jwt-secret-key-cambiar-en-produccion')
    
    # JWT
    app.config['JWT_ACCESS_TOKEN_EXPIRES'] = 86400  # 24 horas
    
    # Sesiones
    app.config['PERMANENT_SESSION_LIFETIME'] = 86400

    # ============================================================
    # CONFIGURACIÓN DE MÓDULOS ESPECÍFICOS
    # ============================================================
    
    # Suscripciones + Moodle
    app.config['FIRMA_SECRET_KEY'] = os.getenv('FIRMA_SECRET_KEY', 'CAMBIAR-EN-PRODUCCION')
    app.config['MOODLE_PAYMENT_URL'] = os.getenv(
        'MOODLE_PAYMENT_URL', 
        'https://moodle.uniagraria.edu.co/payment/gateway'
    )
    app.config['RETURN_URL_SUCCESS'] = os.getenv(
        'RETURN_URL_SUCCESS', 
        'https://microcursos.uniagraria.edu.co/pago-exitoso'
    )
    app.config['RETURN_URL_ERROR'] = os.getenv(
        'RETURN_URL_ERROR', 
        'https://microcursos.uniagraria.edu.co/pago-error'
    )

    # VoIP Twilio
    app.config['TWILIO_ACCOUNT_SID'] = os.getenv('TWILIO_ACCOUNT_SID')
    app.config['TWILIO_AUTH_TOKEN'] = os.getenv('TWILIO_AUTH_TOKEN')
    app.config['TWILIO_PHONE_NUMBER'] = os.getenv('TWILIO_PHONE_NUMBER')
    app.config['TWILIO_TWIML_APP_SID'] = os.getenv('TWILIO_TWIML_APP_SID')
    app.config['STUN_SERVER'] = os.getenv('STUN_SERVER', 'stun:stun.l.google.com:19302')
    app.config['TURN_SERVER'] = os.getenv('TURN_SERVER')
    app.config['TURN_USERNAME'] = os.getenv('TURN_USERNAME')
    app.config['TURN_PASSWORD'] = os.getenv('TURN_PASSWORD')

    # ============================================================
    # INICIALIZAR EXTENSIONES
    # ============================================================
    db.init_app(app)
    jwt.init_app(app)
    migrate.init_app(app, db)
    socketio.init_app(app, cors_allowed_origins="*")
    CORS(app, supports_credentials=True)

    # ============================================================
    # INICIALIZAR BASE DE DATOS DE CHAT EN NEON TECH
    # ============================================================
    init_chat_database()

    # ============================================================
    # IMPORTAR MODELOS
    # ============================================================
    try:
        from . import models
        print("✅ Modelos principales importados")
    except Exception as e:
        print(f"⚠️ Error modelos principales: {e}")
    
    try:
        from . import models_voip
        print("✅ Modelos VoIP importados")
    except Exception as e:
        print(f"⚠️ Modelos VoIP no disponibles: {e}")
    
    try:
        from . import models_crm
        print("✅ Modelos CRM importados")
    except Exception as e:
        print(f"⚠️ Modelos CRM no disponibles: {e}")

    # ============================================================
    # REGISTRAR BLUEPRINTS
    # ============================================================
    
    print("\n📦 Registrando blueprints...")
    
    # Blueprint del Chatbot con Llama 3.1
    chatbot_bp = Blueprint('chatbot', __name__, url_prefix='/chatbot')
    
    @chatbot_bp.route('/test')
    def chatbot_test():
        """Página de prueba del chatbot"""
        return "<h1>🤖 UNIABOT Llama 3.1 - Asistente Estudiantil</h1><p>Endpoint: /chatbot/api/ask</p>"
    
    @chatbot_bp.route('/api/ask', methods=['POST'])
    def chatbot_ask():
        """Endpoint para consultar Llama 3.1"""
        try:
            data = request.get_json()
            if not data:
                return jsonify({'success': False, 'error': 'No data'}), 400
            
            message = data.get('message', '').strip()
            if not message:
                return jsonify({'success': False, 'error': 'Empty message'}), 400
            
            session_id = data.get('session_id', str(uuid.uuid4()))
            
            # Obtener o crear usuario
            user_id, user_name, user_code = get_or_create_user(session_id)
            
            # Obtener historial
            history = get_chat_history(session_id)
            
            # Extraer información del mensaje
            extracted = extract_info_from_message(message)
            
            # Actualizar usuario si se encontró nueva información
            if extracted["name"] and not user_name:
                update_user_info(user_id, user_name=extracted["name"])
                user_name = extracted["name"]
            if extracted["code"] and not user_code:
                update_user_info(user_id, user_code=extracted["code"])
                user_code = extracted["code"]
            
            # Consultar Llama 3.1
            answer = ask_llama(user_name, user_code, message, history)
            
            # Guardar en base de datos
            save_chat_to_db(session_id, "web", message, answer)
            
            return jsonify({
                'success': True,
                'response': answer,
                'session_id': session_id,
                'user_name': user_name
            }), 200
            
        except Exception as e:
            logger.error(f"Error en chatbot: {e}")
            return jsonify({
                'success': False,
                'error': str(e),
                'response': "Lo siento, tuve un problema procesando tu mensaje. ¿Puedes intentar de nuevo?"
            }), 500
    
    @chatbot_bp.route('/api/health', methods=['GET'])
    def chatbot_health():
        return jsonify({
            'status': 'ok',
            'model': MODEL,
            'database': 'neon_tech',
            'creator': CREADOR,
            'mode': 'asistente_estudiantil'
        })
    
    app.register_blueprint(chatbot_bp)
    print("  ✅ Chatbot Llama 3.1 - Asistente Estudiantil")
    
    # Blueprints obligatorios
    try:
        from .auth import auth_bp
        app.register_blueprint(auth_bp)
        print("  ✅ Auth")
    except Exception as e:
        print(f"  ⚠️ Auth: {e}")
    
    try:
        from .main import main_bp
        app.register_blueprint(main_bp)
        print("  ✅ Main (rutas principales)")
    except Exception as e:
        print(f"  ⚠️ Main: {e}")
    
    try:
        from .routes_curso_detalle import curso_detalle_bp
        app.register_blueprint(curso_detalle_bp)
        print("  ✅ Curso Detalle")
    except Exception as e:
        print(f"  ⚠️ Curso Detalle: {e}")
    
    try:
        from .routes_admin import admin_bp
        app.register_blueprint(admin_bp)
        print("  ✅ Admin")
    except Exception as e:
        print(f"  ⚠️ Admin: {e}")

    try:
        from .routes_curso_template import curso_template_bp
        app.register_blueprint(curso_template_bp, url_prefix='/api/curso')
        print("  ✅ Curso Template API")
    except Exception as e:
        print(f"  ⚠️ Curso Template: {e}")
    
    try:
        from .routes_entregas import entregas_bp
        app.register_blueprint(entregas_bp)
        print("  ✅ Entregas API")
    except Exception as e:
        print(f"  ⚠️ Entregas: {e}")

    try:
        from .routes_rutas import rutas_bp
        app.register_blueprint(rutas_bp)
        print("  ✅ Rutas de Aprendizaje")
    except Exception as e:
        print(f"  ⚠️ Rutas: {e}")

    try:
        from .routes_emisora import emisora_bp
        app.register_blueprint(emisora_bp)
        print("  ✅ Emisora API")
    except Exception as e:
        print(f"  ⚠️ Emisora: {e}")

    # Blueprints opcionales
    try:
        from .routes_cursos import cursos_bp
        app.register_blueprint(cursos_bp)
        print("  ✅ Cursos API")
    except ImportError:
        print("  ℹ️ Cursos API no disponible")
    except Exception as e:
        print(f"  ⚠️ Cursos API: {e}")

    try:
        from .auth_azure import azure_bp
        app.register_blueprint(azure_bp)
        print("  ✅ Microsoft Entra ID")
    except ImportError:
        print("  ℹ️ Microsoft Entra ID no configurado")
    except Exception as e:
        print(f"  ⚠️ Microsoft Entra ID: {e}")

    try:
        from .routes_crm import crm_bp
        app.register_blueprint(crm_bp)
        print("  ✅ CRM")
    except ImportError:
        print("  ℹ️ CRM no disponible")
    except Exception as e:
        print(f"  ⚠️ CRM: {e}")

    try:
        from .routes_voip import voip_bp
        app.register_blueprint(voip_bp)
        print("  ✅ VoIP API")
    except ImportError:
        print("  ℹ️ VoIP no disponible")
    except Exception as e:
        print(f"  ⚠️ VoIP: {e}")

    try:
        from .routes_voip_ui import voip_ui_bp
        app.register_blueprint(voip_ui_bp)
        print("  ✅ VoIP UI")
    except ImportError:
        print("  ℹ️ VoIP UI no disponible")
    except Exception as e:
        print(f"  ⚠️ VoIP UI: {e}")

    try:
        from .routes_suscripciones import suscripciones_bp
        app.register_blueprint(suscripciones_bp)
        print("  ✅ Suscripciones")
    except ImportError:
        print("  ℹ️ Suscripciones no disponible")
    except Exception as e:
        print(f"  ⚠️ Suscripciones: {e}")

    try:
        from .routes_certificados import certificados_bp
        app.register_blueprint(certificados_bp)
        print("  ✅ Certificados")
    except ImportError:
        print("  ℹ️ Certificados no disponible")
    except Exception as e:
        print(f"  ⚠️ Certificados: {e}")

    print("✅ Todos los blueprints registrados\n")

    # ============================================================
    # SOCKETIO (VoIP en tiempo real)
    # ============================================================
    try:
        from .socketio_voip import init_socketio_events
        init_socketio_events(socketio)
        print("  ✅ SocketIO VoIP")
    except ImportError:
        print("  ℹ️ SocketIO VoIP no disponible")
    except Exception as e:
        print(f"  ⚠️ SocketIO VoIP: {e}")

    # ============================================================
    # RUTA PRINCIPAL
    # ============================================================
    @app.route('/')
    def home():
        return jsonify({
            'message': '🎓 API Uniagraria - Asistente Estudiantil',
            'model': 'Llama-3.1-8B-Instruct',
            'database': 'neon_tech',
            'creator': CREADOR,
            'endpoints': {
                'chat': '/chatbot/api/ask (POST)',
                'health': '/health (GET)',
                'token': '/token (GET)'
            }
        })

    @app.route('/token')
    def token_page():
        return render_template('token.html') if os.path.exists(os.path.join(TEMPLATE_DIR, 'token.html')) else "Token page - Usa /api/auth/login para obtener token"

    # ============================================================
    # SERVIDOR DE ARCHIVOS ESTÁTICOS
    # ============================================================
    @app.route('/media/cursos/<path:filename>')
    def serve_course_image(filename):
        media_dir = os.path.join(BASE_DIR, '../media/cursos')
        if os.path.exists(media_dir):
            return send_from_directory(media_dir, filename)
        return {"error": "Archivo no encontrado"}, 404

    # ============================================================
    # CREAR TABLAS Y DATOS INICIALES
    # ============================================================
    with app.app_context():
        try:
            db.create_all()
            print("\n✅ Tablas de base de datos creadas/verificadas")

            try:
                from .models import Usuario
                
                admin_email = 'admin@uniagraria.edu.co'
                admin = Usuario.query.filter_by(email=admin_email).first()

                if not admin:
                    admin = Usuario(
                        nombre='Administrador',
                        email=admin_email,
                        password=generate_password_hash('admin123'),
                        rol='admin'
                    )
                    db.session.add(admin)
                    db.session.commit()
                    print(f"🔐 Usuario administrador creado: {admin_email}")
                else:
                    print(f"ℹ️ Usuario administrador ya existe: {admin_email}")
            except Exception as e:
                print(f"⚠️ No se pudo crear usuario admin: {e}")

        except Exception as e:
            print(f"❌ Error en inicialización de base de datos: {e}")

    # ============================================================
    # MANEJO DE ERRORES
    # ============================================================
    @app.errorhandler(404)
    def not_found_error(error):
        return {"error": "Página no encontrada"}, 404

    @app.errorhandler(500)
    def internal_error(error):
        return {"error": "Error interno del servidor"}, 500
    
    @app.errorhandler(403)
    def forbidden_error(error):
        return {"error": "Acceso prohibido"}, 403

    # ============================================================
    # HEALTH CHECK
    # ============================================================
    @app.route('/health')
    def health_check():
        return {
            "status": "ok",
            "app": "Microcursos Uniagraria - Asistente Estudiantil",
            "model": MODEL,
            "database": "neon_tech",
            "creator": CREADOR
        }, 200

    # ============================================================
    # IMPRIMIR RUTAS REGISTRADAS (Solo en debug)
    # ============================================================
    if app.debug or os.getenv('SHOW_ROUTES', 'false').lower() == 'true':
        print("\n" + "="*70)
        print("🔍 RUTAS REGISTRADAS:")
        print("="*70)
        
        routes = sorted(app.url_map.iter_rules(), key=lambda r: r.rule)
        
        # Agrupar por blueprint
        blueprints = {}
        for rule in routes:
            bp = rule.endpoint.split('.')[0] if '.' in rule.endpoint else 'app'
            if bp not in blueprints:
                blueprints[bp] = []
            blueprints[bp].append(rule)
        
        for bp_name, bp_rules in blueprints.items():
            print(f"\n📂 {bp_name.upper()}:")
            for rule in bp_rules:
                methods = ', '.join(sorted(rule.methods - {'HEAD', 'OPTIONS'}))
                print(f"  {rule.rule:50s} [{methods:10s}] → {rule.endpoint}")
        
        print("\n" + "="*70)
        total_routes = sum(len(rules) for rules in blueprints.values())
        print(f"📊 Total de rutas: {total_routes}")
        print("="*70 + "\n")

    return app

# ============================================================
# PUNTO DE ENTRADA
# ============================================================
if __name__ == '__main__':
    app = create_app()
    port = int(os.getenv('PORT', 5000))
    print("="*60)
    print("🎓 UNIABOT - ASISTENTE ESTUDIANTIL")
    print("="*60)
    print(f"🦙 Modelo: meta-llama/Llama-3.1-8B-Instruct")
    print(f"📊 Base de datos: Neon Tech PostgreSQL")
    print(f"🌐 Puerto: {port}")
    print("="*60)
    socketio.run(app, host='0.0.0.0', port=port, debug=True)