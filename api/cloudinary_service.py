import cloudinary
import cloudinary.uploader
import cloudinary.api
import os
from flask import current_app
import logging
import time
from werkzeug.utils import secure_filename
import uuid

logger = logging.getLogger(__name__)

# Configuración de Cloudinary
cloudinary.config(
    cloud_name=os.getenv('CLOUDINARY_CLOUD_NAME', 'du2frrqsj'),
    api_key=os.getenv('CLOUDINARY_API_KEY', '946746137831565'),
    api_secret=os.getenv('CLOUDINARY_API_SECRET', 'HXinvSlaLLCbRIY6O286JUnys78'),
    secure=True
)

def upload_image(file, folder='cursos', public_id=None, **options):
    """
    Sube una imagen a Cloudinary
    
    Args:
        file: El archivo de imagen (FileStorage o path)
        folder: Carpeta en Cloudinary
        public_id: ID público personalizado
        **options: Opciones adicionales
    
    Returns:
        dict: Resultado con URL pública
    """
    try:
        upload_options = {
            'folder': folder,
            'overwrite': True,
            'resource_type': 'image',
            'quality': 'auto',
            'fetch_format': 'auto'
        }
        
        upload_options.update(options)
        
        if public_id:
            upload_options['public_id'] = public_id
        
        # Subir archivo
        result = cloudinary.uploader.upload(file, **upload_options)
        
        logger.info(f"✅ Imagen subida a Cloudinary: {result['secure_url']}")
        
        return {
            'success': True,
            'url': result['secure_url'],
            'public_id': result['public_id'],
            'format': result.get('format'),
            'width': result.get('width'),
            'height': result.get('height'),
            'bytes': result.get('bytes')
        }
    except Exception as e:
        logger.error(f"❌ Error subiendo a Cloudinary: {e}")
        return {
            'success': False,
            'error': str(e)
        }

def upload_curso_imagen(file, curso_id):
    """
    Sube imagen para un curso específico
    
    Args:
        file: Archivo de imagen
        curso_id: ID del curso
    
    Returns:
        dict: Resultado con URL
    """
    timestamp = int(time.time())
    unique_id = uuid.uuid4().hex[:8]
    public_id = f"curso_{curso_id}_{timestamp}_{unique_id}"
    
    result = upload_image(
        file, 
        folder='cursos', 
        public_id=public_id,
        eager=[
            {"width": 800, "height": 450, "crop": "fill"},
            {"width": 400, "height": 225, "crop": "fill"}
        ]
    )
    
    if result['success']:
        # Guardar URL en base de datos (la función llamadora debe hacerlo)
        result['urls'] = {
            'original': result['url'],
            'large': cloudinary.CloudinaryImage(public_id).build_url(width=800, height=450, crop='fill'),
            'thumbnail': cloudinary.CloudinaryImage(public_id).build_url(width=400, height=225, crop='fill')
        }
    
    return result

def delete_image(public_id):
    """
    Elimina una imagen de Cloudinary
    
    Args:
        public_id: ID público de la imagen
    
    Returns:
        bool: True si se eliminó correctamente
    """
    try:
        result = cloudinary.uploader.destroy(public_id)
        return result.get('result') == 'ok'
    except Exception as e:
        logger.error(f"❌ Error eliminando imagen: {e}")
        return False

def get_image_url(public_id, **transformations):
    """
    Obtiene URL de imagen con transformaciones
    
    Args:
        public_id: ID público de la imagen
        **transformations: width, height, crop, quality, etc.
    
    Returns:
        str: URL con transformaciones
    """
    try:
        url = cloudinary.CloudinaryImage(public_id).build_url(**transformations)
        return url
    except Exception as e:
        logger.error(f"Error generando URL: {e}")
        return None