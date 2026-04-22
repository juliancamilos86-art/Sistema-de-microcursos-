"""
Script para migrar e inicializar el CRM
Ejecutar: python migrate_crm.py
"""
from api import create_app, db
from api.models_crm import (
    Lead, ActividadCRM, Pipeline, Oportunidad,
    ConversacionBot, IntentBot, ConfiguracionBot,
    WhatsAppMensaje
)
from datetime import datetime, timedelta
import json

def crear_estados_pipeline():
    """Crear estados predefinidos del pipeline"""
    estados = [
        {
            'nombre': 'Nuevo Lead',
            'descripcion': 'Lead recién captado, sin contactar',
            'orden': 1,
            'color': '#95a5a6',
            'es_final': False
        },
        {
            'nombre': 'Contactado',
            'descripcion': 'Primer contacto realizado',
            'orden': 2,
            'color': '#3498db',
            'es_final': False
        },
        {
            'nombre': 'Calificado',
            'descripcion': 'Lead calificado, muestra interés',
            'orden': 3,
            'color': '#9b59b6',
            'es_final': False
        },
        {
            'nombre': 'Propuesta Enviada',
            'descripcion': 'Información de cursos y precios enviada',
            'orden': 4,
            'color': '#e67e22',
            'es_final': False
        },
        {
            'nombre': 'Negociación',
            'descripcion': 'En proceso de decisión',
            'orden': 5,
            'color': '#f39c12',
            'es_final': False
        },
        {
            'nombre': 'Inscrito',
            'descripcion': 'Lead convertido en estudiante',
            'orden': 6,
            'color': '#27ae60',
            'es_final': True,
            'tipo_final': 'ganado'
        },
        {
            'nombre': 'Perdido',
            'descripcion': 'No concretó la inscripción',
            'orden': 7,
            'color': '#e74c3c',
            'es_final': True,
            'tipo_final': 'perdido'
        }
    ]
    
    for estado_data in estados:
        estado = Pipeline.query.filter_by(nombre=estado_data['nombre']).first()
        if not estado:
            estado = Pipeline(**estado_data)
            db.session.add(estado)
            print(f"✓ Estado creado: {estado_data['nombre']}")
    
    db.session.commit()
    print("\n✓ Estados del pipeline creados exitosamente")


def crear_intents_bot():
    """Crear intenciones predefinidas del bot"""
    intents = [
        {
            'nombre': 'saludo',
            'descripcion': 'Usuario saluda al bot',
            'patrones': [
                'hola', 'buenos días', 'buenas tardes', 'buenas noches',
                'hi', 'hello', 'hey', 'que tal'
            ],
            'respuestas': [
                '¡Hola! 👋 Soy el asistente virtual de Microcursos Uniagraria. ¿En qué puedo ayudarte?',
                '¡Bienvenido! 😊 Soy tu asistente de cursos. ¿Qué te gustaría saber?'
            ],
            'accion': 'mostrar_menu_principal'
        },
        {
            'nombre': 'consulta_cursos',
            'descripcion': 'Usuario pregunta por cursos disponibles',
            'patrones': [
                'que cursos tienen', 'cursos disponibles', 'ver cursos',
                'quiero estudiar', 'que puedo aprender', 'catalogo de cursos',
                'mostrar cursos', 'lista de cursos'
            ],
            'respuestas': [
                'Tenemos varios cursos disponibles en diferentes modalidades:\n\n📚 *Modalidad Básica*\n📚 *Modalidad Continuada*\n📚 *Modalidad Homologable*\n\n¿Sobre cuál modalidad quieres información?',
                'Contamos con cursos en 3 modalidades:\n1️⃣ Básica\n2️⃣ Continuada\n3️⃣ Homologable\n\n¿Cuál te interesa conocer?'
            ],
            'requiere_datos': ['modalidad_interes'],
            'accion': 'listar_cursos'
        },
        {
            'nombre': 'consulta_precios',
            'descripcion': 'Usuario pregunta por precios',
            'patrones': [
                'cuanto cuesta', 'precio', 'precios', 'costo',
                'cuanto vale', 'valor', 'tarifas', 'planes'
            ],
            'respuestas': [
                'Nuestros planes de suscripción son:\n\n💰 *Básica*: Acceso a cursos introductorios\n💰 *Continuada*: Cursos avanzados y certificación\n💰 *Homologable*: Cursos con validez académica\n\n¿Quieres información detallada de alguna modalidad?'
            ],
            'accion': 'mostrar_precios'
        },
        {
            'nombre': 'inscripcion',
            'descripcion': 'Usuario quiere inscribirse',
            'patrones': [
                'quiero inscribirme', 'inscripcion', 'registrarme',
                'como me inscribo', 'quiero estudiar', 'matricula',
                'como empiezo', 'unirme'
            ],
            'respuestas': [
                '¡Excelente decisión! 🎉 Para inscribirte necesito algunos datos:\n\n📝 Nombre completo\n📧 Email\n📱 Teléfono\n\n¿Me los puedes proporcionar?'
            ],
            'requiere_datos': ['nombre', 'email', 'telefono'],
            'accion': 'crear_lead_inscripcion'
        },
        {
            'nombre': 'hablar_asesor',
            'descripcion': 'Usuario quiere hablar con una persona',
            'patrones': [
                'hablar con alguien', 'asesor', 'persona',
                'representante', 'humano', 'agente', 'ayuda'
            ],
            'respuestas': [
                'Claro, te voy a conectar con uno de nuestros asesores. 👨‍💼\n\n¿Cuál es tu nombre y número de contacto para que te llamen?'
            ],
            'requiere_datos': ['nombre', 'telefono'],
            'accion': 'transferir_humano'
        },
        {
            'nombre': 'estado_inscripcion',
            'descripcion': 'Usuario consulta estado de inscripción',
            'patrones': [
                'estado de mi inscripcion', 'mi inscripcion',
                'ya me inscribi', 'estado cuenta', 'mi cuenta'
            ],
            'respuestas': [
                'Para consultar tu estado, necesito tu email o número de teléfono registrado.'
            ],
            'requiere_datos': ['email_o_telefono'],
            'accion': 'consultar_estado'
        },
        {
            'nombre': 'despedida',
            'descripcion': 'Usuario se despide',
            'patrones': [
                'gracias', 'adios', 'chao', 'hasta luego',
                'nos vemos', 'bye', 'muchas gracias'
            ],
            'respuestas': [
                '¡Hasta pronto! 👋 Si necesitas algo más, aquí estaré. ¡Éxitos en tu aprendizaje! 📚',
                '¡Que tengas un excelente día! 😊 Recuerda que puedes escribirme cuando quieras.'
            ],
            'accion': 'finalizar_conversacion'
        },
        {
            'nombre': 'no_entendido',
            'descripcion': 'Bot no entiende la consulta',
            'patrones': [],
            'respuestas': [
                'Disculpa, no entendí bien tu consulta. 🤔\n\nPuedo ayudarte con:\n1️⃣ Información de cursos\n2️⃣ Precios y planes\n3️⃣ Inscripciones\n4️⃣ Hablar con un asesor\n\n¿Qué opción te interesa?'
            ],
            'accion': 'mostrar_menu_principal'
        }
    ]
    
    for intent_data in intents:
        intent = IntentBot.query.filter_by(nombre=intent_data['nombre']).first()
        if not intent:
            intent = IntentBot(
                nombre=intent_data['nombre'],
                descripcion=intent_data['descripcion'],
                patrones=json.dumps(intent_data['patrones']),
                respuestas=json.dumps(intent_data['respuestas']),
                requiere_datos=json.dumps(intent_data.get('requiere_datos', [])),
                accion=intent_data['accion']
            )
            db.session.add(intent)
            print(f"✓ Intent creado: {intent_data['nombre']}")
    
    db.session.commit()
    print("\n✓ Intents del bot creados exitosamente")


def crear_configuracion_bot():
    """Crear configuración inicial del bot"""
    configs = [
        {
            'clave': 'bot_nombre',
            'valor': 'Asistente Uniagraria',
            'tipo': 'texto',
            'descripcion': 'Nombre del bot',
            'categoria': 'general'
        },
        {
            'clave': 'bot_activo',
            'valor': 'true',
            'tipo': 'boolean',
            'descripcion': 'Bot activado/desactivado',
            'categoria': 'general'
        },
        {
            'clave': 'mensaje_bienvenida',
            'valor': '¡Hola! 👋 Bienvenido a Microcursos Uniagraria. Soy tu asistente virtual.\n\n¿En qué puedo ayudarte hoy?',
            'tipo': 'texto',
            'descripcion': 'Mensaje inicial del bot',
            'categoria': 'respuestas'
        },
        {
            'clave': 'mensaje_fuera_horario',
            'valor': 'Gracias por contactarnos. 🕐 Nuestro horario de atención es de lunes a viernes de 8am a 6pm.\n\nDéjanos tu consulta y te responderemos en cuanto iniciemos labores.',
            'tipo': 'texto',
            'descripcion': 'Mensaje fuera de horario',
            'categoria': 'respuestas'
        },
        {
            'clave': 'horario_inicio',
            'valor': '08:00',
            'tipo': 'texto',
            'descripcion': 'Hora de inicio atención',
            'categoria': 'general'
        },
        {
            'clave': 'horario_fin',
            'valor': '18:00',
            'tipo': 'texto',
            'descripcion': 'Hora de fin atención',
            'categoria': 'general'
        },
        {
            'clave': 'dias_laborales',
            'valor': '1,2,3,4,5',
            'tipo': 'texto',
            'descripcion': 'Días laborales (1=Lunes, 7=Domingo)',
            'categoria': 'general'
        },
        {
            'clave': 'umbral_transferencia',
            'valor': '0.3',
            'tipo': 'numero',
            'descripcion': 'Umbral de confianza para transferir a humano (0-1)',
            'categoria': 'general'
        },
        {
            'clave': 'whatsapp_activo',
            'valor': 'true',
            'tipo': 'boolean',
            'descripcion': 'Bot de WhatsApp activo',
            'categoria': 'whatsapp'
        },
        {
            'clave': 'web_chat_activo',
            'valor': 'true',
            'tipo': 'boolean',
            'descripcion': 'Chat web activo',
            'categoria': 'web'
        }
    ]
    
    for config_data in configs:
        config = ConfiguracionBot.query.filter_by(clave=config_data['clave']).first()
        if not config:
            config = ConfiguracionBot(**config_data)
            db.session.add(config)
            print(f"✓ Configuración creada: {config_data['clave']}")
    
    db.session.commit()
    print("\n✓ Configuración del bot creada exitosamente")


def crear_datos_demo():
    """Crear datos de demostración"""
    from api.models import Usuario, Curso
    
    # Verificar si ya hay leads
    if Lead.query.count() > 0:
        print("\n⚠️  Ya existen datos de demostración")
        return
    
    # Obtener usuario admin (debería existir)
    admin = Usuario.query.filter_by(rol='admin').first()
    if not admin:
        print("\n⚠️  No se encontró usuario admin. Crea uno primero.")
        return
    
    # Obtener algunos cursos
    cursos = Curso.query.limit(3).all()
    
    # Crear leads de demostración
    leads_demo = [
        {
            'nombre': 'María García',
            'email': 'maria.garcia@email.com',
            'telefono': '+573001234567',
            'whatsapp': '+573001234567',
            'origen': 'web',
            'estado': 'nuevo',
            'modalidad_interes': 'basica',
            'curso_interes_id': cursos[0].id if cursos else None,
            'notas': 'Interesada en cursos de tecnología'
        },
        {
            'nombre': 'Carlos Rodríguez',
            'email': 'carlos.r@email.com',
            'telefono': '+573009876543',
            'origen': 'whatsapp',
            'estado': 'contactado',
            'modalidad_interes': 'continuada',
            'temperatura': 'tibio',
            'asignado_a': admin.id
        },
        {
            'nombre': 'Ana Martínez',
            'email': 'ana.martinez@email.com',
            'telefono': '+573005555555',
            'whatsapp': '+573005555555',
            'origen': 'llamada',
            'estado': 'interesado',
            'modalidad_interes': 'homologable',
            'temperatura': 'caliente',
            'presupuesto_estimado': 200000,
            'asignado_a': admin.id
        }
    ]
    
    for lead_data in leads_demo:
        lead = Lead(**lead_data)
        lead.calcular_score()
        db.session.add(lead)
    
    db.session.commit()
    print("\n✓ Leads de demostración creados")
    
    # Crear actividades de ejemplo
    lead_carlos = Lead.query.filter_by(email='carlos.r@email.com').first()
    if lead_carlos:
        actividad = ActividadCRM(
            lead_id=lead_carlos.id,
            tipo='llamada',
            subtipo='saliente',
            asunto='Primera llamada de contacto',
            descripcion='Cliente interesado en cursos de marketing digital',
            resultado='interesado',
            duracion_minutos=10,
            creado_por_id=admin.id
        )
        db.session.add(actividad)
        db.session.commit()
        print("✓ Actividad de ejemplo creada")


def main():
    """Función principal de migración"""
    print("\n" + "="*60)
    print("     MIGRACIÓN CRM + BOT - MICROCURSOS UNIAGRARIA")
    print("="*60 + "\n")
    
    app = create_app()
    
    with app.app_context():
        try:
            print("📊 Creando tablas del CRM...")
            db.create_all()
            print("✓ Tablas creadas exitosamente\n")
            
            print("🎯 Creando estados del pipeline...")
            crear_estados_pipeline()
            
            print("\n🤖 Configurando intents del bot...")
            crear_intents_bot()
            
            print("\n⚙️  Creando configuración del bot...")
            crear_configuracion_bot()
            
            print("\n📝 Creando datos de demostración...")
            crear_datos_demo()
            
            print("\n" + "="*60)
            print("✅ ¡MIGRACIÓN COMPLETADA EXITOSAMENTE!")
            print("="*60)
            print("\n📌 Próximos pasos:")
            print("1. Actualizar api/__init__.py para importar models_crm")
            print("2. Crear las rutas del CRM (routes_crm.py)")
            print("3. Implementar el servicio del bot (bot_service.py)")
            print("4. Configurar webhook de WhatsApp en Twilio")
            print("\n")
            
        except Exception as e:
            print(f"\n❌ Error durante la migración: {str(e)}")
            import traceback
            traceback.print_exc()


if __name__ == '__main__':
    main()