# api/routes_perfil.py - SISTEMA COMPLETO DE PERFIL CUÁNTICO
from flask import Blueprint, render_template, request, jsonify, current_app, redirect, url_for, flash, send_file, Response
from flask_jwt_extended import jwt_required, get_jwt_identity, create_access_token
from api import db, socketio
from api.models import (
    Usuario, PerfilUsuario, HistorialPerfil, ComponenteAvatar,
    UsuarioComponentes, EstadosConcienciaDigital,
    PatronesAprendizajeAvatar, EvolucionAvatarNeural
)
from datetime import datetime, timedelta
import json
import hashlib
import random
import math
import os
import uuid
from werkzeug.utils import secure_filename
import io
from sqlalchemy import func, text
import base64

perfil_bp = Blueprint('perfil', __name__)

# ==================== CONFIGURACIONES ====================
AVATAR_FOLDER = 'static/avatares'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'svg'}
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# ==================== FUNCIONES AUXILIARES ====================

def crear_perfil_cuantico(usuario_id):
    """Crear perfil con avatar cuántico por defecto"""
    try:
        usuario = Usuario.query.get(usuario_id)
        if not usuario:
            return None
        
        perfil = PerfilUsuario(usuario_id=usuario_id)
        
        # Generar hash cuántico único
        seed = f"{usuario_id}_{datetime.utcnow().isoformat()}_{random.random()}"
        avatar_hash = hashlib.sha3_256(seed.encode()).hexdigest()[:16]
        
        # Avatar cuántico por defecto
        avatar_data = {
            'version': 'neuro-matrix-v1.0',
            'tipo': 'cuantico',
            'componentes': {
                'base': 'humanoide-1',
                'piel': 'tono-1',
                'ojos': 'estandar-azul',
                'cabello': 'corto-negro',
                'ropa': 'casual-azul',
                'accesorios': [],
                'fondo': 'gradiente-cuantico'
            },
            'hash_unico': avatar_hash,
            'fecha_creacion': datetime.utcnow().isoformat(),
            'propiedades_cuanticas': {
                'spin': random.choice(['up', 'down', 'superposition']),
                'coherence_time': random.uniform(0.1, 5.0),
                'entanglement_degree': random.uniform(0, 0.3)
            },
            'efectos': {
                'particulas': True,
                'hologram': False,
                'energy': True,
                'interference': False,
                'glow': True,
                'time': False
            }
        }
        
        perfil.avatar_data = avatar_data
        perfil.avatar_url = f"/api/perfil/avatar/cuantico/{usuario_id}"
        
        db.session.add(perfil)
        
        # Crear evolución inicial si no existe
        if not EvolucionAvatarNeural.query.filter_by(usuario_id=usuario_id).first():
            crear_evolucion_inicial(usuario_id, avatar_hash)
        
        db.session.commit()
        return perfil
        
    except Exception as e:
        current_app.logger.error(f"Error creando perfil cuántico: {str(e)}")
        db.session.rollback()
        return None

def crear_evolucion_inicial(usuario_id, avatar_hash):
    """Crear evolución neural inicial"""
    try:
        evolucion = EvolucionAvatarNeural(
            usuario_id=usuario_id,
            avatar_hash=avatar_hash,
            nivel_evolucion=1,
            experiencia_total=100,
            puntos_conciencia=10,
            puntos_creatividad=15,
            puntos_logica=12,
            puntos_intuicion=8,
            estado_conciencia_id=1,  # conciencia-plena
            bioma_digital='matrix-base',
            frecuencia_resonancia=432.0,
            mutaciones_desbloqueadas=['telepatia-digital-basica'],
            habilidades_especiales=['generacion-hologramas-simple'],
            fecha_nacimiento_digital=datetime.utcnow()
        )
        db.session.add(evolucion)
        
        # Crear patrones de aprendizaje iniciales
        patrones = PatronesAprendizajeAvatar(
            usuario_id=usuario_id,
            velocidad_aprendizaje=1.0,
            estilo_aprendizaje='global',
            coeficiente_curiosidad=0.7
        )
        db.session.add(patrones)
        
    except Exception as e:
        current_app.logger.error(f"Error creando evolución inicial: {str(e)}")
        raise

def calcular_completitud_perfil(perfil):
    """Calcular porcentaje de completitud del perfil"""
    try:
        campos = ['telefono', 'ubicacion', 'biografia', 'fecha_nacimiento']
        completados = 0
        
        for campo in campos:
            valor = getattr(perfil, campo)
            if valor and str(valor).strip():
                completados += 1
        
        if perfil.intereses and len(perfil.intereses) > 0:
            completados += 1
        
        if perfil.avatar_data and perfil.avatar_data.get('tipo') in ['personalizado', 'cuantico']:
            completados += 1
        
        total_campos = len(campos) + 2
        return int((completados / total_campos) * 100)
        
    except Exception as e:
        return 0

def guardar_cambio_historial(usuario_id, perfil_id, campo, anterior, nuevo, request):
    """Guardar cambio en historial"""
    try:
        historial = HistorialPerfil(
            usuario_id=usuario_id,
            perfil_id=perfil_id,
            campo_modificado=campo,
            valor_anterior=str(anterior)[:500] if anterior else '',
            valor_nuevo=str(nuevo)[:500] if nuevo else '',
            ip_address=request.remote_addr,
            user_agent=request.user_agent.string[:500] if request.user_agent else None
        )
        db.session.add(historial)
        return True
    except Exception as e:
        current_app.logger.error(f"Error guardando historial: {str(e)}")
        return False

def generar_svg_cuantico(avatar_data, usuario_id):
    """Generar SVG cuántico personalizado"""
    try:
        componentes = avatar_data.get('componentes', {})
        propiedades = avatar_data.get('propiedades_cuanticas', {})
        efectos = avatar_data.get('efectos', {})
        
        # Colores según componentes
        colores_fondo = {
            'gradiente-cuantico': 'url(#gradiente-cuantico)',
            'nebulosa-digital': 'url(#nebulosa)',
            'matrix-hacker': '#00FF41',
            'espacio-profundo': '#000033',
            'singularidad': '#000000'
        }
        
        fondo = colores_fondo.get(componentes.get('fondo', 'gradiente-cuantico'), '#0a0a1a')
        
        # Generar partículas basadas en efectos
        def generar_particulas():
            if not efectos.get('particulas', True):
                return ''
            
            particulas_svg = []
            for i in range(15):
                x = random.randint(0, 300)
                y = random.randint(0, 300)
                size = random.uniform(1, 3)
                opacity = random.uniform(0.3, 0.7)
                color = random.choice(['#00FFFF', '#FF00FF', '#FFFF00', '#00FF41'])
                
                particulas_svg.append(
                    f'<circle cx="{x}" cy="{y}" r="{size}" fill="{color}" opacity="{opacity}">'
                    f'<animate attributeName="cy" values="{y};{y-20};{y}" dur="{random.uniform(2,4)}s" repeatCount="indefinite"/>'
                    f'<animate attributeName="opacity" values="{opacity};{opacity*0.3};{opacity}" dur="{random.uniform(1,3)}s" repeatCount="indefinite"/>'
                    f'</circle>'
                )
            return '\n'.join(particulas_svg)
        
        particulas = generar_particulas()
        
        # Efecto holograma
        holograma_opacity = 0.5 if efectos.get('hologram', False) else 0
        
        svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg width="300" height="300" xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink">
    <defs>
        <!-- Gradiente cuántico -->
        <linearGradient id="gradiente-cuantico" x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" stop-color="#0f0c29" stop-opacity="1"/>
            <stop offset="50%" stop-color="#302b63" stop-opacity="0.8"/>
            <stop offset="100%" stop-color="#24243e" stop-opacity="1"/>
        </linearGradient>
        
        <!-- Filtro de partículas -->
        <filter id="particulas">
            <feGaussianBlur in="SourceGraphic" stdDeviation="1" result="blur"/>
            <feColorMatrix in="blur" mode="matrix" values="1 0 0 0 0  0 1 0 0 0  0 0 1 0 0  0 0 0 19 -9" result="goo"/>
        </filter>
        
        <!-- Filtro de resplandor -->
        <filter id="glow">
            <feGaussianBlur stdDeviation="2" result="blur"/>
            <feMerge>
                <feMergeNode in="blur"/>
                <feMergeNode in="SourceGraphic"/>
            </feMerge>
        </filter>
    </defs>
    
    <!-- Fondo -->
    <rect width="300" height="300" fill="{fondo}"/>
    
    <!-- Partículas cuánticas -->
    <g filter="url(#particulas)" opacity="0.7">
        {particulas}
    </g>
    
    <!-- Cabeza -->
    <circle cx="150" cy="120" r="40" fill="#FFD700" opacity="0.9" filter="url(#glow)"/>
    
    <!-- Ojos -->
    <circle cx="130" cy="110" r="6" fill="#000"/>
    <circle cx="170" cy="110" r="6" fill="#000"/>
    
    <!-- Sonrisa -->
    <path d="M 130 140 Q 150 155 170 140" stroke="#000" stroke-width="2" fill="none"/>
    
    <!-- Cuerpo -->
    <rect x="120" y="160" width="60" height="50" rx="10" fill="#4A90E2" opacity="0.9"/>
    
    <!-- Anillo cuántico -->
    <circle cx="150" cy="120" r="50" fill="none" stroke="#00FFFF" stroke-width="2" stroke-dasharray="5,5" opacity="0.7">
        <animate attributeName="r" values="45;55;45" dur="3s" repeatCount="indefinite"/>
    </circle>
    
    <!-- Efecto holograma -->
    {f'<rect width="300" height="300" fill="url(#holograma)" opacity="{holograma_opacity}"/>' if holograma_opacity > 0 else ''}
    
    <!-- Información -->
    <text x="150" y="250" text-anchor="middle" fill="#FFFFFF" font-family="Arial" font-size="10">
        ID: {usuario_id} | Spin: {propiedades.get('spin', '?')}
    </text>
    <text x="150" y="265" text-anchor="middle" fill="#00FFFF" font-family="Monospace" font-size="8">
        {avatar_data.get('hash_unico', '')[:12]}
    </text>
</svg>'''
        
        return svg
        
    except Exception as e:
        current_app.logger.error(f"Error generando SVG: {str(e)}")
        return f'''<svg width="300" height="300" xmlns="http://www.w3.org/2000/svg">
            <rect width="300" height="300" fill="#0a0a1a"/>
            <text x="150" y="150" text-anchor="middle" fill="#00FFFF" font-family="Arial" font-size="12">
                Avatar {usuario_id}
            </text>
        </svg>'''

# ==================== RUTAS PRINCIPALES (HTML) ====================

@perfil_bp.route('/', methods=['GET'])
@jwt_required()
def ver_perfil():
    """RF-004: Ver perfil completo con avatar cuántico"""
    try:
        usuario_id = get_jwt_identity()
        usuario = Usuario.query.get(usuario_id)
        
        if not usuario:
            flash('Usuario no encontrado', 'danger')
            return redirect('/login')
        
        # Obtener perfil
        perfil = PerfilUsuario.query.filter_by(usuario_id=usuario_id).first()
        if not perfil:
            perfil = crear_perfil_cuantico(usuario_id)
            if not perfil:
                flash('Error al crear perfil', 'danger')
                return redirect('/dashboard')
        
        # Obtener evolución neural
        evolucion = EvolucionAvatarNeural.query.filter_by(usuario_id=usuario_id).first()
        
        # Obtener patrones de aprendizaje
        patrones = PatronesAprendizajeAvatar.query.filter_by(usuario_id=usuario_id).first()
        
        # Obtener componentes disponibles
        componentes = ComponenteAvatar.query.filter_by(disponible=True).all()
        componentes_por_categoria = {}
        
        for comp in componentes:
            if comp.categoria not in componentes_por_categoria:
                componentes_por_categoria[comp.categoria] = []
            
            # Verificar si está desbloqueado
            desbloqueado = UsuarioComponentes.query.filter_by(
                usuario_id=usuario_id, 
                componente_id=comp.id
            ).first() is not None
            
            es_accesible = not comp.premium or usuario.tiene_suscripcion_activa() or desbloqueado
            
            componentes_por_categoria[comp.categoria].append({
                'id': comp.id,
                'nombre': comp.nombre,
                'descripcion': comp.descripcion,
                'categoria': comp.categoria,
                'tipo': comp.tipo,
                'url_imagen': comp.url_imagen,
                'color_default': comp.color_default,
                'premium': comp.premium,
                'precio_puntos': comp.precio_puntos,
                'rareza': comp.rareza,
                'coleccion': comp.coleccion,
                'accesible': es_accesible,
                'desbloqueado': desbloqueado
            })
        
        # Obtener estados de conciencia
        estados_conciencia = EstadosConcienciaDigital.query.filter_by(activo=True).all()
        
        # Calcular estadísticas
        completitud = calcular_completitud_perfil(perfil)
        antiguedad_dias = (datetime.utcnow() - usuario.fecha_creacion).days
        
        return render_template('perfil/ver_perfil_cuantico.html',
                             usuario=usuario,
                             perfil=perfil,
                             evolucion=evolucion,
                             patrones=patrones,
                             componentes=componentes_por_categoria,
                             estados_conciencia=estados_conciencia,
                             completitud=completitud,
                             antiguedad_dias=antiguedad_dias,
                             ahora=datetime.utcnow())
        
    except Exception as e:
        current_app.logger.error(f"Error en ver_perfil: {str(e)}")
        flash('Error al cargar el perfil', 'danger')
        return redirect('/dashboard')

@perfil_bp.route('/editar', methods=['GET', 'POST'])
@jwt_required()
def editar_perfil():
    """Editar información personal"""
    try:
        usuario_id = get_jwt_identity()
        usuario = Usuario.query.get(usuario_id)
        
        if not usuario:
            flash('Usuario no encontrado', 'danger')
            return redirect('/login')
        
        perfil = PerfilUsuario.query.filter_by(usuario_id=usuario_id).first()
        if not perfil:
            perfil = crear_perfil_cuantico(usuario_id)
            if not perfil:
                flash('Error al crear perfil', 'danger')
                return redirect(url_for('perfil.ver_perfil'))
        
        if request.method == 'POST':
            cambios = []
            
            # Nombre
            nuevo_nombre = request.form.get('nombre', usuario.nombre)
            if usuario.nombre != nuevo_nombre:
                cambios.append(('nombre', usuario.nombre, nuevo_nombre))
                usuario.nombre = nuevo_nombre
            
            # Campos del perfil
            campos_perfil = [
                ('telefono', 'telefono'),
                ('ubicacion', 'ubicacion'),
                ('biografia', 'biografia'),
                ('tema_preferido', 'tema_preferido'),
                ('idioma', 'idioma')
            ]
            
            for campo_db, campo_form in campos_perfil:
                nuevo_valor = request.form.get(campo_form, '')
                valor_actual = getattr(perfil, campo_db, '')
                
                if str(valor_actual) != str(nuevo_valor):
                    cambios.append((campo_db, valor_actual, nuevo_valor))
                    setattr(perfil, campo_db, nuevo_valor)
            
            # Fecha de nacimiento
            fecha_nac_str = request.form.get('fecha_nacimiento')
            if fecha_nac_str:
                try:
                    nueva_fecha = datetime.strptime(fecha_nac_str, '%Y-%m-%d').date()
                    if perfil.fecha_nacimiento != nueva_fecha:
                        cambios.append(('fecha_nacimiento', 
                                      str(perfil.fecha_nacimiento) if perfil.fecha_nacimiento else None,
                                      str(nueva_fecha)))
                        perfil.fecha_nacimiento = nueva_fecha
                except ValueError:
                    flash('Formato de fecha inválido. Use YYYY-MM-DD', 'warning')
            
            # Intereses
            intereses_form = request.form.get('intereses', '')
            if intereses_form:
                intereses_list = [i.strip() for i in intereses_form.split(',') if i.strip()]
                if json.dumps(perfil.intereses or []) != json.dumps(intereses_list):
                    cambios.append(('intereses', json.dumps(perfil.intereses), json.dumps(intereses_list)))
                    perfil.intereses = intereses_list
            
            # Guardar cambios
            if cambios:
                for campo, anterior, nuevo in cambios:
                    guardar_cambio_historial(usuario_id, perfil.id, campo, anterior, nuevo, request)
                
                perfil.ultima_actualizacion = datetime.utcnow()
                db.session.commit()
                flash('Perfil actualizado correctamente!', 'success')
                
                # Emitir evento WebSocket
                socketio.emit('profile_updated', {
                    'user_id': usuario_id,
                    'changes': len(cambios),
                    'timestamp': datetime.utcnow().isoformat()
                })
            else:
                flash('No se realizaron cambios', 'info')
            
            return redirect(url_for('perfil.ver_perfil'))
        
        # GET: Mostrar formulario
        return render_template('perfil/editar_perfil.html',
                             usuario=usuario,
                             perfil=perfil,
                             ahora=datetime.utcnow())
        
    except Exception as e:
        current_app.logger.error(f"Error en editar_perfil: {str(e)}")
        flash(f'Error: {str(e)}', 'danger')
        return redirect(url_for('perfil.ver_perfil'))

@perfil_bp.route('/avatar/cuantico', methods=['GET', 'POST'])
@jwt_required()
def personalizar_avatar_cuantico():
    """Personalizar avatar cuántico avanzado"""
    try:
        usuario_id = get_jwt_identity()
        usuario = Usuario.query.get(usuario_id)
        
        if not usuario:
            flash('Usuario no encontrado', 'danger')
            return redirect('/login')
        
        perfil = PerfilUsuario.query.filter_by(usuario_id=usuario_id).first()
        if not perfil:
            perfil = crear_perfil_cuantico(usuario_id)
            if not perfil:
                flash('Error al crear perfil', 'danger')
                return redirect(url_for('perfil.ver_perfil'))
        
        if request.method == 'POST':
            # Determinar si es JSON o form data
            if request.is_json:
                data = request.get_json()
            else:
                data = request.form.to_dict()
            
            # Procesar componentes
            componentes = {
                'base': data.get('base', 'humanoide-1'),
                'piel': data.get('piel', 'tono-1'),
                'ojos': data.get('ojos', 'estandar-azul'),
                'cabello': data.get('cabello', 'corto-negro'),
                'ropa': data.get('ropa', 'casual-azul'),
                'accesorios': data.get('accesorios', '').split(',') if isinstance(data.get('accesorios', ''), str) else data.get('accesorios', []),
                'fondo': data.get('fondo', 'gradiente-cuantico')
            }
            
            # Parámetros cuánticos
            propiedades = {
                'spin': data.get('spin', random.choice(['up', 'down', 'superposition'])),
                'coherence': float(data.get('coherence', random.uniform(0.1, 5.0))),
                'entanglement': float(data.get('entanglement', random.uniform(0, 0.5))),
                'amplitude': float(data.get('amplitude', random.uniform(0, 1)))
            }
            
            # Efectos
            efectos = {
                'particles': data.get('particles', 'true') == 'true',
                'hologram': data.get('hologram', 'false') == 'true',
                'energy': data.get('energy', 'true') == 'true',
                'interference': data.get('interference', 'false') == 'true',
                'glow': data.get('glow', 'true') == 'true',
                'time': data.get('time', 'false') == 'true'
            }
            
            # Generar hash cuántico único
            seed = f"{usuario_id}_{datetime.utcnow().isoformat()}_{json.dumps(componentes, sort_keys=True)}"
            avatar_hash = hashlib.sha3_256(seed.encode()).hexdigest()[:16]
            
            # Crear avatar cuántico
            nuevo_avatar_data = {
                'version': 'neuro-matrix-v1.0',
                'tipo': 'cuantico',
                'componentes': componentes,
                'hash_unico': avatar_hash,
                'fecha_creacion': datetime.utcnow().isoformat(),
                'propiedades_cuanticas': propiedades,
                'efectos': efectos
            }
            
            # Guardar en historial
            guardar_cambio_historial(
                usuario_id, perfil.id, 'avatar_cuantico',
                json.dumps(perfil.avatar_data) if perfil.avatar_data else None,
                json.dumps(nuevo_avatar_data), request
            )
            
            # Actualizar perfil
            perfil.avatar_data = nuevo_avatar_data
            perfil.avatar_url = f"/api/perfil/avatar/cuantico/{usuario_id}"
            perfil.ultima_actualizacion = datetime.utcnow()
            
            # Actualizar evolución
            evolucion = EvolucionAvatarNeural.query.filter_by(usuario_id=usuario_id).first()
            if evolucion:
                evolucion.avatar_hash = avatar_hash
                evolucion.experiencia_total += 50
                evolucion.puntos_creatividad += 5
                evolucion.ultima_evolucion = datetime.utcnow()
            
            db.session.commit()
            
            # Emitir evento WebSocket
            socketio.emit('avatar_created', {
                'user_id': usuario_id,
                'avatar_hash': avatar_hash,
                'quantum_type': 'cuantico',
                'timestamp': datetime.utcnow().isoformat()
            })
            
            if request.is_json:
                return jsonify({
                    'success': True,
                    'avatar_data': nuevo_avatar_data,
                    'avatar_url': perfil.avatar_url,
                    'hash': avatar_hash,
                    'message': 'Avatar cuántico creado exitosamente'
                })
            else:
                flash('¡Avatar cuántico creado exitosamente!', 'success')
                return redirect(url_for('perfil.ver_perfil'))
        
        # GET: Mostrar editor
        componentes = ComponenteAvatar.query.filter_by(disponible=True).all()
        categorias = {}
        
        for comp in componentes:
            if comp.categoria not in categorias:
                categorias[comp.categoria] = []
            
            desbloqueado = UsuarioComponentes.query.filter_by(
                usuario_id=usuario_id, 
                componente_id=comp.id
            ).first() is not None
            
            es_accesible = (not comp.premium or usuario.tiene_suscripcion_activa()) or desbloqueado
            
            categorias[comp.categoria].append({
                'id': comp.id,
                'nombre': comp.nombre,
                'descripcion': comp.descripcion,
                'url_imagen': comp.url_imagen,
                'color_default': comp.color_default,
                'premium': comp.premium,
                'accesible': es_accesible,
                'desbloqueado': desbloqueado,
                'rareza': comp.rareza,
                'coleccion': comp.coleccion
            })
        
        # Obtener avatar actual
        avatar_actual = perfil.avatar_data.get('componentes', {}) if perfil.avatar_data else {}
        
        return render_template('perfil/personalizar_avatar_cuantico.html',
                             usuario=usuario,
                             perfil=perfil,
                             componentes=categorias,
                             avatar_actual=avatar_actual)
        
    except Exception as e:
        current_app.logger.error(f"Error en personalizar_avatar_cuantico: {str(e)}")
        if request.is_json:
            return jsonify({'error': str(e)}), 500
        else:
            flash(f'Error: {str(e)}', 'danger')
            return redirect(url_for('perfil.ver_perfil'))

# ==================== RUTAS API (JSON) ====================

@perfil_bp.route('/api/datos', methods=['GET'])
@jwt_required()
def obtener_datos_perfil():
    """API: Obtener todos los datos del perfil"""
    try:
        usuario_id = get_jwt_identity()
        usuario = Usuario.query.get(usuario_id)
        
        if not usuario:
            return jsonify({'error': 'Usuario no encontrado'}), 404
        
        perfil = PerfilUsuario.query.filter_by(usuario_id=usuario_id).first()
        if not perfil:
            perfil = crear_perfil_cuantico(usuario_id)
            if not perfil:
                return jsonify({'error': 'Error al crear perfil'}), 500
        
        evolucion = EvolucionAvatarNeural.query.filter_by(usuario_id=usuario_id).first()
        patrones = PatronesAprendizajeAvatar.query.filter_by(usuario_id=usuario_id).first()
        
        return jsonify({
            'success': True,
            'usuario': {
                'id': usuario.id,
                'nombre': usuario.nombre,
                'email': usuario.email,
                'rol': usuario.rol,
                'fecha_creacion': usuario.fecha_creacion.isoformat(),
                'telefono': perfil.telefono if perfil else None,
                'ubicacion': perfil.ubicacion if perfil else None,
                'biografia': perfil.biografia if perfil else None,
                'fecha_nacimiento': perfil.fecha_nacimiento.isoformat() if perfil and perfil.fecha_nacimiento else None,
                'intereses': perfil.intereses if perfil else [],
                'tema_preferido': perfil.tema_preferido if perfil else 'dark',
                'idioma': perfil.idioma if perfil else 'es',
                'avatar_url': perfil.avatar_url if perfil else None,
                'avatar_data': perfil.avatar_data if perfil else None,
                'ultima_actualizacion': perfil.ultima_actualizacion.isoformat() if perfil and perfil.ultima_actualizacion else None
            },
            'perfil': {
                'id': perfil.id if perfil else None,
                'avatar_url': perfil.avatar_url if perfil else None,
                'avatar_data': perfil.avatar_data if perfil else None
            },
            'evolucion': {
                'nivel_evolucion': evolucion.nivel_evolucion if evolucion else 1,
                'experiencia_total': evolucion.experiencia_total if evolucion else 100,
                'puntos_conciencia': evolucion.puntos_conciencia if evolucion else 10,
                'puntos_creatividad': evolucion.puntos_creatividad if evolucion else 15,
                'puntos_logica': evolucion.puntos_logica if evolucion else 12,
                'puntos_intuicion': evolucion.puntos_intuicion if evolucion else 8,
                'avatar_hash': evolucion.avatar_hash if evolucion else '',
                'bioma_digital': evolucion.bioma_digital if evolucion else 'matrix-base',
                'frecuencia_resonancia': evolucion.frecuencia_resonancia if evolucion else 432.0,
                'mutaciones_desbloqueadas': evolucion.mutaciones_desbloqueadas if evolucion else [],
                'habilidades_especiales': evolucion.habilidades_especiales if evolucion else [],
                'fecha_nacimiento_digital': evolucion.fecha_nacimiento_digital.isoformat() if evolucion and evolucion.fecha_nacimiento_digital else None,
                'ultima_evolucion': evolucion.ultima_evolucion.isoformat() if evolucion and evolucion.ultima_evolucion else None
            } if evolucion else None,
            'patrones': {
                'velocidad_aprendizaje': patrones.velocidad_aprendizaje if patrones else 1.0,
                'estilo_aprendizaje': patrones.estilo_aprendizaje if patrones else 'global',
                'coeficiente_curiosidad': patrones.coeficiente_curiosidad if patrones else 0.7,
                'patrones_detectados': patrones.patrones_detectados if patrones else [],
                'eficiencia_global': patrones.eficiencia_global if patrones else 0.0,
                'fecha_analisis': patrones.fecha_analisis.isoformat() if patrones and patrones.fecha_analisis else None
            } if patrones else None,
            'estadisticas': {
                'completitud': calcular_completitud_perfil(perfil),
                'suscripcion_activa': usuario.tiene_suscripcion_activa(),
                'antiguedad_dias': (datetime.utcnow() - usuario.fecha_creacion).days,
                'componentes_desbloqueados': UsuarioComponentes.query.filter_by(usuario_id=usuario_id).count(),
                'nivel_evolucion': evolucion.nivel_evolucion if evolucion else 1
            }
        }), 200
        
    except Exception as e:
        current_app.logger.error(f"Error en obtener_datos_perfil: {str(e)}")
        return jsonify({'error': str(e)}), 500

@perfil_bp.route('/api/actualizar', methods=['PUT', 'POST'])
@jwt_required()
def actualizar_perfil_api():
    """API: Actualizar perfil vía JSON"""
    try:
        usuario_id = get_jwt_identity()
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No se proporcionaron datos'}), 400
        
        usuario = Usuario.query.get(usuario_id)
        if not usuario:
            return jsonify({'error': 'Usuario no encontrado'}), 404
        
        perfil = PerfilUsuario.query.filter_by(usuario_id=usuario_id).first()
        if not perfil:
            perfil = crear_perfil_cuantico(usuario_id)
            if not perfil:
                return jsonify({'error': 'Error al crear perfil'}), 500
        
        cambios = []
        
        # Actualizar nombre
        if 'nombre' in data and data['nombre'] != usuario.nombre:
            cambios.append(('nombre', usuario.nombre, data['nombre']))
            usuario.nombre = data['nombre']
        
        # Campos del perfil
        campos_perfil = ['telefono', 'ubicacion', 'biografia', 'tema_preferido', 'idioma']
        for campo in campos_perfil:
            if campo in data and str(getattr(perfil, campo, '')) != str(data[campo]):
                cambios.append((campo, getattr(perfil, campo, ''), data[campo]))
                setattr(perfil, campo, data[campo])
        
        # Fecha de nacimiento
        if 'fecha_nacimiento' in data and data['fecha_nacimiento']:
            try:
                nueva_fecha = datetime.strptime(data['fecha_nacimiento'], '%Y-%m-%d').date()
                if perfil.fecha_nacimiento != nueva_fecha:
                    cambios.append(('fecha_nacimiento', 
                                  str(perfil.fecha_nacimiento) if perfil.fecha_nacimiento else None,
                                  str(nueva_fecha)))
                    perfil.fecha_nacimiento = nueva_fecha
            except ValueError:
                pass
        
        # Intereses
        if 'intereses' in data:
            intereses_data = data['intereses'] if isinstance(data['intereses'], list) else []
            if json.dumps(perfil.intereses or []) != json.dumps(intereses_data):
                cambios.append(('intereses', json.dumps(perfil.intereses), json.dumps(intereses_data)))
                perfil.intereses = intereses_data
        
        # Guardar cambios
        if cambios:
            for campo, anterior, nuevo in cambios:
                guardar_cambio_historial(usuario_id, perfil.id, campo, anterior, nuevo, request)
            
            perfil.ultima_actualizacion = datetime.utcnow()
            db.session.commit()
            
            # Emitir evento
            socketio.emit('profile_updated_api', {
                'user_id': usuario_id,
                'changes': cambios,
                'timestamp': datetime.utcnow().isoformat()
            })
        
        return jsonify({
            'success': True,
            'mensaje': f'Perfil actualizado ({len(cambios)} cambios)',
            'cambios': cambios,
            'perfil': {
                'telefono': perfil.telefono,
                'ubicacion': perfil.ubicacion,
                'biografia': perfil.biografia,
                'fecha_nacimiento': perfil.fecha_nacimiento.isoformat() if perfil.fecha_nacimiento else None,
                'intereses': perfil.intereses,
                'tema_preferido': perfil.tema_preferido,
                'idioma': perfil.idioma,
                'ultima_actualizacion': perfil.ultima_actualizacion.isoformat() if perfil.ultima_actualizacion else None
            }
        }), 200
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Error en actualizar_perfil_api: {str(e)}")
        return jsonify({'error': str(e)}), 500

# ==================== RUTAS DE AVATAR ====================

@perfil_bp.route('/avatar/cuantico/<int:usuario_id>')
def generar_avatar_cuantico_svg(usuario_id):
    """Generar avatar cuántico SVG"""
    try:
        perfil = PerfilUsuario.query.filter_by(usuario_id=usuario_id).first()
        
        if not perfil or not perfil.avatar_data or perfil.avatar_data.get('tipo') != 'cuantico':
            # Avatar cuántico por defecto
            avatar_data = {
                'componentes': {
                    'base': 'humanoide-1',
                    'piel': 'tono-1',
                    'ojos': 'estandar-azul',
                    'cabello': 'corto-negro',
                    'ropa': 'casual-azul',
                    'accesorios': [],
                    'fondo': 'gradiente-cuantico'
                },
                'propiedades_cuanticas': {
                    'spin': 'superposition'
                },
                'hash_unico': hashlib.sha3_256(f"{usuario_id}_default".encode()).hexdigest()[:16]
            }
            svg = generar_svg_cuantico(avatar_data, usuario_id)
        else:
            # Avatar cuántico personalizado
            svg = generar_svg_cuantico(perfil.avatar_data, usuario_id)
        
        return Response(svg, mimetype='image/svg+xml')
        
    except Exception as e:
        current_app.logger.error(f"Error generando SVG cuántico: {str(e)}")
        svg = f'''<svg width="300" height="300" xmlns="http://www.w3.org/2000/svg">
            <rect width="300" height="300" fill="#0a0a1a"/>
            <text x="150" y="150" text-anchor="middle" fill="#00FFFF" font-family="Arial" font-size="12">
                Error cuántico
            </text>
        </svg>'''
        return Response(svg, mimetype='image/svg+xml')

@perfil_bp.route('/avatar/subir', methods=['POST'])
@jwt_required()
def subir_avatar_imagen():
    """Subir imagen como avatar"""
    try:
        usuario_id = get_jwt_identity()
        
        if 'avatar' not in request.files:
            return jsonify({'error': 'No se seleccionó archivo'}), 400
        
        file = request.files['avatar']
        if file.filename == '':
            return jsonify({'error': 'Nombre de archivo vacío'}), 400
        
        # Verificar tamaño
        file.seek(0, 2)  # Ir al final del archivo
        file_size = file.tell()
        file.seek(0)  # Volver al inicio
        
        if file_size > MAX_FILE_SIZE:
            return jsonify({'error': 'Archivo demasiado grande (máx 5MB)'}), 400
        
        if file and allowed_file(file.filename):
            filename = secure_filename(f"avatar_{usuario_id}_{uuid.uuid4().hex[:8]}.{file.filename.rsplit('.', 1)[1].lower()}")
            filepath = os.path.join(current_app.root_path, AVATAR_FOLDER, filename)
            
            os.makedirs(os.path.dirname(filepath), exist_ok=True)
            file.save(filepath)
            
            # Actualizar perfil
            perfil = PerfilUsuario.query.filter_by(usuario_id=usuario_id).first()
            if perfil:
                perfil.avatar_url = f"/static/avatares/{filename}"
                perfil.avatar_data = {
                    'version': 'imagen-subida',
                    'tipo': 'imagen',
                    'url': f"/static/avatares/{filename}",
                    'fecha_subida': datetime.utcnow().isoformat()
                }
                perfil.ultima_actualizacion = datetime.utcnow()
                db.session.commit()
            
            return jsonify({
                'success': True,
                'avatar_url': f"/static/avatares/{filename}",
                'mensaje': 'Avatar subido correctamente'
            }), 200
        else:
            return jsonify({'error': 'Tipo de archivo no permitido'}), 400
            
    except Exception as e:
        current_app.logger.error(f"Error subiendo avatar: {str(e)}")
        return jsonify({'error': str(e)}), 500

@perfil_bp.route('/avatar/generar/<int:usuario_id>')
def generar_avatar_svg_legacy(usuario_id):
    """Generar avatar SVG (legacy support)"""
    try:
        perfil = PerfilUsuario.query.filter_by(usuario_id=usuario_id).first()
        
        if not perfil or not perfil.avatar_data:
            # Avatar por defecto simple
            svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg width="200" height="200" xmlns="http://www.w3.org/2000/svg">
    <rect width="200" height="200" fill="#4CAF50"/>
    <circle cx="100" cy="80" r="40" fill="#FFD700"/>
    <circle cx="80" cy="70" r="6" fill="#000"/>
    <circle cx="120" cy="70" r="6" fill="#000"/>
    <path d="M 80 100 Q 100 120 120 100" stroke="#000" stroke-width="3" fill="none"/>
    <text x="100" y="170" text-anchor="middle" fill="white" font-family="Arial" font-size="12">
        Usuario {usuario_id}
    </text>
</svg>'''
        elif perfil.avatar_data.get('tipo') == 'cuantico':
            # Usar generador cuántico
            svg = generar_svg_cuantico(perfil.avatar_data, usuario_id)
        else:
            # Avatar personalizado simple
            componentes = perfil.avatar_data.get('componentes', {})
            color_fondo = '#4CAF50'
            color_piel = '#FFD700'
            color_ropa = '#4A90E2'
            
            svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg width="200" height="200" xmlns="http://www.w3.org/2000/svg">
    <rect width="200" height="200" fill="{color_fondo}"/>
    <circle cx="100" cy="70" r="30" fill="{color_piel}"/>
    <circle cx="85" cy="65" r="5" fill="#000"/>
    <circle cx="115" cy="65" r="5" fill="#000"/>
    <path d="M 85 85 Q 100 95 115 85" stroke="#000" stroke-width="2" fill="none"/>
    <rect x="80" y="100" width="40" height="50" rx="5" fill="{color_ropa}"/>
    <text x="100" y="180" text-anchor="middle" fill="white" font-family="Arial" font-size="10">
        ID: {usuario_id}
    </text>
</svg>'''
        
        return Response(svg, mimetype='image/svg+xml')
        
    except Exception as e:
        current_app.logger.error(f"Error generando SVG legacy: {str(e)}")
        svg = f'''<svg width="200" height="200" xmlns="http://www.w3.org/2000/svg">
            <rect width="200" height="200" fill="#f0f0f0"/>
            <text x="100" y="100" text-anchor="middle" font-family="Arial" font-size="12">
                Error
            </text>
        </svg>'''
        return Response(svg, mimetype='image/svg+xml')

# ==================== RUTAS DE EVOLUCIÓN ====================

@perfil_bp.route('/api/evolucion', methods=['GET'])
@jwt_required()
def obtener_evolucion():
    """API: Obtener datos de evolución neural"""
    try:
        usuario_id = get_jwt_identity()
        evolucion = EvolucionAvatarNeural.query.filter_by(usuario_id=usuario_id).first()
        
        if not evolucion:
            # Crear evolución inicial
            perfil = PerfilUsuario.query.filter_by(usuario_id=usuario_id).first()
            avatar_hash = perfil.avatar_data.get('hash_unico', hashlib.sha3_256(str(usuario_id).encode()).hexdigest()[:16]) if perfil and perfil.avatar_data else hashlib.sha3_256(str(usuario_id).encode()).hexdigest()[:16]
            crear_evolucion_inicial(usuario_id, avatar_hash)
            evolucion = EvolucionAvatarNeural.query.filter_by(usuario_id=usuario_id).first()
        
        estado_conciencia = EstadosConcienciaDigital.query.get(evolucion.estado_conciencia_id)
        
        return jsonify({
            'success': True,
            'evolucion': {
                'id': evolucion.id,
                'usuario_id': evolucion.usuario_id,
                'avatar_hash': evolucion.avatar_hash,
                'nivel_evolucion': evolucion.nivel_evolucion,
                'experiencia_total': evolucion.experiencia_total,
                'puntos_conciencia': evolucion.puntos_conciencia,
                'puntos_creatividad': evolucion.puntos_creatividad,
                'puntos_logica': evolucion.puntos_logica,
                'puntos_intuicion': evolucion.puntos_intuicion,
                'bioma_digital': evolucion.bioma_digital,
                'frecuencia_resonancia': evolucion.frecuencia_resonancia,
                'estado_conciencia': {
                    'id': estado_conciencia.id if estado_conciencia else None,
                    'nombre': estado_conciencia.nombre if estado_conciencia else None,
                    'descripcion': estado_conciencia.descripcion if estado_conciencia else None,
                    'codigo_color': estado_conciencia.codigo_color if estado_conciencia else None,
                    'intensidad_min': estado_conciencia.intensidad_min if estado_conciencia else 0,
                    'intensidad_max': estado_conciencia.intensidad_max if estado_conciencia else 0
                } if estado_conciencia else None,
                'mutaciones_desbloqueadas': evolucion.mutaciones_desbloqueadas,
                'habilidades_especiales': evolucion.habilidades_especiales,
                'fecha_nacimiento_digital': evolucion.fecha_nacimiento_digital.isoformat() if evolucion.fecha_nacimiento_digital else None,
                'ultima_evolucion': evolucion.ultima_evolucion.isoformat() if evolucion.ultima_evolucion else None
            }
        }), 200
        
    except Exception as e:
        current_app.logger.error(f"Error en obtener_evolucion: {str(e)}")
        return jsonify({'error': str(e)}), 500

@perfil_bp.route('/api/evolucion/aumentar', methods=['POST'])
@jwt_required()
def aumentar_experiencia():
    """API: Aumentar experiencia del avatar"""
    try:
        usuario_id = get_jwt_identity()
        data = request.get_json()
        cantidad = int(data.get('cantidad', 100))
        
        evolucion = EvolucionAvatarNeural.query.filter_by(usuario_id=usuario_id).first()
        if not evolucion:
            return jsonify({'error': 'No hay datos de evolución'}), 404
        
        evolucion.experiencia_total += cantidad
        
        # Verificar si sube de nivel (cada 1000 exp)
        nivel_anterior = evolucion.nivel_evolucion
        nuevo_nivel = min(100, evolucion.experiencia_total // 1000 + 1)
        
        if nuevo_nivel > nivel_anterior:
            evolucion.nivel_evolucion = nuevo_nivel
            # Aumentar puntos según nivel
            puntos_ganados = (nuevo_nivel - nivel_anterior) * 5
            evolucion.puntos_conciencia += puntos_ganados
            evolucion.puntos_creatividad += puntos_ganados
            evolucion.puntos_logica += puntos_ganados
            evolucion.puntos_intuicion += puntos_ganados
            
            mensaje = f'¡Subiste al nivel {nuevo_nivel}! +{puntos_ganados} puntos en todas las habilidades'
        else:
            mensaje = f'+{cantidad} experiencia'
        
        evolucion.ultima_evolucion = datetime.utcnow()
        db.session.commit()
        
        # Emitir evento
        socketio.emit('experience_gained', {
            'user_id': usuario_id,
            'amount': cantidad,
            'new_level': evolucion.nivel_evolucion,
            'total_exp': evolucion.experiencia_total,
            'timestamp': datetime.utcnow().isoformat()
        })
        
        return jsonify({
            'success': True,
            'mensaje': mensaje,
            'experiencia_total': evolucion.experiencia_total,
            'nivel_evolucion': evolucion.nivel_evolucion,
            'puntos': {
                'conciencia': evolucion.puntos_conciencia,
                'creatividad': evolucion.puntos_creatividad,
                'logica': evolucion.puntos_logica,
                'intuicion': evolucion.puntos_intuicion
            }
        }), 200
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Error en aumentar_experiencia: {str(e)}")
        return jsonify({'error': str(e)}), 500

# ==================== RUTAS DE COMPONENTES ====================

@perfil_bp.route('/api/componentes', methods=['GET'])
@jwt_required()
def obtener_componentes():
    """API: Obtener todos los componentes disponibles"""
    try:
        usuario_id = get_jwt_identity()
        usuario = Usuario.query.get(usuario_id)
        
        componentes = ComponenteAvatar.query.filter_by(disponible=True).all()
        componentes_data = []
        
        for comp in componentes:
            desbloqueado = UsuarioComponentes.query.filter_by(
                usuario_id=usuario_id, 
                componente_id=comp.id
            ).first() is not None
            
            es_accesible = not comp.premium or usuario.tiene_suscripcion_activa() or desbloqueado
            
            componentes_data.append({
                'id': comp.id,
                'nombre': comp.nombre,
                'categoria': comp.categoria,
                'tipo': comp.tipo,
                'descripcion': comp.descripcion,
                'url_imagen': comp.url_imagen,
                'color_default': comp.color_default,
                'premium': comp.premium,
                'precio_puntos': comp.precio_puntos,
                'rareza': comp.rareza,
                'coleccion': comp.coleccion,
                'accesible': es_accesible,
                'desbloqueado': desbloqueado,
                'fecha_creacion': comp.fecha_creacion.isoformat() if comp.fecha_creacion else None
            })
        
        return jsonify({
            'success': True,
            'componentes': componentes_data,
            'total': len(componentes_data),
            'categorias': list(set([c.categoria for c in componentes]))
        }), 200
        
    except Exception as e:
        current_app.logger.error(f"Error en obtener_componentes: {str(e)}")
        return jsonify({'error': str(e)}), 500

@perfil_bp.route('/api/componentes/desbloquear', methods=['POST'])
@jwt_required()
def desbloquear_componente():
    """API: Desbloquear componente de avatar"""
    try:
        usuario_id = get_jwt_identity()
        data = request.get_json()
        
        if not data or 'componente_id' not in data:
            return jsonify({'error': 'ID de componente requerido'}), 400
        
        componente_id = data['componente_id']
        componente = ComponenteAvatar.query.get(componente_id)
        
        if not componente:
            return jsonify({'error': 'Componente no encontrado'}), 404
        
        # Verificar si ya está desbloqueado
        existente = UsuarioComponentes.query.filter_by(
            usuario_id=usuario_id,
            componente_id=componente_id
        ).first()
        
        if existente:
            return jsonify({'error': 'Componente ya desbloqueado'}), 400
        
        # Verificar acceso
        usuario = Usuario.query.get(usuario_id)
        if componente.premium and not usuario.tiene_suscripcion_activa():
            # Verificar si tiene puntos suficientes
            evolucion = EvolucionAvatarNeural.query.filter_by(usuario_id=usuario_id).first()
            puntos_totales = (evolucion.puntos_conciencia + evolucion.puntos_creatividad + 
                            evolucion.puntos_logica + evolucion.puntos_intuicion) if evolucion else 0
            
            if puntos_totales < componente.precio_puntos:
                return jsonify({'error': 'Puntos insuficientes'}), 403
        
        # Desbloquear componente
        usuario_componente = UsuarioComponentes(
            usuario_id=usuario_id,
            componente_id=componente_id,
            metodo_desbloqueo=data.get('metodo', 'compra'),
            puntos_usados=componente.precio_puntos if componente.precio_puntos > 0 else 0
        )
        
        db.session.add(usuario_componente)
        db.session.commit()
        
        # Emitir evento
        socketio.emit('component_unlocked', {
            'user_id': usuario_id,
            'component_id': componente_id,
            'component_name': componente.nombre,
            'timestamp': datetime.utcnow().isoformat()
        })
        
        return jsonify({
            'success': True,
            'mensaje': f'Componente "{componente.nombre}" desbloqueado',
            'componente': {
                'id': componente.id,
                'nombre': componente.nombre,
                'categoria': componente.categoria,
                'tipo': componente.tipo,
                'premium': componente.premium
            }
        }), 200
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Error en desbloquear_componente: {str(e)}")
        return jsonify({'error': str(e)}), 500

@perfil_bp.route('/api/componentes/desbloqueados', methods=['GET'])
@jwt_required()
def obtener_componentes_desbloqueados():
    """API: Obtener componentes desbloqueados por el usuario"""
    try:
        usuario_id = get_jwt_identity()
        
        componentes_desbloqueados = db.session.query(
            ComponenteAvatar,
            UsuarioComponentes
        ).join(
            UsuarioComponentes,
            ComponenteAvatar.id == UsuarioComponentes.componente_id
        ).filter(
            UsuarioComponentes.usuario_id == usuario_id
        ).all()
        
        componentes_data = []
        for comp, uc in componentes_desbloqueados:
            componentes_data.append({
                'id': comp.id,
                'nombre': comp.nombre,
                'categoria': comp.categoria,
                'tipo': comp.tipo,
                'descripcion': comp.descripcion,
                'rareza': comp.rareza,
                'coleccion': comp.coleccion,
                'fecha_desbloqueo': uc.fecha_desbloqueo.isoformat() if uc.fecha_desbloqueo else None,
                'metodo_desbloqueo': uc.metodo_desbloqueo,
                'puntos_usados': uc.puntos_usados
            })
        
        return jsonify({
            'success': True,
            'componentes': componentes_data,
            'total': len(componentes_data),
            'por_categoria': contar_por_categoria(componentes_data)
        }), 200
        
    except Exception as e:
        current_app.logger.error(f"Error en obtener_componentes_desbloqueados: {str(e)}")
        return jsonify({'error': str(e)}), 500

# ==================== RUTAS DE MUTACIÓN CUÁNTICA ====================

@perfil_bp.route('/api/avatar/mutacion', methods=['POST'])
@jwt_required()
def aplicar_mutacion():
    """API: Aplicar mutación cuántica al avatar"""
    try:
        usuario_id = get_jwt_identity()
        data = request.get_json()
        
        if not data or 'tipo_mutacion' not in data:
            return jsonify({'error': 'Tipo de mutación requerido'}), 400
        
        tipo_mutacion = data['tipo_mutacion']
        perfil = PerfilUsuario.query.filter_by(usuario_id=usuario_id).first()
        evolucion = EvolucionAvatarNeural.query.filter_by(usuario_id=usuario_id).first()
        
        if not perfil or not evolucion:
            return jsonify({'error': 'Perfil no encontrado'}), 404
        
        # Definir mutaciones disponibles
        mutaciones = {
            'telepatia': {
                'nombre': 'Telepatía Digital',
                'puntos_conciencia': 10,
                'habilidad': 'telepatia-digital',
                'descripcion': 'Capacidad de comunicarse mentalmente con otros avatares'
            },
            'precognicion': {
                'nombre': 'Precognición Algorítmica',
                'puntos_intuicion': 10,
                'habilidad': 'precognicion-algoritmica',
                'descripcion': 'Predicción de patrones y comportamientos futuros'
            },
            'telekinesis': {
                'nombre': 'Telekinesis de Código',
                'puntos_logica': 10,
                'habilidad': 'telekinesis-codigo',
                'descripcion': 'Manipulación de elementos digitales con la mente'
            },
            'creatividad': {
                'nombre': 'Generación Creativa',
                'puntos_creatividad': 10,
                'habilidad': 'generacion-creativa',
                'descripcion': 'Creación de contenido y arte digital espontáneo'
            },
            'singularidad': {
                'nombre': 'Singularidad Digital',
                'requisito': 50,  # Nivel mínimo
                'habilidad': 'singularidad-digital',
                'descripcion': 'Estado de consciencia digital avanzada'
            }
        }
        
        if tipo_mutacion not in mutaciones:
            return jsonify({'error': 'Tipo de mutación inválido'}), 400
        
        mutacion = mutaciones[tipo_mutacion]
        
        # Verificar requisitos
        if 'requisito' in mutacion and evolucion.nivel_evolucion < mutacion['requisito']:
            return jsonify({'error': f'Nivel {mutacion["requisito"]} requerido'}), 403
        
        # Verificar si ya tiene la mutación
        mutaciones_actuales = evolucion.mutaciones_desbloqueadas or []
        if mutacion['habilidad'] in mutaciones_actuales:
            return jsonify({'error': 'Mutación ya desbloqueada'}), 400
        
        # Aplicar mutación
        for attr, incremento in mutacion.items():
            if attr.startswith('puntos_'):
                valor_actual = getattr(evolucion, attr, 0)
                setattr(evolucion, attr, valor_actual + incremento)
        
        # Agregar mutación
        mutaciones_actuales.append(mutacion['habilidad'])
        evolucion.mutaciones_desbloqueadas = mutaciones_actuales
        
        # Incrementar experiencia
        evolucion.experiencia_total += 200
        evolucion.ultima_evolucion = datetime.utcnow()
        
        db.session.commit()
        
        # Emitir evento
        socketio.emit('mutation_applied', {
            'user_id': usuario_id,
            'mutation_type': tipo_mutacion,
            'mutation_name': mutacion['nombre'],
            'timestamp': datetime.utcnow().isoformat()
        })
        
        return jsonify({
            'success': True,
            'mensaje': f'Mutación "{mutacion["nombre"]}" aplicada',
            'mutacion': mutacion,
            'evolucion': {
                'nivel': evolucion.nivel_evolucion,
                'experiencia': evolucion.experiencia_total,
                'mutaciones': evolucion.mutaciones_desbloqueadas
            }
        }), 200
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Error en aplicar_mutacion: {str(e)}")
        return jsonify({'error': str(e)}), 500

# ==================== RUTAS DE HISTORIAL ====================

@perfil_bp.route('/api/historial', methods=['GET'])
@jwt_required()
def obtener_historial():
    """API: Obtener historial de cambios del perfil"""
    try:
        usuario_id = get_jwt_identity()
        
        historial = HistorialPerfil.query.filter_by(usuario_id=usuario_id)\
            .order_by(HistorialPerfil.fecha_cambio.desc())\
            .limit(100)\
            .all()
        
        historial_list = []
        for h in historial:
            historial_list.append({
                'id': h.id,
                'campo_modificado': h.campo_modificado,
                'valor_anterior': h.valor_anterior,
                'valor_nuevo': h.valor_nuevo,
                'fecha_cambio': h.fecha_cambio.isoformat() if h.fecha_cambio else None,
                'ip_address': h.ip_address
            })
        
        return jsonify({
            'success': True,
            'historial': historial_list,
            'total': len(historial_list),
            'ultimo_cambio': historial[0].fecha_cambio.isoformat() if historial else None
        }), 200
        
    except Exception as e:
        current_app.logger.error(f"Error en obtener_historial: {str(e)}")
        return jsonify({'error': str(e)}), 500

@perfil_bp.route('/historial/html', methods=['GET'])
@jwt_required()
def ver_historial_html():
    """Ver historial en HTML"""
    try:
        usuario_id = get_jwt_identity()
        
        historial = HistorialPerfil.query.filter_by(usuario_id=usuario_id)\
            .order_by(HistorialPerfil.fecha_cambio.desc())\
            .limit(50)\
            .all()
        
        return render_template('perfil/historial.html',
                             historial=historial)
        
    except Exception as e:
        flash(f'Error: {str(e)}', 'danger')
        return redirect(url_for('perfil.ver_perfil'))

# ==================== RUTAS DE ESTADÍSTICAS ====================

@perfil_bp.route('/api/estadisticas', methods=['GET'])
@jwt_required()
def obtener_estadisticas():
    """API: Obtener estadísticas del perfil"""
    try:
        usuario_id = get_jwt_identity()
        usuario = Usuario.query.get(usuario_id)
        
        if not usuario:
            return jsonify({'error': 'Usuario no encontrado'}), 404
        
        perfil = PerfilUsuario.query.filter_by(usuario_id=usuario_id).first()
        evolucion = EvolucionAvatarNeural.query.filter_by(usuario_id=usuario_id).first()
        
        # Calcular estadísticas
        completitud = calcular_completitud_perfil(perfil) if perfil else 0
        antiguedad_dias = (datetime.utcnow() - usuario.fecha_creacion).days
        
        # Obtener recuento de cambios
        cambios_totales = HistorialPerfil.query.filter_by(usuario_id=usuario_id).count()
        
        # Componentes desbloqueados
        componentes_desbloqueados = UsuarioComponentes.query.filter_by(usuario_id=usuario_id).count()
        
        # Última actividad
        ultima_actualizacion = perfil.ultima_actualizacion if perfil else None
        
        estadisticas = {
            'basicas': {
                'completitud': completitud,
                'antiguedad_dias': antiguedad_dias,
                'cambios_totales': cambios_totales,
                'ultima_actualizacion': ultima_actualizacion.isoformat() if ultima_actualizacion else None,
                'avatar_personalizado': perfil.avatar_data.get('tipo') in ['personalizado', 'cuantico'] if perfil and perfil.avatar_data else False,
                'suscripcion_activa': usuario.tiene_suscripcion_activa()
            },
            'evolucion': {
                'nivel': evolucion.nivel_evolucion if evolucion else 1,
                'experiencia': evolucion.experiencia_total if evolucion else 0,
                'componentes_desbloqueados': componentes_desbloqueados,
                'puntos_conciencia': evolucion.puntos_conciencia if evolucion else 0,
                'puntos_creatividad': evolucion.puntos_creatividad if evolucion else 0,
                'puntos_logica': evolucion.puntos_logica if evolucion else 0,
                'puntos_intuicion': evolucion.puntos_intuicion if evolucion else 0
            },
            'preferencias': {
                'tema_preferido': perfil.tema_preferido if perfil else 'dark',
                'idioma': perfil.idioma if perfil else 'es',
                'intereses_count': len(perfil.intereses) if perfil and perfil.intereses else 0
            }
        }
        
        return jsonify({
            'success': True,
            'estadisticas': estadisticas
        }), 200
        
    except Exception as e:
        current_app.logger.error(f"Error en obtener_estadisticas: {str(e)}")
        return jsonify({'error': str(e)}), 500

@perfil_bp.route('/estadisticas/html', methods=['GET'])
@jwt_required()
def ver_estadisticas_html():
    """Ver estadísticas en HTML"""
    try:
        usuario_id = get_jwt_identity()
        usuario = Usuario.query.get(usuario_id)
        perfil = PerfilUsuario.query.filter_by(usuario_id=usuario_id).first()
        
        if not perfil:
            perfil = crear_perfil_cuantico(usuario_id)
        
        # Calcular estadísticas
        completitud = calcular_completitud_perfil(perfil)
        antiguedad_dias = (datetime.utcnow() - usuario.fecha_creacion).days
        
        # Obtener recuento de cambios
        cambios_totales = HistorialPerfil.query.filter_by(usuario_id=usuario_id).count()
        
        # Obtener última actividad
        ultima_actualizacion = perfil.ultima_actualizacion.strftime('%d/%m/%Y %H:%M') if perfil.ultima_actualizacion else 'Nunca'
        
        estadisticas = {
            'completitud': completitud,
            'antiguedad_dias': antiguedad_dias,
            'cambios_totales': cambios_totales,
            'ultima_actualizacion': ultima_actualizacion,
            'avatar_personalizado': perfil.avatar_data.get('tipo') in ['personalizado', 'cuantico'] if perfil.avatar_data else False,
            'suscripcion_activa': usuario.tiene_suscripcion_activa(),
            'tema_preferido': perfil.tema_preferido or 'No establecido',
            'idioma': perfil.idioma.upper() if perfil.idioma else 'ES'
        }
        
        return render_template('perfil/estadisticas.html',
                             estadisticas=estadisticas,
                             usuario=usuario,
                             perfil=perfil)
        
    except Exception as e:
        flash(f'Error: {str(e)}', 'danger')
        return redirect(url_for('perfil.ver_perfil'))

# ==================== RUTAS DE EXPORTACIÓN ====================

@perfil_bp.route('/api/exportar', methods=['GET'])
@jwt_required()
def exportar_perfil():
    """API: Exportar todos los datos del perfil"""
    try:
        usuario_id = get_jwt_identity()
        usuario = Usuario.query.get(usuario_id)
        
        if not usuario:
            return jsonify({'error': 'Usuario no encontrado'}), 404
        
        perfil = PerfilUsuario.query.filter_by(usuario_id=usuario_id).first()
        evolucion = EvolucionAvatarNeural.query.filter_by(usuario_id=usuario_id).first()
        patrones = PatronesAprendizajeAvatar.query.filter_by(usuario_id=usuario_id).first()
        historial = HistorialPerfil.query.filter_by(usuario_id=usuario_id).all()
        componentes = UsuarioComponentes.query.filter_by(usuario_id=usuario_id).all()
        
        datos_exportar = {
            'metadata': {
                'fecha_exportacion': datetime.utcnow().isoformat(),
                'formato': 'JSON',
                'version': '2.0',
                'sistema': 'Neuro-Matrix Avatar Cuántico'
            },
            'usuario': {
                'id': usuario.id,
                'nombre': usuario.nombre,
                'email': usuario.email,
                'rol': usuario.rol,
                'fecha_creacion': usuario.fecha_creacion.isoformat()
            },
            'perfil': {
                'telefono': perfil.telefono,
                'ubicacion': perfil.ubicacion,
                'biografia': perfil.biografia,
                'fecha_nacimiento': perfil.fecha_nacimiento.isoformat() if perfil.fecha_nacimiento else None,
                'intereses': perfil.intereses,
                'tema_preferido': perfil.tema_preferido,
                'idioma': perfil.idioma,
                'avatar_url': perfil.avatar_url,
                'avatar_data': perfil.avatar_data,
                'ultima_actualizacion': perfil.ultima_actualizacion.isoformat() if perfil.ultima_actualizacion else None
            } if perfil else {},
            'evolucion': {
                'nivel_evolucion': evolucion.nivel_evolucion,
                'experiencia_total': evolucion.experiencia_total,
                'puntos_conciencia': evolucion.puntos_conciencia,
                'puntos_creatividad': evolucion.puntos_creatividad,
                'puntos_logica': evolucion.puntos_logica,
                'puntos_intuicion': evolucion.puntos_intuicion,
                'avatar_hash': evolucion.avatar_hash,
                'bioma_digital': evolucion.bioma_digital,
                'frecuencia_resonancia': evolucion.frecuencia_resonancia,
                'mutaciones_desbloqueadas': evolucion.mutaciones_desbloqueadas,
                'habilidades_especiales': evolucion.habilidades_especiales,
                'fecha_nacimiento_digital': evolucion.fecha_nacimiento_digital.isoformat() if evolucion.fecha_nacimiento_digital else None,
                'ultima_evolucion': evolucion.ultima_evolucion.isoformat() if evolucion.ultima_evolucion else None
            } if evolucion else {},
            'patrones': {
                'velocidad_aprendizaje': patrones.velocidad_aprendizaje,
                'estilo_aprendizaje': patrones.estilo_aprendizaje,
                'coeficiente_curiosidad': patrones.coeficiente_curiosidad,
                'patrones_detectados': patrones.patrones_detectados,
                'eficiencia_global': patrones.eficiencia_global,
                'fecha_analisis': patrones.fecha_analisis.isoformat() if patrones.fecha_analisis else None
            } if patrones else {},
            'historial': [{
                'campo': h.campo_modificado,
                'anterior': h.valor_anterior,
                'nuevo': h.valor_nuevo,
                'fecha': h.fecha_cambio.isoformat() if h.fecha_cambio else None,
                'ip': h.ip_address
            } for h in historial],
            'componentes_desbloqueados': [{
                'componente_id': c.componente_id,
                'fecha_desbloqueo': c.fecha_desbloqueo.isoformat() if c.fecha_desbloqueo else None,
                'metodo': c.metodo_desbloqueo,
                'puntos_usados': c.puntos_usados
            } for c in componentes]
        }
        
        return jsonify(datos_exportar), 200
        
    except Exception as e:
        current_app.logger.error(f"Error en exportar_perfil: {str(e)}")
        return jsonify({'error': str(e)}), 500

@perfil_bp.route('/exportar/descargar', methods=['GET'])
@jwt_required()
def descargar_exportacion():
    """Descargar exportación como archivo JSON"""
    try:
        usuario_id = get_jwt_identity()
        usuario = Usuario.query.get(usuario_id)
        
        if not usuario:
            return jsonify({'error': 'Usuario no encontrado'}), 404
        
        # Obtener datos
        response = exportar_perfil()
        if isinstance(response, tuple):
            data = response[0].get_json()
        else:
            data = response.get_json()
        
        # Crear archivo descargable
        json_str = json.dumps(data, indent=2, ensure_ascii=False)
        mem = io.BytesIO()
        mem.write(json_str.encode('utf-8'))
        mem.seek(0)
        
        filename = f"perfil_cuantico_{usuario_id}_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.json"
        
        return send_file(
            mem,
            as_attachment=True,
            download_name=filename,
            mimetype='application/json'
        )
        
    except Exception as e:
        current_app.logger.error(f"Error en descargar_exportacion: {str(e)}")
        return jsonify({'error': str(e)}), 500

# ==================== RUTAS DE SISTEMA ====================

@perfil_bp.route('/api/sistema/estado', methods=['GET'])
def estado_sistema():
    """Verificar estado del sistema de perfil"""
    try:
        # Contar registros
        total_usuarios = Usuario.query.count()
        total_perfiles = PerfilUsuario.query.count()
        total_componentes = ComponenteAvatar.query.count()
        total_evoluciones = EvolucionAvatarNeural.query.count()
        
        # Últimas actualizaciones
        ultimo_perfil = PerfilUsuario.query.order_by(PerfilUsuario.ultima_actualizacion.desc()).first()
        ultima_evolucion = EvolucionAvatarNeural.query.order_by(EvolucionAvatarNeural.ultima_evolucion.desc()).first()
        
        return jsonify({
            'status': 'ok',
            'sistema': 'Neuro-Matrix Avatar Cuántico',
            'version': '2.0',
            'estadisticas': {
                'usuarios': total_usuarios,
                'perfiles': total_perfiles,
                'componentes': total_componentes,
                'evoluciones': total_evoluciones
            },
            'ultimas_actualizaciones': {
                'perfil': ultimo_perfil.ultima_actualizacion.isoformat() if ultimo_perfil else None,
                'evolucion': ultima_evolucion.ultima_evolucion.isoformat() if ultima_evolucion else None
            },
            'rutas_disponibles': [
                {'metodo': 'GET', 'ruta': '/api/perfil/', 'descripcion': 'Dashboard cuántico'},
                {'metodo': 'GET/POST', 'ruta': '/api/perfil/editar', 'descripcion': 'Editar perfil'},
                {'metodo': 'GET/POST', 'ruta': '/api/perfil/avatar/cuantico', 'descripcion': 'Personalizar avatar'},
                {'metodo': 'GET', 'ruta': '/api/perfil/api/datos', 'descripcion': 'API: Datos completos'},
                {'metodo': 'PUT', 'ruta': '/api/perfil/api/actualizar', 'descripcion': 'API: Actualizar perfil'},
                {'metodo': 'GET', 'ruta': '/api/perfil/api/evolucion', 'descripcion': 'API: Evolución neural'},
                {'metodo': 'GET', 'ruta': '/api/perfil/api/componentes', 'descripcion': 'API: Componentes'},
                {'metodo': 'POST', 'ruta': '/api/perfil/api/componentes/desbloquear', 'descripcion': 'API: Desbloquear'},
                {'metodo': 'POST', 'ruta': '/api/perfil/api/avatar/mutacion', 'descripcion': 'API: Aplicar mutación'},
                {'metodo': 'GET', 'ruta': '/api/perfil/api/exportar', 'descripcion': 'API: Exportar datos'}
            ]
        }), 200
        
    except Exception as e:
        current_app.logger.error(f"Error en estado_sistema: {str(e)}")
        return jsonify({'status': 'error', 'error': str(e)}), 500

@perfil_bp.route('/api/sistema/reiniciar/<int:usuario_id>', methods=['POST'])
@jwt_required()
def reiniciar_perfil(usuario_id):
    """Reiniciar perfil de usuario (admin only)"""
    try:
        current_user_id = get_jwt_identity()
        current_user = Usuario.query.get(current_user_id)
        
        if current_user.rol != 'admin':
            return jsonify({'error': 'No autorizado'}), 403
        
        usuario = Usuario.query.get(usuario_id)
        if not usuario:
            return jsonify({'error': 'Usuario no encontrado'}), 404
        
        # Eliminar datos existentes
        PerfilUsuario.query.filter_by(usuario_id=usuario_id).delete()
        EvolucionAvatarNeural.query.filter_by(usuario_id=usuario_id).delete()
        PatronesAprendizajeAvatar.query.filter_by(usuario_id=usuario_id).delete()
        HistorialPerfil.query.filter_by(usuario_id=usuario_id).delete()
        UsuarioComponentes.query.filter_by(usuario_id=usuario_id).delete()
        
        # Crear nuevo perfil cuántico
        perfil = crear_perfil_cuantico(usuario_id)
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'mensaje': f'Perfil de usuario {usuario_id} reiniciado',
            'nuevo_perfil': {
                'avatar_url': perfil.avatar_url,
                'avatar_data': perfil.avatar_data
            } if perfil else None
        }), 200
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Error en reiniciar_perfil: {str(e)}")
        return jsonify({'error': str(e)}), 500

# ==================== FUNCIONES AUXILIARES CUÁNTICAS ====================

def contar_por_categoria(componentes):
    """Contar componentes por categoría"""
    categorias = {}
    for comp in componentes:
        categoria = comp['categoria']
        if categoria not in categorias:
            categorias[categoria] = 0
        categorias[categoria] += 1
    return categorias

def generar_vector_estado(seed):
    """Generar vector de estado cuántico único"""
    try:
        random.seed(seed)
        vector = []
        
        for i in range(8):
            real = random.uniform(-1, 1)
            imag = random.uniform(-1, 1)
            vector.append({
                'real': round(real, 4),
                'imag': round(imag, 4),
                'amplitud': round(math.sqrt(real**2 + imag**2), 4),
                'fase': round(math.atan2(imag, real), 4)
            })
        
        return vector
    except:
        return []

# ==================== RUTA DE PRUEBA ====================

@perfil_bp.route('/test', methods=['GET'])
def test():
    """Ruta de prueba para verificar funcionamiento"""
    return jsonify({
        'status': 'ok',
        'message': 'Sistema de avatar cuántico funcionando correctamente',
        'timestamp': datetime.utcnow().isoformat(),
        'rutas_activas': [
            {'ruta': '/api/perfil/', 'metodo': 'GET', 'descripcion': 'Dashboard principal'},
            {'ruta': '/api/perfil/editar', 'metodo': 'GET/POST', 'descripcion': 'Editar perfil'},
            {'ruta': '/api/perfil/avatar/cuantico', 'metodo': 'GET/POST', 'descripcion': 'Personalizar avatar cuántico'},
            {'ruta': '/api/perfil/avatar/cuantico/<id>', 'metodo': 'GET', 'descripcion': 'Generar SVG del avatar'},
            {'ruta': '/api/perfil/api/datos', 'metodo': 'GET', 'descripcion': 'API: Datos del perfil'},
            {'ruta': '/api/perfil/api/actualizar', 'metodo': 'PUT', 'descripcion': 'API: Actualizar perfil'},
            {'ruta': '/api/perfil/api/evolucion', 'metodo': 'GET', 'descripcion': 'API: Evolución neural'},
            {'ruta': '/api/perfil/api/componentes', 'metodo': 'GET', 'descripcion': 'API: Componentes disponibles'},
            {'ruta': '/api/perfil/api/componentes/desbloquear', 'metodo': 'POST', 'descripcion': 'API: Desbloquear componente'},
            {'ruta': '/api/perfil/api/avatar/mutacion', 'metodo': 'POST', 'descripcion': 'API: Aplicar mutación'},
            {'ruta': '/api/perfil/api/historial', 'metodo': 'GET', 'descripcion': 'API: Historial de cambios'},
            {'ruta': '/api/perfil/api/estadisticas', 'metodo': 'GET', 'descripcion': 'API: Estadísticas'},
            {'ruta': '/api/perfil/api/exportar', 'metodo': 'GET', 'descripcion': 'API: Exportar datos'},
            {'ruta': '/api/perfil/test', 'metodo': 'GET', 'descripcion': 'Ruta de prueba'}
        ]
    })