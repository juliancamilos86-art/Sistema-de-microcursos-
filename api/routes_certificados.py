from flask import Blueprint, jsonify, send_file, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from .models import db, Certificado, Inscripcion, Usuario, Curso
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, landscape
from reportlab.pdfgen import canvas
import io
import uuid

certificados_bp = Blueprint('certificados', __name__, url_prefix='/api/certificados')

def generar_pdf_certificado(certificado, usuario, curso, inscripcion):
    """Genera un PDF profesional del certificado"""
    
    # Crear buffer en memoria
    buffer = io.BytesIO()
    
    # Configurar página en horizontal (landscape)
    pdf = canvas.Canvas(buffer, pagesize=landscape(letter))
    width, height = landscape(letter)
    
    # ==================== FONDO Y BORDE ====================
    # Borde decorativo exterior (dorado)
    pdf.setStrokeColor(colors.HexColor('#fbbf24'))
    pdf.setLineWidth(8)
    pdf.rect(30, 30, width - 60, height - 60, stroke=1, fill=0)
    
    # Borde interior (verde)
    pdf.setStrokeColor(colors.HexColor('#0f9d58'))
    pdf.setLineWidth(2)
    pdf.rect(40, 40, width - 80, height - 80, stroke=1, fill=0)
    
    # ==================== ENCABEZADO ====================
    # Logo o ícono (simulado con texto)
    pdf.setFont("Helvetica-Bold", 40)
    pdf.setFillColor(colors.HexColor('#0f9d58'))
    pdf.drawCentredString(width / 2, height - 80, "🎓")
    
    # Título "CERTIFICADO"
    pdf.setFont("Helvetica-Bold", 48)
    pdf.setFillColor(colors.HexColor('#0b6f0b'))
    pdf.drawCentredString(width / 2, height - 130, "CERTIFICADO")
    
    # Subtítulo
    pdf.setFont("Helvetica", 16)
    pdf.setFillColor(colors.HexColor('#4a5568'))
    pdf.drawCentredString(width / 2, height - 155, "DE FINALIZACION DE CURSO")
    
    # ==================== LÍNEA DECORATIVA ====================
    pdf.setStrokeColor(colors.HexColor('#fbbf24'))
    pdf.setLineWidth(2)
    pdf.line(width / 2 - 150, height - 170, width / 2 + 150, height - 170)
    
    # ==================== CUERPO DEL CERTIFICADO ====================
    y_position = height - 220
    
    # "Se otorga el presente certificado a"
    pdf.setFont("Helvetica", 14)
    pdf.setFillColor(colors.HexColor('#1a202c'))
    pdf.drawCentredString(width / 2, y_position, "Se otorga el presente certificado a")
    
    y_position -= 40
    
    # Nombre del usuario (destacado)
    pdf.setFont("Helvetica-Bold", 32)
    pdf.setFillColor(colors.HexColor('#0f9d58'))
    nombre_upper = usuario.nombre.upper()
    pdf.drawCentredString(width / 2, y_position, nombre_upper)
    
    # Línea debajo del nombre
    y_position -= 5
    pdf.setStrokeColor(colors.HexColor('#0f9d58'))
    pdf.setLineWidth(1)
    nombre_width = pdf.stringWidth(nombre_upper, "Helvetica-Bold", 32)
    pdf.line(width / 2 - nombre_width / 2 - 20, y_position, 
             width / 2 + nombre_width / 2 + 20, y_position)
    
    y_position -= 50
    
    # Texto principal
    pdf.setFont("Helvetica", 14)
    pdf.setFillColor(colors.HexColor('#1a202c'))
    
    texto1 = "Por haber completado satisfactoriamente el curso"
    pdf.drawCentredString(width / 2, y_position, texto1)
    
    y_position -= 35
    
    # Nombre del curso (destacado)
    pdf.setFont("Helvetica-Bold", 18)
    pdf.setFillColor(colors.HexColor('#0f6cbf'))
    
    # Dividir el nombre del curso si es muy largo
    nombre_curso = curso.nombre
    if len(nombre_curso) > 50:
        palabras = nombre_curso.split()
        linea1 = ""
        linea2 = ""
        for palabra in palabras:
            if len(linea1 + palabra) < 50:
                linea1 += palabra + " "
            else:
                linea2 += palabra + " "
        pdf.drawCentredString(width / 2, y_position, linea1.strip())
        y_position -= 25
        if linea2.strip():
            pdf.drawCentredString(width / 2, y_position, linea2.strip())
    else:
        pdf.drawCentredString(width / 2, y_position, nombre_curso)
    
    y_position -= 40
    
    # Información adicional
    pdf.setFont("Helvetica", 12)
    pdf.setFillColor(colors.HexColor('#4a5568'))
    
    # Fecha de emisión
    fecha_emision = certificado.fecha_emision.strftime("%d de %B de %Y")
    meses = {
        'January': 'enero', 'February': 'febrero', 'March': 'marzo',
        'April': 'abril', 'May': 'mayo', 'June': 'junio',
        'July': 'julio', 'August': 'agosto', 'September': 'septiembre',
        'October': 'octubre', 'November': 'noviembre', 'December': 'diciembre'
    }
    for eng, esp in meses.items():
        fecha_emision = fecha_emision.replace(eng, esp)
    
    pdf.drawCentredString(width / 2, y_position, f"Otorgado el {fecha_emision}")
    
    y_position -= 25
    
    # Duración del curso (si está disponible)
    if curso.duracion:
        pdf.drawCentredString(width / 2, y_position, f"Duracion del curso: {curso.duracion} horas academicas")
        y_position -= 25
    
    # Progreso completado
    progreso = inscripcion.progreso or 100
    pdf.drawCentredString(width / 2, y_position, f"Progreso completado: {progreso}%")
    
    # ==================== FIRMA Y SELLO ====================
    y_position = 150
    
    # Línea para firma
    pdf.setStrokeColor(colors.HexColor('#1a202c'))
    pdf.setLineWidth(1)
    pdf.line(width / 2 - 100, y_position, width / 2 + 100, y_position)
    
    y_position -= 20
    
    # Nombre del firmante
    pdf.setFont("Helvetica-Bold", 12)
    pdf.setFillColor(colors.HexColor('#1a202c'))
    pdf.drawCentredString(width / 2, y_position, "Universidad Agraria de Colombia")
    
    y_position -= 18
    
    pdf.setFont("Helvetica", 10)
    pdf.setFillColor(colors.HexColor('#6c757d'))
    pdf.drawCentredString(width / 2, y_position, "Direccion de Educacion Continuada")
    
    # ==================== CÓDIGO DE VERIFICACIÓN ====================
    y_position = 80
    
    pdf.setFont("Helvetica", 9)
    pdf.setFillColor(colors.HexColor('#6c757d'))
    pdf.drawCentredString(width / 2, y_position, f"Codigo de verificacion: {certificado.codigo_certificado}")
    
    y_position -= 15
    
    pdf.setFont("Helvetica", 8)
    pdf.drawCentredString(width / 2, y_position, "Este certificado puede ser verificado en www.uniagraria.edu.co/certificados")
    
    # ==================== PIE DE PÁGINA ====================
    pdf.setFont("Helvetica", 7)
    pdf.setFillColor(colors.HexColor('#adb5bd'))
    pdf.drawCentredString(width / 2, 40, "2025 Universidad Agraria de Colombia - Todos los derechos reservados")
    
    # ==================== MARCA DE AGUA ====================
    pdf.setFont("Helvetica-Bold", 60)
    pdf.setFillColorRGB(0.9, 0.9, 0.9, alpha=0.3)
    pdf.saveState()
    pdf.translate(width / 2, height / 2)
    pdf.rotate(45)
    pdf.drawCentredString(0, 0, "UNIAGRARIA")
    pdf.restoreState()
    
    # Finalizar PDF
    pdf.showPage()
    pdf.save()
    
    # Resetear buffer
    buffer.seek(0)
    return buffer


@certificados_bp.route('/generar/<int:inscripcion_id>', methods=['POST'])
@jwt_required()
def generar_certificado(inscripcion_id):
    """Generar certificado para una inscripción"""
    try:
        usuario_id = get_jwt_identity()
        
        print("="*60)
        print(f"🎓 GENERANDO CERTIFICADO")
        print(f"   Usuario ID: {usuario_id}")
        print(f"   Inscripción ID: {inscripcion_id}")
        print("="*60)
        
        # Verificar inscripción
        inscripcion = Inscripcion.query.filter_by(
            id=inscripcion_id,
            usuario_id=usuario_id
        ).first()
        
        if not inscripcion:
            print(f"❌ Inscripción no encontrada")
            return jsonify({
                'success': False,
                'error': 'Inscripcion no encontrada'
            }), 404
        
        print(f"✅ Inscripción encontrada - Progreso: {inscripcion.progreso}%")
        
        # Verificar progreso (debe ser 100%)
        if inscripcion.progreso < 100:
            print(f"❌ Progreso insuficiente: {inscripcion.progreso}%")
            return jsonify({
                'success': False,
                'error': f'Debes completar el 100% del curso. Progreso actual: {inscripcion.progreso}%'
            }), 400
        
        # Verificar si ya existe certificado
        certificado_existente = Certificado.query.filter_by(
            inscripcion_id=inscripcion_id
        ).first()
        
        if certificado_existente:
            print(f"✅ Certificado ya existe")
            print(f"   ID: {certificado_existente.id}")
            print(f"   Código: {certificado_existente.codigo_certificado}")
            print(f"   Tipo ID: {type(certificado_existente.id)}")
            
            response_data = {
                'success': True,
                'message': 'Certificado ya existe',
                'certificado': {
                    'id': certificado_existente.id,
                    'codigo_certificado': certificado_existente.codigo_certificado,
                    'fecha_emision': certificado_existente.fecha_emision.isoformat()
                }
            }
            
            print(f"📤 RESPUESTA COMPLETA:")
            print(f"   {response_data}")
            print("="*60)
            
            return jsonify(response_data)
        
        # Crear nuevo certificado
        print(f"🆕 Creando nuevo certificado...")
        codigo = f"CERT-{uuid.uuid4().hex[:12].upper()}"
        print(f"   Código generado: {codigo}")
        
        certificado = Certificado(
            inscripcion_id=inscripcion_id,
            codigo_certificado=codigo,
            fecha_emision=datetime.utcnow()
        )
        
        print(f"   Certificado objeto creado")
        print(f"   ID antes de commit: {certificado.id}")
        
        db.session.add(certificado)
        print(f"   Agregado a sesión")
        
        db.session.commit()
        print(f"   Commit exitoso")
        
        print(f"   ID después de commit: {certificado.id}")
        print(f"   Tipo ID: {type(certificado.id)}")
        
        response_data = {
            'success': True,
            'message': 'Certificado generado exitosamente',
            'certificado': {
                'id': certificado.id,
                'codigo_certificado': certificado.codigo_certificado,
                'fecha_emision': certificado.fecha_emision.isoformat()
            }
        }
        
        print(f"📤 RESPUESTA COMPLETA:")
        print(f"   {response_data}")
        print("="*60)
        
        return jsonify(response_data), 201
        
    except Exception as e:
        db.session.rollback()
        print(f"❌ ERROR GENERANDO CERTIFICADO:")
        print(f"   {e}")
        import traceback
        traceback.print_exc()
        print("="*60)
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@certificados_bp.route('/descargar/<int:certificado_id>', methods=['GET'])
@jwt_required()
def descargar_certificado(certificado_id):
    """Descargar PDF del certificado"""
    try:
        usuario_id = get_jwt_identity()
        
        # Buscar certificado
        certificado = Certificado.query.get(certificado_id)
        
        if not certificado:
            return jsonify({
                'success': False,
                'error': 'Certificado no encontrado'
            }), 404
        
        # Verificar que el certificado pertenece al usuario
        inscripcion = Inscripcion.query.get(certificado.inscripcion_id)
        if inscripcion.usuario_id != usuario_id:
            return jsonify({
                'success': False,
                'error': 'No autorizado'
            }), 403
        
        # Obtener datos necesarios
        usuario = Usuario.query.get(usuario_id)
        curso = Curso.query.get(inscripcion.curso_id)
        
        # Generar PDF
        pdf_buffer = generar_pdf_certificado(certificado, usuario, curso, inscripcion)
        
        # Enviar archivo
        nombre_limpio = curso.nombre.replace(' ', '_').replace('/', '-')
        usuario_limpio = usuario.nombre.replace(' ', '_').replace('/', '-')
        filename = f"Certificado_{nombre_limpio}_{usuario_limpio}.pdf"
        
        return send_file(
            pdf_buffer,
            mimetype='application/pdf',
            as_attachment=True,
            download_name=filename
        )
        
    except Exception as e:
        print(f"❌ Error descargando certificado: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@certificados_bp.route('/verificar/<string:codigo>', methods=['GET'])
def verificar_certificado(codigo):
    """Verificar validez de un certificado por código"""
    try:
        certificado = Certificado.query.filter_by(
            codigo_certificado=codigo
        ).first()
        
        if not certificado:
            return jsonify({
                'success': False,
                'valido': False,
                'message': 'Certificado no encontrado'
            })
        
        # Obtener información del certificado
        inscripcion = Inscripcion.query.get(certificado.inscripcion_id)
        usuario = Usuario.query.get(inscripcion.usuario_id)
        curso = Curso.query.get(inscripcion.curso_id)
        
        return jsonify({
            'success': True,
            'valido': True,
            'certificado': {
                'codigo': certificado.codigo_certificado,
                'fecha_emision': certificado.fecha_emision.isoformat(),
                'estudiante': usuario.nombre,
                'curso': curso.nombre,
                'duracion': curso.duracion,
                'progreso': inscripcion.progreso
            }
        })
        
    except Exception as e:
        print(f"❌ Error verificando certificado: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@certificados_bp.route('/mis-certificados', methods=['GET'])
@jwt_required()
def mis_certificados():
    """Obtener todos los certificados del usuario"""
    try:
        usuario_id = get_jwt_identity()
        
        # Buscar inscripciones del usuario
        inscripciones = Inscripcion.query.filter_by(usuario_id=usuario_id).all()
        
        certificados = []
        for inscripcion in inscripciones:
            certificado = Certificado.query.filter_by(
                inscripcion_id=inscripcion.id
            ).first()
            
            if certificado:
                curso = Curso.query.get(inscripcion.curso_id)
                certificados.append({
                    'id': certificado.id,
                    'codigo': certificado.codigo_certificado,
                    'fecha_emision': certificado.fecha_emision.isoformat(),
                    'curso': {
                        'id': curso.id,
                        'nombre': curso.nombre,
                        'duracion': curso.duracion
                    },
                    'progreso': inscripcion.progreso
                })
        
        return jsonify({
            'success': True,
            'certificados': certificados
        })
        
    except Exception as e:
        print(f"❌ Error obteniendo certificados: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500