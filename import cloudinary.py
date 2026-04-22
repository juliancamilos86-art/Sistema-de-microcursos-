import cloudinary
import cloudinary.uploader
import cloudinary.api
import os
from flask import current_app
import logging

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
        folder: Carpeta en Cloudinary (default: 'cursos')
        public_id: ID público personalizado (opcional)
        **options: Opciones adicionales de Cloudinary
    
    Returns:
        dict: Resultado de la subida con URL pública
    """
    try:
        upload_options = {
            'folder': folder,
            'overwrite': True,
            'resource_type': 'image',
            'quality': 'auto',
            'fetch_format': 'auto'
        }
        
        # Actualizar con opciones personalizadas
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
            'format': result['format'],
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

def upload_base64_image(base64_data, folder='cursos', **options):
    """
    Sube una imagen en formato base64 a Cloudinary
    
    Args:
        base64_data: String base64 de la imagen
        folder: Carpeta en Cloudinary
        **options: Opciones adicionales
    
    Returns:
        dict: Resultado de la subida
    """
    try:
        upload_options = {
            'folder': folder,
            'overwrite': True,
            'resource_type': 'image',
            'quality': 'auto'
        }
        upload_options.update(options)
        
        result = cloudinary.uploader.upload(base64_data, **upload_options)
        
        return {
            'success': True,
            'url': result['secure_url'],
            'public_id': result['public_id']
        }
    except Exception as e:
        logger.error(f"❌ Error subiendo base64: {e}")
        return {'success': False, 'error': str(e)}

def upload_video(file, folder='videos', **options):
    """
    Sube un video a Cloudinary
    
    Args:
        file: El archivo de video
        folder: Carpeta en Cloudinary
        **options: Opciones adicionales
    
    Returns:
        dict: Resultado de la subida
    """
    try:
        upload_options = {
            'folder': folder,
            'resource_type': 'video',
            'chunk_size': 6000000  # 6MB chunks para videos grandes
        }
        upload_options.update(options)
        
        result = cloudinary.uploader.upload(file, **upload_options)
        
        return {
            'success': True,
            'url': result['secure_url'],
            'public_id': result['public_id'],
            'duration': result.get('duration'),
            'format': result.get('format')
        }
    except Exception as e:
        logger.error(f"❌ Error subiendo video: {e}")
        return {'success': False, 'error': str(e)}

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
        **transformations: Transformaciones de Cloudinary
            - width: Ancho
            - height: Alto
            - crop: 'fill', 'scale', 'thumb', etc.
            - quality: 'auto', 80, etc.
            - format: 'auto', 'jpg', 'png', etc.
    
    Returns:
        str: URL con transformaciones
    """
    try:
        url = cloudinary.CloudinaryImage(public_id).build_url(**transformations)
        return url
    except Exception as e:
        logger.error(f"Error generando URL: {e}")
        return None

def list_images(folder='cursos', max_results=100):
    """
    Lista imágenes en una carpeta
    
    Args:
        folder: Carpeta a listar
        max_results: Máximo número de resultados
    
    Returns:
        list: Lista de imágenes
    """
    try:
        result = cloudinary.api.resources(
            type='upload',
            prefix=folder,
            max_results=max_results
        )
        return result.get('resources', [])
    except Exception as e:
        logger.error(f"Error listando imágenes: {e}")
        return []

# Funciones específicas para el proyecto
def upload_curso_imagen(file, curso_id):
    """
    Sube imagen para un curso específico
    
    Args:
        file: Archivo de imagen
        curso_id: ID del curso
    
    Returns:
        dict: Resultado con URL
    """
    public_id = f"curso_{curso_id}_{int(time.time())}"
    result = upload_image(file, folder='cursos', public_id=public_id)
    
    if result['success']:
        # Guardar URL en base de datos
        try:
            from .models import Curso
            from . import db
            
            curso = Curso.query.get(curso_id)
            if curso:
                curso.imagen_url = result['url']
                db.session.commit()
                logger.info(f"✅ URL de imagen actualizada para curso {curso_id}")
        except Exception as e:
            logger.error(f"Error actualizando curso: {e}")
    
    return result

def upload_avatar_usuario(file, usuario_id):
    """
    Sube avatar para un usuario
    
    Args:
        file: Archivo de imagen
        usuario_id: ID del usuario
    
    Returns:
        dict: Resultado con URL
    """
    public_id = f"avatar_{usuario_id}_{int(time.time())}"
    result = upload_image(
        file, 
        folder='avatares', 
        public_id=public_id,
        width=300,
        height=300,
        crop='fill',
        gravity='face'
    )
    
    if result['success']:
        try:
            from .models import Usuario
            from . import db
            
            usuario = Usuario.query.get(usuario_id)
            if usuario:
                usuario.avatar_url = result['url']
                db.session.commit()
        except Exception as e:
            logger.error(f"Error actualizando avatar: {e}")
    
    return result

def upload_recurso_curso(file, recurso_id, curso_id):
    """
    Sube recurso (PDF, documento) para un curso
    
    Args:
        file: Archivo
        recurso_id: ID del recurso
        curso_id: ID del curso
    
    Returns:
        dict: Resultado con URL
    """
    # Determinar tipo de recurso
    filename = file.filename.lower()
    if filename.endswith('.pdf'):
        resource_type = 'image'  # PDF se maneja como raw en Cloudinary
        folder = 'recursos/pdf'
    elif filename.endswith(('.mp4', '.webm', '.ogg')):
        resource_type = 'video'
        folder = 'recursos/videos'
    else:
        resource_type = 'auto'
        folder = 'recursos/documentos'
    
    public_id = f"recurso_{recurso_id}_{int(time.time())}"
    
    result = cloudinary.uploader.upload(
        file,
        public_id=public_id,
        folder=folder,
        resource_type=resource_type,
        overwrite=True
    )
    
    if result:
        url = result['secure_url']
        return {
            'success': True,
            'url': url,
            'public_id': result['public_id'],
            'format': result.get('format'),
            'bytes': result.get('bytes')
        }
    
    return {'success': False, 'error': 'Error subiendo archivo'}

# Importar time para timestamps
import time