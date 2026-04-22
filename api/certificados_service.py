"""
Servicio para generación de certificados PDF
"""
from reportlab.lib.pagesizes import letter, A4 # type: ignore
from reportlab.lib.units import inch # type: ignore
from reportlab.pdfgen import canvas # type: ignore
from reportlab.lib import colors # type: ignore
from reportlab.lib.utils import ImageReader # type: ignore
from datetime import datetime
import qrcode # type: ignore
import io
import os

class CertificadoService:
    
    @staticmethod
    def generar_codigo_certificado(usuario_id, curso_id):
        """Genera código único para el certificado"""
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        return f"CERT-{usuario_id}-{curso_id}-{timestamp}"
    
    @staticmethod
    def generar_qr(codigo_verificacion, base_url):
        """Genera código QR para verificación"""
        url_verificacion = f"{base_url}/verificar-certificado/{codigo_verificacion}"
        
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(url_verificacion)
        qr.make(fit=True)
        
        img = qr.make_image(fill_color="black", back_color="white")
        
        # Convertir a bytes
        img_buffer = io.BytesIO()
        img.save(img_buffer, format='PNG')
        img_buffer.seek(0)
        
        return img_buffer
    
    @staticmethod
    def generar_pdf_certificado(usuario, curso, codigo_certificado, fecha_emision, base_url="http://localhost:5000"):
        """
        Genera PDF del certificado con diseño profesional
        """
        # Crear buffer en memoria
        buffer = io.BytesIO()
        
        # Crear canvas con tamaño carta horizontal (landscape)
        c = canvas.Canvas(buffer, pagesize=(11*inch, 8.5*inch))
        width, height = 11*inch, 8.5*inch
        
        # === BORDE DECORATIVO ===
        c.setStrokeColor(colors.HexColor('#1b5e20'))
        c.setLineWidth(3)
        c.rect(0.5*inch, 0.5*inch, width-1*inch, height-1*inch)
        
        c.setStrokeColor(colors.HexColor('#2e7d32'))
        c.setLineWidth(1)
        c.rect(0.6*inch, 0.6*inch, width-1.2*inch, height-1.2*inch)
        
        # === ENCABEZADO ===
        c.setFont("Helvetica-Bold", 28)
        c.setFillColor(colors.HexColor('#1b5e20'))
        c.drawCentredString(width/2, height-1.5*inch, "CERTIFICADO DE FINALIZACIÓN")
        
        # Línea decorativa
        c.setStrokeColor(colors.HexColor('#81c784'))
        c.setLineWidth(2)
        c.line(2*inch, height-1.8*inch, width-2*inch, height-1.8*inch)
        
        # === INSTITUCIÓN ===
        c.setFont("Helvetica-Bold", 20)
        c.setFillColor(colors.HexColor('#2e7d32'))
        c.drawCentredString(width/2, height-2.2*inch, "FUNDACIÓN UNIVERSITARIA AGRARIA DE COLOMBIA")
        
        c.setFont("Helvetica", 14)
        c.setFillColor(colors.black)
        c.drawCentredString(width/2, height-2.5*inch, "Sede Facatativá")
        
        # === TEXTO PRINCIPAL ===
        c.setFont("Helvetica", 14)
        c.drawCentredString(width/2, height-3*inch, "Certifica que")
        
        # Nombre del estudiante
        c.setFont("Helvetica-Bold", 24)
        c.setFillColor(colors.HexColor('#1b5e20'))
        c.drawCentredString(width/2, height-3.5*inch, usuario.nombre.upper())
        
        # Línea bajo el nombre
        c.setStrokeColor(colors.HexColor('#81c784'))
        c.setLineWidth(1)
        nombre_width = c.stringWidth(usuario.nombre.upper(), "Helvetica-Bold", 24)
        c.line(width/2 - nombre_width/2 - 0.2*inch, height-3.6*inch, 
               width/2 + nombre_width/2 + 0.2*inch, height-3.6*inch)
        
        # Texto del curso
        c.setFont("Helvetica", 14)
        c.setFillColor(colors.black)
        c.drawCentredString(width/2, height-4.1*inch, "ha completado satisfactoriamente el curso")
        
        # Nombre del curso
        c.setFont("Helvetica-Bold", 18)
        c.setFillColor(colors.HexColor('#2e7d32'))
        
        # Dividir nombre del curso si es muy largo
        nombre_curso = curso.nombre
        if len(nombre_curso) > 60:
            palabras = nombre_curso.split()
            linea1 = []
            linea2 = []
            for palabra in palabras:
                if len(' '.join(linea1 + [palabra])) < 60:
                    linea1.append(palabra)
                else:
                    linea2.append(palabra)
            c.drawCentredString(width/2, height-4.6*inch, ' '.join(linea1))
            c.drawCentredString(width/2, height-4.9*inch, ' '.join(linea2))
        else:
            c.drawCentredString(width/2, height-4.6*inch, nombre_curso)
        
        # Duración del curso
        c.setFont("Helvetica", 12)
        c.setFillColor(colors.black)
        c.drawCentredString(width/2, height-5.4*inch, f"Duración: {curso.duracion_horas} horas académicas")
        
        # === PIE DE PÁGINA ===
        # Fecha
        fecha_texto = fecha_emision.strftime("%d de %B de %Y")
        meses = {
            'January': 'enero', 'February': 'febrero', 'March': 'marzo',
            'April': 'abril', 'May': 'mayo', 'June': 'junio',
            'July': 'julio', 'August': 'agosto', 'September': 'septiembre',
            'October': 'octubre', 'November': 'noviembre', 'December': 'diciembre'
        }
        for eng, esp in meses.items():
            fecha_texto = fecha_texto.replace(eng, esp)
        
        c.setFont("Helvetica", 11)
        c.drawCentredString(width/2, 2*inch, f"Expedido en Facatativá, {fecha_texto}")
        
        # Código de verificación
        c.setFont("Helvetica-Bold", 10)
        c.setFillColor(colors.HexColor('#2e7d32'))
        c.drawCentredString(width/2, 1.6*inch, f"Código de Verificación: {codigo_certificado}")
        
        # === CÓDIGO QR ===
        try:
            qr_buffer = CertificadoService.generar_qr(codigo_certificado, base_url)
            qr_img = ImageReader(qr_buffer)
            c.drawImage(qr_img, width-2*inch, 0.8*inch, width=1.2*inch, height=1.2*inch)
            
            c.setFont("Helvetica", 8)
            c.setFillColor(colors.black)
            c.drawCentredString(width-1.4*inch, 0.7*inch, "Escanea para verificar")
        except Exception as e:
            print(f"Error generando QR: {e}")
        
        # === URL DE VERIFICACIÓN ===
        c.setFont("Helvetica", 8)
        c.setFillColor(colors.HexColor('#666666'))
        c.drawCentredString(width/2, 0.8*inch, f"Verifica la autenticidad en: {base_url}/verificar-certificado/{codigo_certificado}")
        
        # Finalizar PDF
        c.showPage()
        c.save()
        
        buffer.seek(0)
        return buffer