from flask import Blueprint, request, jsonify, render_template, Response
from flask_jwt_extended import jwt_required
from datetime import datetime
from api import db
from api.models_voip import VoIPCall, VoIPConfiguration
from api.voip_service import VoIPService, WebRTCService
from api.jwt_utils import get_current_user_id, get_current_user_claims

voip_bp = Blueprint('voip', __name__, url_prefix='/api/voip')

voip_service = VoIPService()
webrtc_service = WebRTCService()

@voip_bp.route('/ui', methods=['GET'])
def voip_softphone_ui():
    """Renderiza la interfaz web del softphone"""
    return render_template('voip_softphone.html')

@voip_bp.route('/token', methods=['GET'])
@jwt_required()
def get_voip_token():
    """Obtener token de acceso para cliente VoIP"""
    try:
        user_claims = get_current_user_claims()
        user_id = user_claims['id']
        user_name = user_claims.get('nombre', 'Usuario')

        identity = f"user_{user_id}"
        token = voip_service.generate_access_token(identity)
        ice_servers = webrtc_service.get_ice_servers()

        return jsonify({
            'success': True,
            'token': token,
            'identity': identity,
            'user_id': user_id,
            'user_name': user_name,
            'ice_servers': ice_servers,
            'mode': 'webrtc_p2p',
            'message': 'Token VoIP generado correctamente'
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@voip_bp.route('/calls', methods=['GET'])
@jwt_required()
def get_calls():
    """Obtener historial de llamadas del usuario"""
    try:
        user_id = get_current_user_id()
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)

        query = VoIPCall.query.filter_by(user_id=user_id)
        query = query.order_by(VoIPCall.start_time.desc())

        pagination = query.paginate(page=page, per_page=per_page, error_out=False)

        return jsonify({
            'success': True,
            'calls': [call.to_dict() for call in pagination.items],
            'total': pagination.total,
            'pages': pagination.pages,
            'current_page': page
        }), 200

    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@voip_bp.route('/calls/<int:call_id>', methods=['GET'])
@jwt_required()
def get_call(call_id):
    """Obtener detalles de una llamada"""
    try:
        user_id = get_current_user_id()
        call = VoIPCall.query.filter_by(id=call_id, user_id=user_id).first()

        if not call:
            return jsonify({'success': False, 'error': 'Llamada no encontrada'}), 404

        return jsonify({'success': True, 'call': call.to_dict()}), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@voip_bp.route('/calls/register', methods=['POST'])
@jwt_required()
def register_call():
    """Registrar una llamada P2P en el CRM"""
    try:
        user_id = get_current_user_id()
        data = request.get_json()

        call = VoIPCall(
            call_sid=data.get('call_sid', f"call_{user_id}_{int(datetime.utcnow().timestamp())}"),
            from_number=data.get('from_number', f'user_{user_id}'),
            to_number=data.get('to_number'),
            direction=data.get('direction', 'outbound'),
            status=data.get('status', 'completed'),
            user_id=user_id,
            client_name=data.get('client_name'),
            duration=data.get('duration', 0),
            notes=data.get('notes')
        )

        db.session.add(call)
        db.session.commit()

        return jsonify({
            'success': True,
            'message': 'Llamada registrada en CRM',
            'call': call.to_dict()
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@voip_bp.route('/config', methods=['GET'])
@jwt_required()
def get_voip_config():
    """Obtener configuración VoIP del usuario"""
    try:
        user_id = get_current_user_id()
        config = VoIPConfiguration.query.filter_by(user_id=user_id).first()

        if not config:
            config = VoIPConfiguration(user_id=user_id)
            db.session.add(config)
            db.session.commit()

        return jsonify({'success': True, 'config': config.to_dict()}), 200

    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@voip_bp.route('/stats', methods=['GET'])
@jwt_required()
def get_voip_stats():
    """Obtener estadísticas de llamadas"""
    try:
        user_id = get_current_user_id()
        total_calls = VoIPCall.query.filter_by(user_id=user_id).count()
        calls = VoIPCall.query.filter_by(user_id=user_id).all()
        total_duration = sum(call.duration for call in calls if call.duration)

        return jsonify({
            'success': True,
            'total_calls': total_calls,
            'total_duration': total_duration,
            'avg_duration': total_duration / total_calls if total_calls > 0 else 0
        }), 200

    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@voip_bp.route('/voice', methods=['POST'])
def voice():
    """Webhook para llamadas entrantes"""
    try:
        from twilio.twiml.voice_response import VoiceResponse
        response = VoiceResponse()
        response.say("Hola, bienvenido a Uniagraria.")
        return Response(str(response), mimetype="text/xml")
    except:
        return Response("OK", mimetype="text/plain")
@voip_bp.route('/calls/<int:call_id>', methods=['DELETE'])
@jwt_required()
def delete_call(call_id):
    """Eliminar una llamada del historial"""
    try:
        user_id = get_current_user_id()
        call = VoIPCall.query.filter_by(id=call_id, user_id=user_id).first()

        if not call:
            return jsonify({'success': False, 'error': 'Llamada no encontrada'}), 404

        db.session.delete(call)
        db.session.commit()

        return jsonify({
            'success': True,
            'message': 'Llamada eliminada correctamente'
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@voip_bp.route('/calls/<int:call_id>/details', methods=['GET'])
@jwt_required()
def get_call_details(call_id):
    """Obtener detalles completos de una llamada"""
    try:
        user_id = get_current_user_id()
        call = VoIPCall.query.filter_by(id=call_id, user_id=user_id).first()

        if not call:
            return jsonify({'success': False, 'error': 'Llamada no encontrada'}), 404

        return jsonify({
            'success': True,
            'call': {
                'id': call.id,
                'call_sid': call.call_sid,
                'from_number': call.from_number,
                'to_number': call.to_number,
                'direction': call.direction,
                'status': call.status,
                'start_time': call.start_time.isoformat() if call.start_time else None,
                'answer_time': call.answer_time.isoformat() if call.answer_time else None,
                'end_time': call.end_time.isoformat() if call.end_time else None,
                'duration': call.duration,
                'client_name': call.client_name,
                'notes': call.notes,
                'created_at': call.created_at.isoformat() if call.created_at else None
            }
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500
@voip_bp.route('/calls/export', methods=['GET'])
def export_calls():
    """Exportar llamadas a CSV"""
    try:
        from flask import Response
        from flask_jwt_extended import decode_token
        import io
        import csv
        from datetime import timezone, timedelta
        
        # Obtener token de la URL
        token = request.args.get('token')
        if not token:
            return jsonify({'msg': 'Token requerido'}), 401
        
        # Decodificar token
        try:
            decoded = decode_token(token)
            user_id = int(decoded['sub'])
            rol = decoded.get('rol', 'user')
        except:
            return jsonify({'msg': 'Token inválido'}), 401
        
        # Definir zona horaria de Colombia (UTC-5)
        colombia_tz = timezone(timedelta(hours=-5))
        
        # Si es admin, obtener todas las llamadas, sino solo las del usuario
        if rol == 'admin':
            calls = VoIPCall.query.order_by(VoIPCall.start_time.desc()).all()
        else:
            calls = VoIPCall.query.filter_by(user_id=user_id).order_by(VoIPCall.start_time.desc()).all()
        
        # Crear CSV en memoria
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Encabezados
        writer.writerow([
            'ID',
            'Usuario ID',
            'Cliente',
            'Número Destino',
            'Dirección',
            'Duración (s)',
            'Duración (legible)',
            'Estado',
            'Fecha y Hora (Colombia)',
            'Notas'
        ])
        
        # Datos
        for call in calls:
            # Convertir a hora de Colombia
            start_time = call.start_time
            if start_time:
                # MySQL guarda en UTC, restamos 5 horas para Colombia
                start_time_colombia = start_time - timedelta(hours=5)
                fecha_str = start_time_colombia.strftime('%d/%m/%Y %I:%M:%S %p')
            else:
                fecha_str = 'N/A'
            
            # Calcular duración en formato legible
            if call.duration:
                minutes = call.duration // 60
                seconds = call.duration % 60
                duration_legible = f"{minutes}m {seconds}s"
            else:
                duration_legible = 'N/A'
            
            writer.writerow([
                call.id,
                call.user_id,
                call.client_name or 'N/A',
                call.to_number or 'N/A',
                'Saliente' if call.direction == 'outbound' else 'Entrante',
                call.duration or 0,
                duration_legible,
                call.status,
                fecha_str,
                call.notes or ''
            ])
        
        # Preparar respuesta
        output.seek(0)
        
        # Agregar BOM para que Excel reconozca UTF-8
        response_data = '\ufeff' + output.getvalue()
        
        return Response(
            response_data.encode('utf-8'),
            mimetype='text/csv',
            headers={
                'Content-Disposition': 'attachment; filename=llamadas_voip.csv',
                'Content-Type': 'text/csv; charset=utf-8'
            }
        )
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500 
