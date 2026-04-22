"""
Rutas del CRM
"""
from flask import Blueprint, jsonify, request, render_template
from flask_jwt_extended import jwt_required, get_jwt_identity
from api import db
from api.models import Usuario, Curso
from api.models_crm import (
    Lead, ActividadCRM, Pipeline, Oportunidad,
    ConversacionBot, IntentBot, ConfiguracionBot
)
from api.jwt_utils import admin_required, get_current_user_id
from datetime import datetime, timedelta

crm_bp = Blueprint('crm', __name__, url_prefix='/api/crm')

# ============================================
# RUTAS DE VISTAS HTML
# ============================================

@crm_bp.route('/dashboard-page')
def dashboard_page():
    """PÃ¡gina del dashboard CRM"""
    return render_template('crm_dashboard.html')

@crm_bp.route('/leads-page')
def leads_page():
    """PÃ¡gina de gestiÃ³n de leads"""
    return render_template('crm_leads.html')

@crm_bp.route('/pipeline-page')
def pipeline_page():
    """PÃ¡gina del pipeline de ventas"""
    return render_template('crm_pipeline.html')

# ============================================
# API - LEADS
# ============================================

@crm_bp.route('/leads', methods=['GET'])
@jwt_required()
@admin_required()
def listar_leads():
    """Listar todos los leads con filtros"""
    try:
        # ParÃ¡metros de filtro
        estado = request.args.get('estado')
        temperatura = request.args.get('temperatura')
        origen = request.args.get('origen')
        asignado_a = request.args.get('asignado_a')
        
        # Query base
        query = Lead.query
        
        # Aplicar filtros
        if estado:
            query = query.filter_by(estado=estado)
        if temperatura:
            query = query.filter_by(temperatura=temperatura)
        if origen:
            query = query.filter_by(origen=origen)
        if asignado_a:
            query = query.filter_by(asignado_a=int(asignado_a))
        
        # Ordenar por fecha de creaciÃ³n descendente
        leads = query.order_by(Lead.fecha_creacion.desc()).all()
        
        return jsonify({
            'leads': [lead.to_dict() for lead in leads],
            'total': len(leads)
        }), 200
        
    except Exception as e:
        return jsonify({'msg': f'Error al listar leads: {str(e)}'}), 500


@crm_bp.route('/leads/<int:lead_id>', methods=['GET'])
@jwt_required()
@admin_required()
def obtener_lead(lead_id):
    """Obtener detalles de un lead especÃ­fico"""
    try:
        lead = Lead.query.get(lead_id)
        if not lead:
            return jsonify({'msg': 'Lead no encontrado'}), 404
        
        # Incluir actividades
        lead_data = lead.to_dict()
        lead_data['actividades'] = [act.to_dict() for act in lead.actividades]
        lead_data['oportunidades'] = [op.to_dict() for op in lead.oportunidades]
        
        return jsonify({'lead': lead_data}), 200
        
    except Exception as e:
        return jsonify({'msg': f'Error al obtener lead: {str(e)}'}), 500


@crm_bp.route('/leads', methods=['POST'])
def crear_lead():
    """Crear nuevo lead (puede ser pÃºblico desde formularios web)"""
    try:
        data = request.json
        
        # Validaciones
        if not data.get('nombre') or not data.get('email'):
            return jsonify({'msg': 'Nombre y email son requeridos'}), 400
        
        # Verificar si el email ya existe
        lead_existente = Lead.query.filter_by(email=data['email']).first()
        if lead_existente:
            return jsonify({'msg': 'Ya existe un lead con este email'}), 400
        
        # Crear lead
        nuevo_lead = Lead(
            nombre=data['nombre'],
            email=data['email'],
            telefono=data.get('telefono'),
            whatsapp=data.get('whatsapp'),
            origen=data.get('origen', 'web'),
            utm_source=data.get('utm_source'),
            utm_campaign=data.get('utm_campaign'),
            modalidad_interes=data.get('modalidad_interes'),
            curso_interes_id=data.get('curso_interes_id'),
            notas=data.get('notas'),
            preferencia_contacto=data.get('preferencia_contacto')
        )
        
        # Calcular lead score automÃ¡ticamente
        nuevo_lead.calcular_score()
        
        db.session.add(nuevo_lead)
        db.session.commit()
        
        # Crear actividad automÃ¡tica
        actividad = ActividadCRM(
            lead_id=nuevo_lead.id,
            tipo='nota',
            subtipo='automatico',
            asunto='Lead creado',
            descripcion=f'Lead captado desde {nuevo_lead.origen}',
            estado='completada'
        )
        db.session.add(actividad)
        db.session.commit()
        
        return jsonify({
            'msg': 'Lead creado exitosamente',
            'lead': nuevo_lead.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'msg': f'Error al crear lead: {str(e)}'}), 500


@crm_bp.route('/leads/<int:lead_id>', methods=['PUT'])
@jwt_required()
@admin_required()
def actualizar_lead(lead_id):
    """Actualizar informaciÃ³n de un lead"""
    try:
        lead = Lead.query.get(lead_id)
        if not lead:
            return jsonify({'msg': 'Lead no encontrado'}), 404
        
        data = request.json
        user_id = get_current_user_id()
        
        # Actualizar campos
        if 'nombre' in data:
            lead.nombre = data['nombre']
        if 'email' in data:
            lead.email = data['email']
        if 'telefono' in data:
            lead.telefono = data['telefono']
        if 'whatsapp' in data:
            lead.whatsapp = data['whatsapp']
        if 'estado' in data:
            lead.estado = data['estado']
        if 'temperatura' in data:
            lead.temperatura = data['temperatura']
        if 'prioridad' in data:
            lead.prioridad = data['prioridad']
        if 'modalidad_interes' in data:
            lead.modalidad_interes = data['modalidad_interes']
        if 'curso_interes_id' in data:
            lead.curso_interes_id = data['curso_interes_id']
        if 'presupuesto_estimado' in data:
            lead.presupuesto_estimado = data['presupuesto_estimado']
        if 'notas' in data:
            lead.notas = data['notas']
        if 'asignado_a' in data:
            lead.asignado_a = data['asignado_a']
        if 'fecha_proxima_accion' in data:
            lead.fecha_proxima_accion = datetime.fromisoformat(data['fecha_proxima_accion'])
        
        # Recalcular score
        lead.calcular_score()
        lead.fecha_ultimo_contacto = datetime.utcnow()
        
        db.session.commit()
        
        # Registrar actividad
        actividad = ActividadCRM(
            lead_id=lead.id,
            tipo='nota',
            asunto='Lead actualizado',
            descripcion='InformaciÃ³n del lead actualizada',
            creado_por_id=user_id
        )
        db.session.add(actividad)
        db.session.commit()
        
        return jsonify({
            'msg': 'Lead actualizado exitosamente',
            'lead': lead.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'msg': f'Error al actualizar lead: {str(e)}'}), 500


@crm_bp.route('/leads/<int:lead_id>', methods=['DELETE'])
@jwt_required()
@admin_required()
def eliminar_lead(lead_id):
    """Eliminar un lead"""
    try:
        lead = Lead.query.get(lead_id)
        if not lead:
            return jsonify({'msg': 'Lead no encontrado'}), 404
        
        db.session.delete(lead)
        db.session.commit()
        
        return jsonify({'msg': 'Lead eliminado exitosamente'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'msg': f'Error al eliminar lead: {str(e)}'}), 500


# ============================================
# API - ACTIVIDADES
# ============================================

@crm_bp.route('/leads/<int:lead_id>/actividades', methods=['POST'])
@jwt_required()
@admin_required()
def crear_actividad(lead_id):
    """Crear nueva actividad para un lead"""
    try:
        lead = Lead.query.get(lead_id)
        if not lead:
            return jsonify({'msg': 'Lead no encontrado'}), 404
        
        data = request.json
        user_id = get_current_user_id()
        
        actividad = ActividadCRM(
            lead_id=lead_id,
            tipo=data['tipo'],
            subtipo=data.get('subtipo'),
            asunto=data['asunto'],
            descripcion=data.get('descripcion'),
            resultado=data.get('resultado'),
            duracion_minutos=data.get('duracion_minutos'),
            estado=data.get('estado', 'completada'),
            creado_por_id=user_id
        )
        
        # Si es tarea futura
        if data.get('fecha_vencimiento'):
            actividad.fecha_vencimiento = datetime.fromisoformat(data['fecha_vencimiento'])
            actividad.estado = 'pendiente'
        
        db.session.add(actividad)
        
        # Actualizar fecha de Ãºltimo contacto del lead
        lead.fecha_ultimo_contacto = datetime.utcnow()
        lead.calcular_score()
        
        db.session.commit()
        
        return jsonify({
            'msg': 'Actividad creada exitosamente',
            'actividad': actividad.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'msg': f'Error al crear actividad: {str(e)}'}), 500


@crm_bp.route('/actividades/pendientes', methods=['GET'])
@jwt_required()
@admin_required()
def listar_actividades_pendientes():
    """Listar actividades pendientes"""
    try:
        # Actividades pendientes
        actividades = ActividadCRM.query.filter(
            ActividadCRM.estado == 'pendiente',
            ActividadCRM.fecha_vencimiento != None
        ).order_by(ActividadCRM.fecha_vencimiento.asc()).all()
        
        return jsonify({
            'actividades': [act.to_dict() for act in actividades],
            'total': len(actividades)
        }), 200
        
    except Exception as e:
        return jsonify({'msg': f'Error al listar actividades: {str(e)}'}), 500


# ============================================
# API - PIPELINE
# ============================================

@crm_bp.route('/pipeline/estados', methods=['GET'])
@jwt_required()
@admin_required()
def listar_estados_pipeline():
    """Listar estados del pipeline"""
    try:
        estados = Pipeline.query.filter_by(activo=True).order_by(Pipeline.orden).all()
        
        return jsonify({
            'estados': [estado.to_dict() for estado in estados]
        }), 200
        
    except Exception as e:
        return jsonify({'msg': f'Error al listar estados: {str(e)}'}), 500


@crm_bp.route('/oportunidades', methods=['GET'])
@jwt_required()
@admin_required()
def listar_oportunidades():
    """Listar oportunidades agrupadas por estado"""
    try:
        estados = Pipeline.query.filter_by(activo=True).order_by(Pipeline.orden).all()
        
        resultado = []
        total_valor = 0
        
        for estado in estados:
            oportunidades_estado = []
            valor_estado = 0
            
            for op in estado.oportunidades:
                oportunidades_estado.append(op.to_dict())
                valor_estado += op.valor_estimado or 0
            
            resultado.append({
                'estado': estado.to_dict(),
                'oportunidades': oportunidades_estado,
                'total_oportunidades': len(oportunidades_estado),
                'valor_total': valor_estado
            })
            
            total_valor += valor_estado
        
        return jsonify({
            'pipeline': resultado,
            'valor_total': total_valor
        }), 200
        
    except Exception as e:
        return jsonify({'msg': f'Error al listar oportunidades: {str(e)}'}), 500


@crm_bp.route('/oportunidades', methods=['POST'])
@jwt_required()
@admin_required()
def crear_oportunidad():
    """Crear nueva oportunidad"""
    try:
        data = request.json
        user_id = get_current_user_id()
        
        # Obtener primer estado del pipeline
        primer_estado = Pipeline.query.filter_by(activo=True).order_by(Pipeline.orden).first()
        
        oportunidad = Oportunidad(
            titulo=data['titulo'],
            lead_id=data.get('lead_id'),
            curso_id=data.get('curso_id'),
            pipeline_estado_id=data.get('pipeline_estado_id', primer_estado.id if primer_estado else None),
            valor_estimado=data.get('valor_estimado', 0),
            probabilidad=data.get('probabilidad', 50),
            tipo_suscripcion=data.get('tipo_suscripcion'),
            periodo=data.get('periodo'),
            asignado_a=data.get('asignado_a', user_id),
            notas=data.get('notas')
        )
        
        if data.get('fecha_cierre_estimada'):
            oportunidad.fecha_cierre_estimada = datetime.fromisoformat(data['fecha_cierre_estimada'])
        
        db.session.add(oportunidad)
        db.session.commit()
        
        return jsonify({
            'msg': 'Oportunidad creada exitosamente',
            'oportunidad': oportunidad.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'msg': f'Error al crear oportunidad: {str(e)}'}), 500


@crm_bp.route('/oportunidades/<int:oportunidad_id>/mover', methods=['PUT'])
@jwt_required()
@admin_required()
def mover_oportunidad(oportunidad_id):
    """Mover oportunidad a otro estado del pipeline"""
    try:
        oportunidad = Oportunidad.query.get(oportunidad_id)
        if not oportunidad:
            return jsonify({'msg': 'Oportunidad no encontrada'}), 404
        
        data = request.json
        nuevo_estado_id = data.get('pipeline_estado_id')
        
        if not nuevo_estado_id:
            return jsonify({'msg': 'pipeline_estado_id es requerido'}), 400
        
        nuevo_estado = Pipeline.query.get(nuevo_estado_id)
        if not nuevo_estado:
            return jsonify({'msg': 'Estado no encontrado'}), 404
        
        oportunidad.pipeline_estado_id = nuevo_estado_id
        
        # Si es estado final, actualizar fecha de cierre
        if nuevo_estado.es_final:
            oportunidad.fecha_cierre_real = datetime.utcnow()
            
            # Si ganÃ³, actualizar lead
            if nuevo_estado.tipo_final == 'ganado' and oportunidad.lead:
                oportunidad.lead.estado = 'convertido'
                oportunidad.lead.fecha_conversion = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify({
            'msg': 'Oportunidad movida exitosamente',
            'oportunidad': oportunidad.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'msg': f'Error al mover oportunidad: {str(e)}'}), 500


# ============================================
# API - ESTADÃSTICAS Y DASHBOARD
# ============================================

@crm_bp.route('/estadisticas', methods=['GET'])
@jwt_required()
@admin_required()
def estadisticas_crm():
    """Obtener estadÃ­sticas del CRM"""
    try:
        # Contar leads por estado
        total_leads = Lead.query.count()
        leads_nuevos = Lead.query.filter_by(estado='nuevo').count()
        leads_contactados = Lead.query.filter_by(estado='contactado').count()
        leads_convertidos = Lead.query.filter_by(estado='convertido').count()
        
        # Leads por temperatura
        leads_calientes = Lead.query.filter_by(temperatura='caliente').count()
        leads_tibios = Lead.query.filter_by(temperatura='tibio').count()
        leads_frios = Lead.query.filter_by(temperatura='frio').count()
        
        # Oportunidades
        total_oportunidades = Oportunidad.query.count()
        valor_total_pipeline = db.session.query(db.func.sum(Oportunidad.valor_estimado)).scalar() or 0
        
        # Oportunidades ganadas este mes
        inicio_mes = datetime.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        oportunidades_ganadas_mes = Oportunidad.query.join(Pipeline).filter(
            Pipeline.tipo_final == 'ganado',
            Oportunidad.fecha_cierre_real >= inicio_mes
        ).count()
        
        # Tasa de conversiÃ³n
        tasa_conversion = (leads_convertidos / total_leads * 100) if total_leads > 0 else 0
        
        return jsonify({
            'total_leads': total_leads,
            'leads_nuevos': leads_nuevos,
            'leads_contactados': leads_contactados,
            'leads_convertidos': leads_convertidos,
            'leads_calientes': leads_calientes,
            'leads_tibios': leads_tibios,
            'leads_frios': leads_frios,
            'total_oportunidades': total_oportunidades,
            'valor_total_pipeline': valor_total_pipeline,
            'oportunidades_ganadas_mes': oportunidades_ganadas_mes,
            'tasa_conversion': round(tasa_conversion, 2)
        }), 200
        
    except Exception as e:
        return jsonify({'msg': f'Error al obtener estadÃ­sticas: {str(e)}'}), 500


@crm_bp.route('/leads/proximas-acciones', methods=['GET'])
@jwt_required()
@admin_required()
def proximas_acciones():
    """Obtener leads que requieren acciÃ³n prÃ³ximamente"""
    try:
        hoy = datetime.now()
        proximos_7_dias = hoy + timedelta(days=7)
        
        # Leads con fecha prÃ³xima de acciÃ³n
        leads = Lead.query.filter(
            Lead.fecha_proxima_accion != None,
            Lead.fecha_proxima_accion <= proximos_7_dias,
            Lead.estado != 'convertido'
        ).order_by(Lead.fecha_proxima_accion).all()
        
        return jsonify({
            'leads': [lead.to_dict() for lead in leads],
            'total': len(leads)
        }), 200
        
    except Exception as e:
        return jsonify({'msg': f'Error al obtener prÃ³ximas acciones: {str(e)}'}), 500
