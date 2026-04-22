from flask import Blueprint, jsonify, request, render_template
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime
from . import db
from .models import EmisoraPrograma, EmisoraPregunta, EmisoraParticipante, Usuario

emisora_bp = Blueprint('emisora_bp', __name__)

# =====================================================
# 🔹 UTILIDADES
# =====================================================
def get_usuario_id():
    identidad = get_jwt_identity()
    if isinstance(identidad, dict):
        return identidad.get('id', identidad)
    return identidad

def get_current_user():
    usuario_id = get_usuario_id()
    return Usuario.query.get(usuario_id)

def programa_a_dict(programa):
    """Convertir programa a diccionario"""
    return {
        'id': programa.id,
        'nombre': programa.nombre,
        'descripcion': programa.descripcion,
        'icono': programa.icono,
        'color': programa.color,
        'dias_semana': programa.dias_semana,
        'hora_inicio': programa.hora_inicio,
        'hora_fin': programa.hora_fin,
        'categoria': programa.categoria,
        'permite_preguntas': bool(programa.permite_preguntas),
        'permite_participacion': bool(programa.permite_participacion),
        'youtube_url': programa.youtube_url,
        'youtube_id': programa.youtube_id if hasattr(programa, 'youtube_id') else None,
        'activo': bool(programa.activo),
        'orden': programa.orden
    }

# =====================================================
# 🔹 RUTAS HTML
# =====================================================

@emisora_bp.route("/emisora")
def emisora_page():
    """Página principal de la emisora"""
    return render_template("emisora/index.html")

@emisora_bp.route("/emisora/en-vivo")
def emisora_en_vivo_page():
    """Transmisión en vivo por YouTube"""
    return render_template("emisora/en_vivo.html")

@emisora_bp.route("/emisora/participacion")
@jwt_required(optional=True)  # Permite acceso público pero también verifica JWT si existe
def emisora_participacion_page():
    """Participar en programas"""
    # Verificar si hay usuario autenticado
    current_user = get_jwt_identity()
    
    return render_template("emisora/participacion.html", 
                         usuario_autenticado=current_user is not None)

# =====================================================
# 🔹 API - PROGRAMAS Y YOUTUBE
# =====================================================

@emisora_bp.route("/api/emisora/programas", methods=["GET"])
def get_programas():
    """Obtener todos los programas"""
    try:
        programas = EmisoraPrograma.query.filter_by(activo=True).order_by(EmisoraPrograma.orden).all()
        
        if not programas:
            # Si no hay programas, crear datos de ejemplo
            programas = init_programas_ejemplo()
        
        return jsonify({
            'success': True,
            'programas': [programa_a_dict(p) for p in programas]
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

def init_programas_ejemplo():
    """Inicializar programas de ejemplo si no existen"""
    try:
        programas_data = [
            {
                'nombre': 'Aprende con la U',
                'descripcion': 'Consultas públicas sobre: Lunes: Ingeniería Civil, Miércoles: Ingeniería Mecatrónica, Viernes: Derecho',
                'icono': 'fas fa-graduation-cap',
                'color': '#4ecdc4',
                'dias_semana': 'Lunes,Martes,Miércoles,Jueves,Viernes,Sábado,Domingo',  # TODOS los días
                'hora_inicio': '00:00',  # Desde medianoche
                'hora_fin': '23:59',     # Hasta casi medianoche
                'categoria': 'Educativo',
                'permite_preguntas': True,
                'permite_participacion': False,
                'youtube_url': 'https://www.youtube.com/live/gVmEj4vW5M4',
                'activo': True,
                'orden': 1
            },
            {
                'nombre': 'Para Ti',
                'descripcion': 'Reflexiones con el Padre Ángel. Frases e invitación a la reflexión diaria.',
                'icono': 'fas fa-heart',
                'color': '#ff6b6b',
                'dias_semana': 'Lunes,Martes,Miércoles,Jueves,Viernes,Sábado,Domingo',
                'hora_inicio': '08:00',
                'hora_fin': '08:05',
                'categoria': 'Espiritual',
                'permite_preguntas': False,
                'permite_participacion': False,
                'youtube_url': 'https://www.youtube.com/live/jfKfPfyJRdk',
                'activo': True,
                'orden': 2
            },
            {
                'nombre': 'MyM (Mitos y Más)',
                'descripcion': 'Conducido por "Las Marthas". Temas generales, diversidad, mitos y leyendas.',
                'icono': 'fas fa-comments',
                'color': '#ff8e53',
                'dias_semana': 'Lunes,Martes,Miércoles,Jueves,Viernes,Sábado,Domingo',
                'hora_inicio': '20:00',
                'hora_fin': '21:00',
                'categoria': 'Entretenimiento',
                'permite_preguntas': False,
                'permite_participacion': False,
                'youtube_url': 'https://www.youtube.com/live/jfKfPfyJRdk',
                'activo': True,
                'orden': 3
            },
            {
                'nombre': 'Cantares y Sueños',
                'descripcion': 'Espacio estudiantil. Emprendimientos, poesías, canciones, talento universitario.',
                'icono': 'fas fa-music',
                'color': '#9d4edd',
                'dias_semana': 'Lunes,Martes,Miércoles,Jueves,Viernes,Sábado,Domingo',
                'hora_inicio': '09:00',
                'hora_fin': '11:00',
                'categoria': 'Estudiantil',
                'permite_preguntas': False,
                'permite_participacion': True,
                'youtube_url': 'https://www.youtube.com/live/jfKfPfyJRdk',
                'activo': True,
                'orden': 4
            },
            {
                'nombre': 'Hora de Hablar',
                'descripcion': 'Actualidad nacional e internacional. Análisis y debate de temas de interés global.',
                'icono': 'fas fa-globe-americas',
                'color': '#00bbf9',
                'dias_semana': 'Lunes,Martes,Miércoles,Jueves,Viernes,Sábado,Domingo',
                'hora_inicio': '08:00',
                'hora_fin': '10:00',
                'categoria': 'Informativo',
                'permite_preguntas': True,
                'permite_participacion': False,
                'youtube_url': 'https://www.youtube.com/live/jfKfPfyJRdk',
                'activo': True,
                'orden': 5
            },
            {
                'nombre': 'Espacios Musicales',
                'descripcion': 'Variedad musical para todos. Lunes: Rock, Martes: Reguetón, Jueves: Baladas, Viernes: Salsa, Sábado: Música Colombiana.',
                'icono': 'fas fa-headphones-alt',
                'color': '#ffd166',
                'dias_semana': 'Lunes,Martes,Miércoles,Jueves,Viernes,Sábado,Domingo',
                'hora_inicio': '20:00',
                'hora_fin': '22:00',
                'categoria': 'Musical',
                'permite_preguntas': False,
                'permite_participacion': False,
                'youtube_url': 'https://www.youtube.com/live/jfKfPfyJRdk',
                'activo': True,
                'orden': 6
            }
        ]
        
        programas = []
        for data in programas_data:
            # Verificar si ya existe
            existe = EmisoraPrograma.query.filter_by(nombre=data['nombre']).first()
            if not existe:
                programa = EmisoraPrograma(**data)
                db.session.add(programa)
                programas.append(programa)
        
        db.session.commit()
        return EmisoraPrograma.query.filter_by(activo=True).all()
        
    except Exception as e:
        db.session.rollback()
        print(f"Error inicializando programas: {e}")
        return []

@emisora_bp.route("/api/emisora/en-vivo", methods=["GET"])
def get_en_vivo():
    """Obtener programa en vivo actual por YouTube - VERSIÓN CORREGIDA"""
    try:
        ahora = datetime.now()
        hora_actual = ahora.strftime('%H:%M')
        dia_semana = ahora.weekday()  # 0=Lunes, 1=Martes, etc.
        
        # Mapear a español
        dias_espanol = ['Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes', 'Sábado', 'Domingo']
        dia_actual = dias_espanol[dia_semana]
        
        print(f"DEBUG: Hora actual: {hora_actual}, Día actual: {dia_actual}")
        
        # Buscar programas activos
        programas = EmisoraPrograma.query.filter_by(activo=True).all()
        
        print(f"DEBUG: Programas activos encontrados: {len(programas)}")
        for p in programas:
            print(f"  - {p.nombre}: Días={p.dias_semana}, Hora={p.hora_inicio}-{p.hora_fin}, URL={p.youtube_url}")
        
        programa_en_vivo = None
        
        for programa in programas:
            if not programa.dias_semana:
                continue
                
            # Verificar si el día actual está en los días del programa
            dias_programa = [d.strip() for d in programa.dias_semana.split(',')]
            
            if dia_actual in dias_programa:
                print(f"DEBUG: {programa.nombre} tiene hoy ({dia_actual})")
                
                # Comparar horas (convertir a minutos para comparación fácil)
                try:
                    hora_inicio_min = int(programa.hora_inicio.split(':')[0]) * 60 + int(programa.hora_inicio.split(':')[1])
                    hora_fin_min = int(programa.hora_fin.split(':')[0]) * 60 + int(programa.hora_fin.split(':')[1])
                    hora_actual_min = int(hora_actual.split(':')[0]) * 60 + int(hora_actual.split(':')[1])
                    
                    print(f"DEBUG: Horas en minutos - Inicio: {hora_inicio_min}, Fin: {hora_fin_min}, Actual: {hora_actual_min}")
                    
                    # Verificar si la hora actual está dentro del rango
                    if hora_inicio_min <= hora_actual_min <= hora_fin_min:
                        programa_en_vivo = programa
                        print(f"DEBUG: ¡PROGRAMA EN VIVO ENCONTRADO! {programa.nombre}")
                        break
                        
                except Exception as e:
                    print(f"DEBUG: Error comparando horas para {programa.nombre}: {e}")
                    # Si hay error, usar comparación de strings simple
                    if programa.hora_inicio <= hora_actual <= programa.hora_fin:
                        programa_en_vivo = programa
                        break
        
        if programa_en_vivo:
            return jsonify({
                'success': True,
                'en_vivo': True,
                'programa': programa_a_dict(programa_en_vivo),
                'hora_actual': hora_actual,
                'dia_actual': dia_actual
            })
        else:
            print(f"DEBUG: No se encontró programa en vivo. Hora: {hora_actual}, Día: {dia_actual}")
            
            # Calcular hora_actual_min para el debug_info
            try:
                hora_actual_min = int(hora_actual.split(':')[0]) * 60 + int(hora_actual.split(':')[1])
            except:
                hora_actual_min = 0
            
            # Mostrar próximos programas
            proximos = []
            for programa in programas:
                if programa.dias_semana and dia_actual in programa.dias_semana:
                    try:
                        hora_inicio_min = int(programa.hora_inicio.split(':')[0]) * 60 + int(programa.hora_inicio.split(':')[1])
                        
                        if hora_actual_min < hora_inicio_min:
                            proximos.append({
                                'nombre': programa.nombre,
                                'hora_inicio': programa.hora_inicio,
                                'hora_fin': programa.hora_fin,
                                'descripcion': programa.descripcion[:100] + '...' if len(programa.descripcion) > 100 else programa.descripcion
                            })
                    except:
                        if hora_actual < programa.hora_inicio:
                            proximos.append({
                                'nombre': programa.nombre,
                                'hora_inicio': programa.hora_inicio,
                                'hora_fin': programa.hora_fin,
                                'descripcion': programa.descripcion[:100] + '...' if len(programa.descripcion) > 100 else programa.descripcion
                            })
            
            return jsonify({
                'success': True,
                'en_vivo': False,
                'mensaje': 'No hay transmisión en vivo en este momento',
                'proximos_programas': proximos[:3],
                'hora_actual': hora_actual,
                'dia_actual': dia_actual,
                'debug_info': {
                    'hora_actual_minutos': hora_actual_min,
                    'programas_revisados': len(programas)
                }
            })
            
    except Exception as e:
        print(f"ERROR en get_en_vivo: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)}), 500

@emisora_bp.route("/api/emisora/debug", methods=["GET"])
def debug_programas():
    """Endpoint de diagnóstico para verificar programas"""
    try:
        programas = EmisoraPrograma.query.all()
        
        ahora = datetime.now()
        hora_actual = ahora.strftime('%H:%M')
        dia_semana = ahora.weekday()
        dias_espanol = ['Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes', 'Sábado', 'Domingo']
        dia_actual = dias_espanol[dia_semana]
        
        programas_info = []
        
        for p in programas:
            dias_programa = [d.strip() for d in p.dias_semana.split(',')] if p.dias_semana else []
            
            programas_info.append({
                'id': p.id,
                'nombre': p.nombre,
                'activo': bool(p.activo),
                'dias_programa': dias_programa,
                'dia_actual': dia_actual,
                'coincide_dia': dia_actual in dias_programa,
                'hora_inicio': p.hora_inicio,
                'hora_fin': p.hora_fin,
                'hora_actual': hora_actual,
                'youtube_url': p.youtube_url,
                'permite_preguntas': bool(p.permite_preguntas)
            })
        
        return jsonify({
            'success': True,
            'hora_actual': hora_actual,
            'dia_actual': dia_actual,
            'total_programas': len(programas),
            'programas': programas_info
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# =====================================================
# 🔹 ENDPOINT DE EMERGENCIA PARA FORZAR EN VIVO
# =====================================================

@emisora_bp.route("/api/emisora/forzar-en-vivo", methods=["GET"])
def forzar_en_vivo():
    """Forzar un programa en vivo (solo para desarrollo)"""
    try:
        # Buscar o crear programa de emergencia
        programa = EmisoraPrograma.query.filter_by(
            nombre="EMERGENCIA - Transmisión en Vivo"
        ).first()
        
        if not programa:
            programa = EmisoraPrograma(
                nombre="EMERGENCIA - Transmisión en Vivo",
                descripcion="Transmisión en vivo forzada - Modo emergencia",
                icono="fas fa-broadcast-tower",
                color="#ff0000",
                dias_semana="Lunes,Martes,Miércoles,Jueves,Viernes,Sábado,Domingo",
                hora_inicio="00:00",
                hora_fin="23:59",
                categoria="Emergencia",
                permite_preguntas=False,
                permite_participacion=False,
                youtube_url="https://www.youtube.com/live/gVmEj4vW5M4",
                activo=True,
                orden=0
            )
            db.session.add(programa)
            db.session.commit()
        else:
            # Actualizar programa existente
            programa.youtube_url = "https://www.youtube.com/live/gVmEj4vW5M4"
            programa.dias_semana = "Lunes,Martes,Miércoles,Jueves,Viernes,Sábado,Domingo"
            programa.hora_inicio = "00:00"
            programa.hora_fin = "23:59"
            programa.activo = True
            db.session.commit()
        
        return jsonify({
            'success': True,
            'en_vivo': True,
            'forzado': True,
            'programa': programa_a_dict(programa),
            'hora_actual': datetime.now().strftime('%H:%M'),
            'dia_actual': ['Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes', 'Sábado', 'Domingo'][datetime.now().weekday()]
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# =====================================================
# 🔹 API - PREGUNTAS (LUNES, MIÉRCOLES, VIERNES)
# =====================================================

@emisora_bp.route("/api/emisora/preguntas/enviar", methods=["POST"])
@jwt_required()
def enviar_pregunta():
    """Enviar pregunta (solo Lunes, Miércoles, Viernes)"""
    try:
        usuario_id = get_usuario_id()
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'error': 'No se recibieron datos'
            }), 400
        
        # Verificar día permitido
        hoy = datetime.now()
        if hoy.weekday() not in [0, 2, 4]:  # Lunes, Miércoles, Viernes
            return jsonify({
                'success': False,
                'error': 'Las preguntas solo se pueden enviar los Lunes, Miércoles y Viernes'
            }), 400
        
        if not data.get('programa_id') or not data.get('pregunta'):
            return jsonify({
                'success': False,
                'error': 'Faltan datos requeridos'
            }), 400
        
        programa = EmisoraPrograma.query.get(data['programa_id'])
        if not programa or not programa.permite_preguntas:
            return jsonify({
                'success': False,
                'error': 'Este programa no acepta preguntas'
            }), 400
        
        # Crear pregunta
        pregunta = EmisoraPregunta(
            programa_id=data['programa_id'],
            usuario_id=usuario_id,
            pregunta=data['pregunta'].strip(),
            anonima=data.get('anonima', False),
            estado='pendiente',
            fecha_pregunta=hoy
        )
        
        db.session.add(pregunta)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Pregunta enviada correctamente',
            'pregunta_id': pregunta.id
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@emisora_bp.route("/api/emisora/preguntas/programa/<int:programa_id>", methods=["GET"])
def get_preguntas_programa(programa_id):
    """Obtener preguntas de un programa"""
    try:
        limit = request.args.get('limit', 30, type=int)  # Cambiar límite a 30
        
        # Obtener TODAS las preguntas, no solo las respondidas
        preguntas = EmisoraPregunta.query.filter_by(
            programa_id=programa_id
        ).order_by(EmisoraPregunta.fecha_pregunta.desc()).limit(limit).all()
        
        return jsonify({
            'success': True,
            'preguntas': [p.to_dict() for p in preguntas]
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500
    
@emisora_bp.route("/api/emisora/preguntas/respuestas/<int:programa_id>", methods=["GET"])
def get_preguntas_con_respuestas(programa_id):
    """Obtener solo preguntas con respuestas"""
    try:
        preguntas = EmisoraPregunta.query.filter_by(
            programa_id=programa_id,
            estado='respondida'
        ).order_by(EmisoraPregunta.fecha_respuesta.desc()).limit(20).all()
        
        preguntas_data = []
        for p in preguntas:
            pregunta_data = p.to_dict()
            # Agregar info del usuario si no es anónima
            if not p.anonima:
                usuario = Usuario.query.get(p.usuario_id)
                if usuario:
                    pregunta_data['usuario_nombre'] = usuario.nombre
                    pregunta_data['usuario_email'] = usuario.email
            else:
                pregunta_data['usuario_nombre'] = 'Anónimo'
                pregunta_data['usuario_email'] = ''
            
            preguntas_data.append(pregunta_data)
        
        return jsonify({
            'success': True,
            'preguntas': preguntas_data
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500
# =====================================================
# 🔹 API - PARTICIPACIÓN (JUEVES)
# =====================================================

@emisora_bp.route("/api/emisora/participar/solicitar", methods=["POST"])
@jwt_required()
def solicitar_participacion():
    """Solicitar participación (solo Jueves)"""
    try:
        usuario_id = get_usuario_id()
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'error': 'No se recibieron datos'
            }), 400
        
        # Verificar que sea jueves
        hoy = datetime.now()
        if hoy.weekday() != 3:  # 3 = Jueves
            return jsonify({
                'success': False,
                'error': 'La participación solo está disponible los JUEVES'
            }), 400
        
        if not all([data.get('programa_id'), data.get('tipo'), 
                   data.get('titulo'), data.get('descripcion')]):
            return jsonify({
                'success': False,
                'error': 'Faltan datos requeridos'
            }), 400
        
        programa = EmisoraPrograma.query.get(data['programa_id'])
        if not programa or not programa.permite_participacion:
            return jsonify({
                'success': False,
                'error': 'Este programa no acepta participantes'
            }), 400
        
        # Crear solicitud
        participante = EmisoraParticipante(
            programa_id=data['programa_id'],
            usuario_id=usuario_id,
            tipo=data['tipo'],
            titulo=data['titulo'],
            descripcion=data['descripcion'],
            archivo_url=data.get('archivo_url'),
            estado='pendiente',
            fecha_solicitud=hoy
        )
        
        db.session.add(participante)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Solicitud enviada correctamente',
            'solicitud_id': participante.id
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@emisora_bp.route("/api/emisora/mis-solicitudes", methods=["GET"])
@jwt_required()
def get_mis_solicitudes():
    """Obtener solicitudes del usuario"""
    try:
        usuario_id = get_usuario_id()
        
        # Obtener preguntas
        preguntas = EmisoraPregunta.query.filter_by(
            usuario_id=usuario_id
        ).order_by(EmisoraPregunta.fecha_pregunta.desc()).all()
        
        # Obtener participaciones
        participaciones = EmisoraParticipante.query.filter_by(
            usuario_id=usuario_id
        ).order_by(EmisoraParticipante.fecha_solicitud.desc()).all()
        
        solicitudes = []
        
        # Convertir preguntas
        for p in preguntas:
            programa = EmisoraPrograma.query.get(p.programa_id)
            solicitudes.append({
                'id': p.id,
                'tipo': 'pregunta',
                'programa_nombre': programa.nombre if programa else 'Programa desconocido',
                'titulo': p.pregunta[:50] + '...' if len(p.pregunta) > 50 else p.pregunta,
                'descripcion': p.pregunta,
                'estado': p.estado,
                'fecha': p.fecha_pregunta.strftime('%d/%m/%Y %H:%M'),
                'respuesta': p.respuesta
            })
        
        # Convertir participaciones
        for p in participaciones:
            programa = EmisoraPrograma.query.get(p.programa_id)
            solicitudes.append({
                'id': p.id,
                'tipo': 'participacion',
                'programa_nombre': programa.nombre if programa else 'Programa desconocido',
                'titulo': p.titulo,
                'descripcion': p.descripcion,
                'estado': p.estado,
                'fecha': p.fecha_solicitud.strftime('%d/%m/%Y'),
                'tipo_participacion': p.tipo
            })
        
        # Ordenar por fecha
        solicitudes.sort(key=lambda x: x['fecha'], reverse=True)
        
        return jsonify({
            'success': True,
            'solicitudes': solicitudes
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# =====================================================
# 🔹 API - HORARIO SEMANAL
# =====================================================

@emisora_bp.route("/api/emisora/horario", methods=["GET"])
def get_horario_semanal():
    """Obtener horario semanal resumido"""
    try:
        dias = ['Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes', 'Sábado', 'Domingo']
        horario = {}
        
        for dia in dias:
            programas_dia = EmisoraPrograma.query.filter(
                EmisoraPrograma.dias_semana.like(f'%{dia}%'),
                EmisoraPrograma.activo == True
            ).order_by(EmisoraPrograma.hora_inicio).all()
            
            horario[dia] = [{
                'nombre': p.nombre,
                'hora_inicio': p.hora_inicio,
                'hora_fin': p.hora_fin,
                'categoria': p.categoria,
                'color': p.color,
                'icono': p.icono
            } for p in programas_dia]
        
        return jsonify({
            'success': True,
            'horario': horario,
            'dias': dias
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# =====================================================
# 🔹 API - ESTADÍSTICAS
# =====================================================

@emisora_bp.route("/api/emisora/estadisticas", methods=["GET"])
@jwt_required()
def get_estadisticas_emisora():
    """Obtener estadísticas del usuario"""
    try:
        usuario_id = get_usuario_id()
        
        preguntas_count = EmisoraPregunta.query.filter_by(usuario_id=usuario_id).count()
        preguntas_respondidas = EmisoraPregunta.query.filter_by(
            usuario_id=usuario_id,
            estado='respondida'
        ).count()
        
        solicitudes_count = EmisoraParticipante.query.filter_by(usuario_id=usuario_id).count()
        solicitudes_aprobadas = EmisoraParticipante.query.filter_by(
            usuario_id=usuario_id,
            estado='aprobado'
        ).count()
        
        return jsonify({
            'success': True,
            'estadisticas': {
                'preguntas_total': preguntas_count,
                'preguntas_respondidas': preguntas_respondidas,
                'solicitudes_total': solicitudes_count,
                'solicitudes_aprobadas': solicitudes_aprobadas
            }
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# =====================================================
# 🔹 API - OBTENER USUARIO ACTUAL
# =====================================================

@emisora_bp.route("/api/emisora/usuario-actual", methods=["GET"])
@jwt_required()
def get_usuario_actual():
    """Obtener información del usuario actual"""
    try:
        usuario_id = get_usuario_id()
        usuario = Usuario.query.get(usuario_id)
        
        if not usuario:
            return jsonify({'success': False, 'error': 'Usuario no encontrado'}), 404
        
        return jsonify({
            'success': True,
            'usuario': {
                'id': usuario.id,
                'nombre': usuario.nombre,
                'email': usuario.email,
                'rol': usuario.rol
            }
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# =====================================================
# 🔹 ADMIN - GESTIÓN DE PREGUNTAS
# =====================================================

@emisora_bp.route("/api/admin/emisora/preguntas/pendientes", methods=["GET"])
@jwt_required()
def get_preguntas_pendientes():
    """Obtener preguntas pendientes (admin)"""
    try:
        usuario = get_current_user()
        if not usuario or usuario.rol != 'admin':
            return jsonify({'success': False, 'error': 'No autorizado'}), 403
        
        preguntas = EmisoraPregunta.query.filter_by(
            estado='pendiente'
        ).order_by(EmisoraPregunta.fecha_pregunta.desc()).all()
        
        preguntas_con_info = []
        for p in preguntas:
            usuario_p = Usuario.query.get(p.usuario_id)
            programa = EmisoraPrograma.query.get(p.programa_id)
            preguntas_con_info.append({
                'id': p.id,
                'programa_nombre': programa.nombre if programa else 'N/A',
                'usuario_nombre': usuario_p.nombre if usuario_p and not p.anonima else 'Anónimo',
                'usuario_email': usuario_p.email if usuario_p and not p.anonima else '',
                'pregunta': p.pregunta,
                'fecha_pregunta': p.fecha_pregunta.strftime('%d/%m/%Y %H:%M'),
                'anonima': p.anonima
            })
        
        return jsonify({
            'success': True,
            'preguntas': preguntas_con_info
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@emisora_bp.route("/api/admin/emisora/pregunta/<int:pregunta_id>/responder", methods=["POST"])
@jwt_required()
def responder_pregunta(pregunta_id):
    """Responder pregunta (admin)"""
    try:
        usuario = get_current_user()
        if not usuario or usuario.rol != 'admin':
            return jsonify({'success': False, 'error': 'No autorizado'}), 403
        
        data = request.get_json()
        if not data or not data.get('respuesta'):
            return jsonify({'success': False, 'error': 'La respuesta no puede estar vacía'}), 400
        
        pregunta = EmisoraPregunta.query.get_or_404(pregunta_id)
        pregunta.respuesta = data['respuesta'].strip()
        pregunta.estado = 'respondida'
        pregunta.fecha_respuesta = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Pregunta respondida correctamente'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

# =====================================================
# 🔹 ADMIN - GESTIÓN DE PARTICIPACIONES
# =====================================================

@emisora_bp.route("/api/admin/emisora/participaciones/pendientes", methods=["GET"])
@jwt_required()
def get_participaciones_pendientes():
    """Obtener participaciones pendientes (admin)"""
    try:
        usuario = get_current_user()
        if not usuario or usuario.rol != 'admin':
            return jsonify({'success': False, 'error': 'No autorizado'}), 403
        
        participaciones = EmisoraParticipante.query.filter_by(
            estado='pendiente'
        ).order_by(EmisoraParticipante.fecha_solicitud.desc()).all()
        
        participaciones_con_info = []
        for p in participaciones:
            usuario_p = Usuario.query.get(p.usuario_id)
            programa = EmisoraPrograma.query.get(p.programa_id)
            participaciones_con_info.append({
                'id': p.id,
                'programa_nombre': programa.nombre if programa else 'N/A',
                'usuario_nombre': usuario_p.nombre if usuario_p else 'N/A',
                'usuario_email': usuario_p.email if usuario_p else '',
                'tipo': p.tipo,
                'titulo': p.titulo,
                'descripcion': p.descripcion,
                'archivo_url': p.archivo_url,
                'fecha_solicitud': p.fecha_solicitud.strftime('%d/%m/%Y %H:%M')
            })
        
        return jsonify({
            'success': True,
            'participaciones': participaciones_con_info
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@emisora_bp.route("/api/admin/emisora/participacion/<int:participacion_id>/aprobar", methods=["POST"])
@jwt_required()
def aprobar_participacion(participacion_id):
    """Aprobar participación (admin)"""
    try:
        usuario = get_current_user()
        if not usuario or usuario.rol != 'admin':
            return jsonify({'success': False, 'error': 'No autorizado'}), 403
        
        data = request.get_json()
        participacion = EmisoraParticipante.query.get_or_404(participacion_id)
        
        if data.get('comentarios'):
            participacion.descripcion = f"{participacion.descripcion}\n\nComentarios del administrador: {data['comentarios']}"
        
        participacion.estado = 'aprobado'
        participacion.fecha_aprobacion = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Participación aprobada correctamente'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@emisora_bp.route("/api/admin/emisora/participacion/<int:participacion_id>/rechazar", methods=["POST"])
@jwt_required()
def rechazar_participacion(participacion_id):
    """Rechazar participación (admin)"""
    try:
        usuario = get_current_user()
        if not usuario or usuario.rol != 'admin':
            return jsonify({'success': False, 'error': 'No autorizado'}), 403
        
        data = request.get_json()
        participacion = EmisoraParticipante.query.get_or_404(participacion_id)
        
        if not data.get('razon'):
            return jsonify({'success': False, 'error': 'Debe proporcionar una razón para el rechazo'}), 400
        
        participacion.descripcion = f"{participacion.descripcion}\n\nRazón de rechazo: {data['razon']}"
        participacion.estado = 'rechazado'
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Participación rechazada correctamente'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

# =====================================================
# 🔹 DIAGNÓSTICO Y SALUD
# =====================================================

@emisora_bp.route("/api/emisora/diagnostico", methods=["GET"])
def diagnostico():
    """Endpoint de diagnóstico"""
    try:
        total_programas = EmisoraPrograma.query.count()
        programas_activos = EmisoraPrograma.query.filter_by(activo=True).count()
        total_preguntas = EmisoraPregunta.query.count()
        total_participaciones = EmisoraParticipante.query.count()
        
        return jsonify({
            'success': True,
            'diagnostico': {
                'total_programas': total_programas,
                'programas_activos': programas_activos,
                'total_preguntas': total_preguntas,
                'total_participaciones': total_participaciones,
                'servidor': 'Operativo',
                'base_datos': 'Conectada',
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'diagnostico': {
                'servidor': 'Error',
                'base_datos': 'Error: ' + str(e),
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
        }), 500

# =====================================================
# 🔹 WEBHOOK YOUTUBE (OPCIONAL)
# =====================================================

@emisora_bp.route("/api/emisora/webhook/youtube", methods=["POST"])
def webhook_youtube():
    """Webhook para notificaciones de YouTube"""
    try:
        data = request.get_json()
        
        if data.get('hub.challenge'):
            # Verificación de suscripción
            return data['hub.challenge'], 200
        
        # Procesar notificación de YouTube
        # Aquí podrías actualizar el estado de transmisión en vivo
        
        return jsonify({'success': True, 'message': 'Webhook recibido'}), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@emisora_bp.route('/preguntas/enviar', methods=['POST'])
@jwt_required()
def enviar_pregunta():
    try:
        # Obtener usuario autenticado desde JWT
        user_id = get_jwt_identity()
        
        # Obtener datos del request
        data = request.get_json()
        
        # Validar datos requeridos
        programa_id = data.get('programa_id')
        pregunta_texto = data.get('pregunta')
        anonima = data.get('anonima', False)
        
        if not programa_id or not pregunta_texto:
            return jsonify({
                'success': False,
                'error': 'Faltan datos requeridos'
            }), 400
        
        # Verificar que el programa existe y acepta preguntas
        programa = db.session.execute(
            "SELECT * FROM emisora_programas WHERE id = :id AND permite_preguntas = 1",
            {'id': programa_id}
        ).fetchone()
        
        if not programa:
            return jsonify({
                'success': False,
                'error': 'Programa no encontrado o no acepta preguntas'
            }), 404
        
        # Insertar pregunta en la base de datos
        from datetime import datetime
        
        db.session.execute(
            """
            INSERT INTO emisora_preguntas 
            (programa_id, usuario_id, pregunta, anonima, fecha_pregunta, estado) 
            VALUES (:programa_id, :usuario_id, :pregunta, :anonima, :fecha, 'pendiente')
            """,
            {
                'programa_id': programa_id,
                'usuario_id': user_id,
                'pregunta': pregunta_texto,
                'anonima': 1 if anonima else 0,
                'fecha': datetime.now()
            }
        )
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Pregunta enviada correctamente'
        }), 201
        
    except Exception as e:
        db.session.rollback()
        print(f"Error al enviar pregunta: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'Error interno del servidor'
        }), 500

# Endpoint para obtener preguntas de un programa
@emisora_bp.route('/preguntas/programa/<int:programa_id>', methods=['GET'])
def obtener_preguntas_programa(programa_id):
    try:
        limit = request.args.get('limit', 10, type=int)
        
        # Obtener preguntas con información del usuario
        preguntas = db.session.execute(
            """
            SELECT p.*, u.nombre as usuario_nombre, u.email as usuario_email
            FROM emisora_preguntas p
            LEFT JOIN usuario u ON p.usuario_id = u.id
            WHERE p.programa_id = :programa_id
            ORDER BY p.fecha_pregunta DESC
            LIMIT :limit
            """,
            {'programa_id': programa_id, 'limit': limit}
        ).fetchall()
        
        # Convertir a lista de diccionarios
        preguntas_list = []
        for p in preguntas:
            preguntas_list.append({
                'id': p.id,
                'programa_id': p.programa_id,
                'usuario_id': p.usuario_id,
                'usuario_nombre': p.usuario_nombre if not p.anonima else None,
                'pregunta': p.pregunta,
                'anonima': bool(p.anonima),
                'fecha_pregunta': p.fecha_pregunta.isoformat() if p.fecha_pregunta else None,
                'respuesta': p.respuesta,
                'fecha_respuesta': p.fecha_respuesta.isoformat() if p.fecha_respuesta else None,
                'estado': p.estado
            })
        
        return jsonify({
            'success': True,
            'preguntas': preguntas_list
        }), 200
        
    except Exception as e:
        print(f"Error al obtener preguntas: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'Error interno del servidor'
        }), 500
# =====================================================
# 🔹 RUTA DE PRUEBA
# =====================================================

@emisora_bp.route("/api/emisora/test", methods=["GET"])
def test_route():
    """Ruta de prueba"""
    return jsonify({
        'success': True,
        'message': 'API de Emisora funcionando correctamente',
        'endpoints': {
            'GET /api/emisora/programas': 'Listar programas',
            'GET /api/emisora/en-vivo': 'Programa en vivo actual',
            'GET /api/emisora/horario': 'Horario semanal',
            'POST /api/emisora/preguntas/enviar': 'Enviar pregunta (L,M,V)',
            'POST /api/emisora/participar/solicitar': 'Solicitar participación (Jueves)',
            'GET /api/emisora/mis-solicitudes': 'Mis solicitudes',
            'GET /api/emisora/estadisticas': 'Mis estadísticas'
        },
        'timestamp': datetime.now().isoformat()
    })