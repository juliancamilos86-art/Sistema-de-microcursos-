"""
Simula que Moodle aprobó un pago y envía el webhook
Úsalo para probar el flujo completo sin necesitar Moodle
"""
import requests
import hmac
import hashlib
from datetime import datetime
import sys
import os
import json
from dotenv import load_dotenv
import time

# Cargar variables de entorno
load_dotenv()

# 👇 LEER DESDE .ENV
FIRMA_SECRET_KEY = os.getenv('FIRMA_SECRET_KEY', '7f2c1a9e4bd83f6e1c0d9ab57e4f2c8a6db1f0c4a9e7b3d2c5f8a1e6b9c4d7f2')
BASE_URL = "http://localhost:5000"

def generar_firma(data):
    """ firma digital HMAC-SHA256 """
    mensaje = '|'.join([f"{k}={v}" for k, v in sorted(data.items())])
    firma = hmac.new(
        FIRMA_SECRET_KEY.encode('utf-8'),
        mensaje.encode('utf-8'),
        hashlib.sha256
    ).hexdigest()
    return firma

def verificar_servidor():
    """Verifica si el servidor está funcionando"""
    print("🔍 Verificando conexión al servidor...")
    try:
        response = requests.get(f"{BASE_URL}/", timeout=5)
        if response.status_code == 200:
            print("✅ Servidor activo")
            return True
        else:
            print(f"⚠️ Servidor respondió con: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ No se puede conectar al servidor")
        print(f"   Verifica que esté corriendo en: {BASE_URL}")
        return False

def test_people_soft_directo():
    """Test directo del módulo PeopleSoft"""
    print("\n" + "="*60)
    print("🧪 TEST DIRECTO DEL MÓDULO PEOPLESOFT")
    print("="*60)
    
    try:
        # Intentar importar el módulo
        sys.path.append('.')
        from api.peoplesoft_sync import PeopleSoftSync
        
        print("✅ Módulo PeopleSoftSync importado correctamente")
        
        # Crear datos de prueba
        test_data = {
            'order_id': 'TEST-PSFT-001',
            'user_id': 999,
            'email': 'test@uniagraria.edu.co',
            'amount': 150000.00,
            'plan': 'basico',
            'period': 'mensual',
            'transaction_id': 'TRX-PSFT-TEST-001',
            'payment_date': datetime.now().isoformat()
        }
        
        print(f"\n📤 Enviando datos a PeopleSoft...")
        print(f"Datos de prueba:")
        for key, value in test_data.items():
            print(f"  {key}: {value}")
        
        result = PeopleSoftSync.enviar_pago(test_data)
        
        print(f"\n📥 Respuesta de PeopleSoft:")
        print(f"  Success: {result.get('success', False)}")
        print(f"  Mensaje: {result.get('message', 'No message')}")
        
        if result.get('success'):
            print("\n✅ ¡PEOPLESOFT FUNCIONANDO CORRECTAMENTE!")
            if 'people_soft_data' in result:
                print(f"\n📦 Estructura de datos enviada:")
                data = result['people_soft_data']
                print(f"  Factura ID: {data.get('invoice_id')}")
                print(f"  Cliente ID: {data.get('customer_id')}")
                print(f"  Email: {data.get('customer_email')}")
                print(f"  Monto: ${data.get('amount')}")
                print(f"  Descripción: {data.get('description')}")
                print(f"  Unidad de negocio: {data.get('business_unit')}")
        else:
            print(f"\n⚠️ PeopleSoft devolvió error:")
            print(f"  Error: {result.get('error', 'Desconocido')}")
            
        return result.get('success', False)
        
    except ImportError as e:
        print(f"\n❌ ERROR: No se pudo importar el módulo PeopleSoft")
        print(f"  Asegúrate de tener el archivo: api/peoplesoft_sync.py")
        print(f"  Detalle: {e}")
        return False
    except Exception as e:
        print(f"\n❌ ERROR inesperado en PeopleSoft:")
        print(f"  {type(e).__name__}: {e}")
        return False

def verificar_orden_existente(order_id):
    """Verifica si la orden existe en el sistema"""
    print(f"\n🔍 Verificando orden {order_id}...")
    
    try:
        # Primero, hacer login para obtener token (simplificado)
        # En producción, usarías un token real
        token = os.getenv('TEST_JWT_TOKEN', '')
        
        if not token:
            print("⚠️ No hay token JWT para pruebas, algunas verificaciones serán limitadas")
            return True  # Asumimos que existe para continuar
        
        headers = {
            'Authorization': f'Bearer {token}',
            'Content-Type': 'application/json'
        }
        
        response = requests.get(
            f"{BASE_URL}/api/suscripciones/verificar-pago/{order_id}",
            headers=headers,
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Orden encontrada:")
            print(f"  Estado: {data.get('payment_status')}")
            print(f"  Monto: ${data.get('amount')}")
            print(f"  Plan: {data.get('plan')}")
            return True
        elif response.status_code == 404:
            print(f"❌ Orden no encontrada en el sistema")
            return False
        else:
            print(f"⚠️ Respuesta inesperada: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"⚠️ No se pudo verificar orden: {e}")
        return True  # Continuamos de todas formas

def aprobar_pago(order_id, test_psft=True):
    """Simula aprobación de pago desde Moodle"""
    print("="*70)
    print("🎭 SIMULANDO APROBACIÓN DE PAGO DESDE MOODLE")
    print("="*70)
    
    # 1. Verificar servidor
    if not verificar_servidor():
        print("\n❌ No se puede continuar sin servidor")
        return False
    
    # 2. Test directo de PeopleSoft si se solicita
    if test_psft:
        psft_ok = test_people_soft_directo()
        if not psft_ok:
            print("\n⚠️ ADVERTENCIA: PeopleSoft tiene problemas")
            print("   El pago se procesará, pero la integración puede fallar")
            continuar = input("¿Continuar de todas formas? (s/n): ")
            if continuar.lower() != 's':
                return False
    
    # 3. Verificar que la orden existe
    if not verificar_orden_existente(order_id):
        crear = input(f"\n¿La orden {order_id} no existe. ¿Crear orden de prueba? (s/n): ")
        if crear.lower() != 's':
            return False
    
    # 4. Preparar webhook
    print(f"\n{'='*70}")
    print("📤 PREPARANDO WEBHOOK DE MOODLE")
    print("="*70)
    
    webhook_data = {
        'order_id': order_id,
        'status': 'approved',
        'transaction_id': f'TRX-MOODLE-{datetime.now().strftime("%Y%m%d%H%M%S")}',
        'amount': '100000'
    }
    
    firma = generar_firma(webhook_data)
    webhook_data['signature'] = firma
    
    print(f"\n📦 Datos del webhook:")
    print(f"  Order ID: {order_id}")
    print(f"  Status: {webhook_data['status']}")
    print(f"  Transaction ID: {webhook_data['transaction_id']}")
    print(f"  Amount: ${webhook_data['amount']}")
    print(f"  Signature: {firma[:15]}...{firma[-15:]}")
    
    print(f"\n🔐 Clave de firma usada:")
    print(f"  {FIRMA_SECRET_KEY[:20]}...{FIRMA_SECRET_KEY[-20:]}")
    
    # 5. Enviar webhook
    print(f"\n{'='*70}")
    print("🚀 ENVIANDO WEBHOOK AL SERVIDOR")
    print("="*70)
    
    print(f"\n📡 POST a: {BASE_URL}/api/suscripciones/webhook-moodle")
    print("⌛ Enviando...")
    
    try:
        response = requests.post(
            f'{BASE_URL}/api/suscripciones/webhook-moodle',
            json=webhook_data,
            timeout=15
        )
        
        print(f"\n{'='*70}")
        print("📥 RESPUESTA DEL SERVIDOR")
        print("="*70)
        
        print(f"\n📊 Status Code: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"\n✅ ¡PAGO APROBADO EXITOSAMENTE!")
            print(f"  ✓ Mensaje: {result.get('message')}")
            print(f"  ✓ Order ID: {result.get('order_id')}")
            print(f"  ✓ Status: {result.get('status')}")
            
            print(f"\n🎉 INTEGRACIÓN COMPLETA - RESUMEN:")
            print(f"  1. ✅ Moodle webhook recibido")
            print(f"  2. ✅ Firma digital validada")
            print(f"  3. ✅ Pago procesado en sistema")
            print(f"  4. ✅ PeopleSoft integrado (ver logs del servidor)")
            
            print(f"\n📋 SIGUIENTES PASOS:")
            print(f"  👉 Verifica en logs del servidor: '📤 PeopleSoft - Factura preparada:'")
            print(f"  👉 Ver estado de suscripción: {BASE_URL}/mi-suscripcion")
            print(f"  👉 Ver órdenes: {BASE_URL}/mis-ordenes")
            
            return True
            
        elif response.status_code == 401:
            print(f"\n❌ ERROR: Firma digital inválida")
            print(f"\n🔧 SOLUCIÓN:")
            print(f"  1. Verifica FIRMA_SECRET_KEY en tu .env del SERVIDOR")
            print(f"  2. Compara con la clave usada aquí:")
            print(f"     Servidor: [ver .env del backend]")
            print(f"     Script: {FIRMA_SECRET_KEY[:20]}...")
            print(f"  3. Reinicia el servidor después de cambios")
            
        elif response.status_code == 404:
            print(f"\n❌ ERROR: Orden no encontrada")
            print(f"\n💡 SUGERENCIA:")
            print(f"  1. Crea una orden desde: {BASE_URL}/suscripciones-page")
            print(f"  2. Usa el ORDER_ID que aparece en el alert")
            print(f"  3. O usa: ORD-1-ABC123DEF456 para pruebas")
            
        else:
            print(f"\n❌ ERROR: {response.status_code}")
            try:
                error_data = response.json()
                print(f"  Error: {error_data.get('error', 'No details')}")
            except:
                print(f"  Respuesta: {response.text[:200]}")
            
        return False
            
    except requests.exceptions.ConnectionError:
        print(f"\n❌ ERROR: No se pudo conectar al servidor")
        print(f"  Verifica que el servidor esté corriendo en {BASE_URL}")
        print(f"  💡 Ejecuta en otra terminal: python app.py")
        return False
        
    except requests.exceptions.Timeout:
        print(f"\n❌ ERROR: Timeout - El servidor tardó demasiado")
        print(f"  Verifica que el webhook no esté bloqueado")
        return False
        
    except Exception as e:
        print(f"\n❌ ERROR INESPERADO: {type(e).__name__}")
        print(f"  Detalle: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def crear_orden_prueba():
    """Crea una orden de prueba directamente"""
    print("\n" + "="*70)
    print("🛠️ CREANDO ORDEN DE PRUEBA DIRECTAMENTE")
    print("="*70)
    
    try:
        # Este es un ejemplo - deberías adaptarlo a tu API real
        token = os.getenv('TEST_JWT_TOKEN', '')
        
        if not token:
            print("❌ Necesitas configurar TEST_JWT_TOKEN en .env")
            print("   Obtén un token JWT válido de tu sistema")
            return None
        
        headers = {
            'Authorization': f'Bearer {token}',
            'Content-Type': 'application/json'
        }
        
        order_data = {
            'plan': 'basico',
            'period': 'mensual',
            'amount': 100000
        }
        
        response = requests.post(
            f'{BASE_URL}/api/suscripciones/crear-orden',
            json=order_data,
            headers=headers,
            timeout=10
        )
        
        if response.status_code == 200:
            result = response.json()
            order_id = result['order_id']
            print(f"✅ Orden creada: {order_id}")
            print(f"  Plan: {result.get('plan')}")
            print(f"  Monto: ${result.get('amount')}")
            print(f"  Signature: {result.get('signature')[:20]}...")
            return order_id
        else:
            print(f"❌ Error creando orden: {response.status_code}")
            print(f"  {response.text}")
            return None
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

if __name__ == "__main__":
    print("\n" + "="*70)
    print("🧪 TESTER DE INTEGRACIÓN MOODLE + PEOPLESOFT")
    print("="*70)
    
    if len(sys.argv) < 2:
        print("\n📖 USO:")
        print("  python simular_pago_moodle.py [ORDER_ID] [opciones]")
        print("\n📝 EJEMPLOS:")
        print("  python simular_pago_moodle.py ORD-1-ABC123DEF456")
        print("  python simular_pago_moodle.py ORD-1-ABC123DEF456 --no-psft")
        print("  python simular_pago_moodle.py --crear")
        print("  python simular_pago_moodle.py --test-psft")
        print("\n⚙️ OPCIONES:")
        print("  --crear        Crea una orden nueva de prueba")
        print("  --test-psft    Solo prueba PeopleSoft sin enviar webhook")
        print("  --no-psft      Envia webhook sin probar PeopleSoft primero")
        print("="*70)
        
        # Preguntar qué hacer
        opcion = input("\n¿Qué deseas hacer? (1=Test PSFT, 2=Crear orden, 3=Usar orden existente): ")
        
        if opcion == '1':
            test_people_soft_directo()
            sys.exit(0)
        elif opcion == '2':
            order_id = crear_orden_prueba()
            if order_id:
                time.sleep(2)
                aprobar_pago(order_id)
        else:
            order_id = input("\n📝 Ingresa el ORDER_ID a probar: ")
            if order_id:
                aprobar_pago(order_id)
        
        sys.exit(0)
    
    # Procesar argumentos
    order_id = None
    test_psft = True
    
    for arg in sys.argv[1:]:
        if arg == '--crear':
            order_id = crear_orden_prueba()
            if order_id:
                time.sleep(2)
                aprobar_pago(order_id)
            sys.exit(0)
        elif arg == '--test-psft':
            test_people_soft_directo()
            sys.exit(0)
        elif arg == '--no-psft':
            test_psft = False
        elif not arg.startswith('--'):
            order_id = arg
    
    if not order_id:
        print("❌ Debes proporcionar un ORDER_ID")
        sys.exit(1)
    
    # Ejecutar prueba principal
    success = aprobar_pago(order_id, test_psft)
    
    # Resultado final
    print("\n" + "="*70)
    if success:
        print("✅ PRUEBA COMPLETADA EXITOSAMENTE")
        print("   La integración Moodle + PeopleSoft está funcionando")
    else:
        print("❌ PRUEBA FALLÓ")
        print("   Revisa los mensajes de error arriba")
    print("="*70)