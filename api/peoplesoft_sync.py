import os
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

class PeopleSoftSync:
    """Sincronización simple con PeopleSoft"""
    
    @staticmethod
    def enviar_pago(orden_data):
        """
        Envía datos de pago a PeopleSoft
        """
        try:
            # Extraer datos de la orden
            datos = {
                'order_id': orden_data.get('order_id'),
                'user_id': orden_data.get('user_id'),
                'email': orden_data.get('email'),
                'amount': orden_data.get('amount'),
                'plan': orden_data.get('plan'),
                'period': orden_data.get('period'),
                'transaction_id': orden_data.get('transaction_id'),
                'payment_date': orden_data.get('payment_date'),
                'timestamp': datetime.utcnow().isoformat()
            }
            
            # Formato estándar para PeopleSoft
            factura_psft = {
                "invoice_id": datos['order_id'],
                "customer_id": f"ALU{datos['user_id']}",
                "customer_email": datos['email'],
                "invoice_date": datetime.utcnow().strftime('%Y-%m-%d'),
                "amount": float(datos['amount']),
                "currency": "COP",
                "description": f"Suscripción {datos['plan']} - {datos['period']}",
                "payment_reference": datos['transaction_id'],
                "business_unit": "EDU",
                "status": "PAID"
            }
            
            # Registrar en logs (esto puedes cambiar por API real después)
            logger.info(f"📤 PeopleSoft - Factura preparada: {factura_psft}")
            
            return {
                'success': True,
                'message': 'Datos enviados a PeopleSoft',
                'invoice_id': datos['order_id'],
                'people_soft_data': factura_psft
            }
            
        except Exception as e:
            logger.error(f"❌ Error PeopleSoft: {e}")
            return {'success': False, 'error': str(e)}