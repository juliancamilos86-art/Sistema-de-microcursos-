from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required
from datetime import datetime, timedelta
import hashlib
import secrets
import hmac
import os

suscripciones_bp = Blueprint('suscripciones', __name__, url_prefix='/api/suscripciones')

# Cargar clave secreta desde variables de entorno
FIRMA_SECRET_KEY = os.getenv('FIRMA_SECRET_KEY')

# Si no existe en .env, usar valor por defecto (solo desarrollo)
if not FIRMA_SECRET_KEY:
    FIRMA_SECRET_KEY = "7f2c1a9e4bd83f6e1c0d9ab57e4f2c8a6db1f0c4a9e7b3d2c5f8a1e6b9c4d7f2"
    print("⚠️  ADVERTENCIA: Usando clave de desarrollo. Configura FIRMA_SECRET_KEY en .env")

MOODLE_PAYMENT_URL = os.getenv('MOODLE_PAYMENT_URL', 'https://moodle.uniagraria.edu.co/payment/gateway')
RETURN_URL_SUCCESS = os.getenv('RETURN_URL_SUCCESS', 'http://localhost:5000/suscripciones-page?payment=success')
RETURN_URL_ERROR = os.getenv('RETURN_URL_ERROR', 'http://localhost:5000/suscripciones-page?payment=error')

print(f"🔐 Firma digital configurada: {FIRMA_SECRET_KEY[:20]}...{FIRMA_SECRET_KEY[-10:]}")


def generar_firma_digital(data):
    """
    Genera una firma digital HMAC-SHA256 para validar la integridad de los datos
    """
    mensaje = '|'.join([f"{k}={v}" for k, v in sorted(data.items())])
    
    firma = hmac.new(
        FIRMA_SECRET_KEY.encode('utf-8'),
        mensaje.encode('utf-8'),
        hashlib.sha256
    ).hexdigest()
    
    return firma


def verificar_firma_digital(data, firma_recibida):
    """
    Verifica que la firma digital sea válida
    """
    firma_calculada = generar_firma_digital(data)
    return hmac.compare_digest(firma_calculada, firma_recibida)


@suscripciones_bp.route('/crear-orden', methods=['POST'])
@jwt_required()
def crear_orden_pago():
    """
    Crea una orden de pago y genera la firma digital para enviar a Moodle
    """
    try:
        from api.jwt_utils import get_current_user_id
        from api.models import Usuario, OrdenPago
        from api import db
        
        user_id = get_current_user_id()
        data = request.get_json()
        
        plan = data.get('plan')
        period = data.get('period')
        amount = data.get('amount')
        
        if not all([plan, period, amount]):
            return jsonify({
                'success': False,
                'error': 'Faltan datos requeridos'
            }), 400
        
        planes_validos = ['basico', 'continuada', 'idiomas', 'homologable']
        periodos_validos = ['mensual', 'semestral', 'anual']
        
        if plan not in planes_validos:
            return jsonify({
                'success': False,
                'error': f'Plan inválido. Debe ser uno de: {", ".join(planes_validos)}'
            }), 400
            
        if period not in periodos_validos:
            return jsonify({
                'success': False,
                'error': f'Período inválido. Debe ser uno de: {", ".join(periodos_validos)}'
            }), 400
        
        usuario = Usuario.query.get(user_id)
        if not usuario:
            return jsonify({
                'success': False,
                'error': 'Usuario no encontrado'
            }), 404
        
        order_id = f"ORD-{user_id}-{secrets.token_hex(8).upper()}"
        
        orden = OrdenPago(
            order_id=order_id,
            usuario_id=user_id,
            plan=plan,
            period=period,
            amount=amount,
            status='pending',
            created_at=datetime.utcnow()
        )
        db.session.add(orden)
        db.session.commit()
        
        datos_firma = {
            'order_id': order_id,
            'user_id': str(user_id),
            'amount': str(amount),
            'plan': plan,
            'period': period,
            'timestamp': datetime.utcnow().isoformat()
        }
        
        signature = generar_firma_digital(datos_firma)
        orden.signature = signature
        db.session.commit()
        
        return jsonify({
            'success': True,
            'order_id': order_id,
            'signature': signature,
            'amount': amount,
            'plan': plan,
            'period': period,
            'user_id': user_id,
            'moodle_payment_url': MOODLE_PAYMENT_URL,
            'timestamp': datos_firma['timestamp']
        }), 200
        
    except Exception as e:
        from api import db
        db.session.rollback()
        print(f"❌ ERROR en crear_orden_pago: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': f'Error al crear orden: {str(e)}'
        }), 500


@suscripciones_bp.route('/webhook-moodle', methods=['POST'])
def webhook_moodle():
    """
    Recibe notificaciones de Moodle cuando un pago es procesado
    """
    try:
        from api.models import OrdenPago, Usuario
        from api import db
        
        data = request.get_json()
        
        print(f"📥 Webhook recibido de Moodle: {data}")
        
        order_id = data.get('order_id')
        status = data.get('status')
        transaction_id = data.get('transaction_id')
        firma_recibida = data.get('signature')
        amount = data.get('amount')
        
        if not all([order_id, status, firma_recibida]):
            return jsonify({
                'success': False,
                'error': 'Datos incompletos'
            }), 400
        
        orden = OrdenPago.query.filter_by(order_id=order_id).first()
        if not orden:
            return jsonify({
                'success': False,
                'error': 'Orden no encontrada'
            }), 404
        
        datos_verificacion = {
            'order_id': order_id,
            'status': status,
            'transaction_id': transaction_id,
            'amount': str(amount)
        }
        
        if not verificar_firma_digital(datos_verificacion, firma_recibida):
            print(f"⚠️ ALERTA: Firma digital inválida para orden {order_id}")
            return jsonify({
                'success': False,
                'error': 'Firma digital inválida'
            }), 401
        
        orden.status = status
        orden.transaction_id = transaction_id
        orden.payment_date = datetime.utcnow()
        
        if status == 'approved':
            usuario = Usuario.query.get(orden.usuario_id)
            if usuario:
                if orden.period == 'mensual':
                    expiration = datetime.utcnow() + timedelta(days=30)
                elif orden.period == 'semestral':
                    expiration = datetime.utcnow() + timedelta(days=180)
                elif orden.period == 'anual':
                    expiration = datetime.utcnow() + timedelta(days=365)
                else:
                    expiration = datetime.utcnow() + timedelta(days=30)
                
                usuario.tipo_suscripcion = orden.plan
                usuario.fecha_suscripcion = datetime.utcnow()
                usuario.fecha_expiracion = expiration
                
                print(f"✅ Suscripción activada para usuario {usuario.email}")
        # Integración con PeopleSoft (NO BLOQUEANTE)
                try:
                    from api.peoplesoft_sync import PeopleSoftSync
                    psft_result = PeopleSoftSync.enviar_pago({
                        'order_id': order_id,
                        'user_id': orden.usuario_id,
                        'email': usuario.email,
                        'amount': orden.amount,
                        'plan': orden.plan,
                        'period': orden.period,
                        'transaction_id': transaction_id,
                        'payment_date': datetime.utcnow().isoformat()
                    })
                    print(f"📤 PeopleSoft: {psft_result.get('message')}")
                except Exception as psft_error:
                    print(f"⚠️ Nota: PeopleSoft error (no crítico): {psft_error}")
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Pago procesado correctamente',
            'order_id': order_id,
            'status': status
        }), 200
        
    except Exception as e:
        from api import db
        db.session.rollback()
        print(f"❌ ERROR en webhook_moodle: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@suscripciones_bp.route('/verificar-pago/<order_id>', methods=['GET'])
@jwt_required()
def verificar_pago(order_id):
    """Verifica el estado de un pago específico"""
    try:
        from api.jwt_utils import get_current_user_id
        from api.models import OrdenPago
        
        user_id = get_current_user_id()
        
        orden = OrdenPago.query.filter_by(
            order_id=order_id,
            usuario_id=user_id
        ).first()
        
        if not orden:
            return jsonify({
                'success': False,
                'error': 'Orden no encontrada'
            }), 404
        
        return jsonify({
            'success': True,
            'order_id': orden.order_id,
            'payment_status': orden.status,
            'transaction_id': orden.transaction_id,
            'amount': orden.amount,
            'plan': orden.plan,
            'period': orden.period,
            'created_at': orden.created_at.isoformat(),
            'payment_date': orden.payment_date.isoformat() if orden.payment_date else None
        }), 200
        
    except Exception as e:
        print(f"❌ ERROR en verificar_pago: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@suscripciones_bp.route('/estado', methods=['GET'])
@jwt_required()
def estado_suscripcion():
    """Obtener estado de suscripción del usuario"""
    try:
        from api.jwt_utils import get_current_user_id
        from api.models import Usuario
        
        user_id = get_current_user_id()
        usuario = Usuario.query.get(user_id)
        
        if not usuario:
            return jsonify({
                'success': False,
                'error': 'Usuario no encontrado'
            }), 404
        
        activa = False
        if usuario.fecha_expiracion:
            activa = usuario.fecha_expiracion > datetime.utcnow()
        
        return jsonify({
            'success': True,
            'subscription': {
                'active': activa,
                'plan': usuario.tipo_suscripcion,
                'start_date': usuario.fecha_suscripcion.isoformat() if usuario.fecha_suscripcion else None,
                'expiration': usuario.fecha_expiracion.isoformat() if usuario.fecha_expiracion else None
            }
        }), 200
        
    except Exception as e:
        print(f"❌ ERROR en estado_suscripcion: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@suscripciones_bp.route('/mis-ordenes', methods=['GET'])
@jwt_required()
def mis_ordenes():
    """Obtiene todas las órdenes de pago del usuario"""
    try:
        from api.jwt_utils import get_current_user_id
        from api.models import OrdenPago
        
        user_id = get_current_user_id()
        ordenes = OrdenPago.query.filter_by(usuario_id=user_id).order_by(OrdenPago.created_at.desc()).all()
        
        return jsonify({
            'success': True,
            'orders': [orden.to_dict() for orden in ordenes]
        }), 200
        
    except Exception as e:
        print(f"❌ ERROR en mis_ordenes: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
@suscripciones_bp.route('/psft-test/<order_id>', methods=['GET'])
@jwt_required()
def test_peoplesoft(order_id):
    """
    Endpoint de prueba para PeopleSoft
    """
    try:
        from api.jwt_utils import get_current_user_id
        from api.models import OrdenPago, Usuario
        from api.peoplesoft_sync import PeopleSoftSync
        
        user_id = get_current_user_id()
        
        # Verificar orden
        orden = OrdenPago.query.filter_by(
            order_id=order_id,
            usuario_id=user_id
        ).first()
        
        if not orden:
            return jsonify({'success': False, 'error': 'Orden no encontrada'}), 404
        
        # Obtener usuario
        usuario = Usuario.query.get(orden.usuario_id)
        
        # Enviar a PeopleSoft
        result = PeopleSoftSync.enviar_pago({
            'order_id': orden.order_id,
            'user_id': orden.usuario_id,
            'email': usuario.email,
            'amount': orden.amount,
            'plan': orden.plan,
            'period': orden.period,
            'transaction_id': orden.transaction_id,
            'payment_date': orden.payment_date.isoformat() if orden.payment_date else None
        })
        
        return jsonify({
            'success': True,
            'order': orden.order_id,
            'user': usuario.email,
            'people_soft': result
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500    