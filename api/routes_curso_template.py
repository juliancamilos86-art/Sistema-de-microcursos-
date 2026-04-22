from flask import Blueprint, jsonify, request, send_file
from flask_jwt_extended import jwt_required, get_jwt_identity, verify_jwt_in_request
from datetime import datetime, timedelta
from sqlalchemy import text, func
import traceback
import io
import json
import os
import math
import time
import uuid
from werkzeug.utils import secure_filename

from . import db

curso_template_bp = Blueprint('curso_template', __name__, url_prefix='/api/curso')

# ══════════════════════════════════════════════════════════════════════
# CONFIGURACIÓN SUBIDA DE ARCHIVOS
# ══════════════════════════════════════════════════════════════════════
UPLOAD_FOLDER     = os.path.join(os.getcwd(), 'uploads', 'tareas')
ALLOWED_EXTENSIONS = {'pdf','doc','docx','xls','xlsx','ppt','pptx','txt','zip','rar','7z',
                      'jpg','jpeg','png','gif','mp4','mp3'}
MAX_FILE_SIZE     = 50 * 1024 * 1024   # 50 MB
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# ══════════════════════════════════════════════════════════════════════
# HELPERS DE CONVERSIÓN
# ══════════════════════════════════════════════════════════════════════

def safe_bool_convert(v):
    if v is None:       return True
    if isinstance(v, bool): return v
    if isinstance(v, int):  return v == 1
    if isinstance(v, str):  return v.lower() in ('true','1','t','yes','y')
    return True

def safe_float_convert(v, default=0.0):
    if v is None: return default
    try:    return float(v)
    except: return default

def safe_int_convert(v, default=0):
    if v is None: return default
    try:    return int(v)
    except: return default

def safe_datetime_convert(v):
    if v is None: return None
    if isinstance(v, datetime): return v
    if isinstance(v, str):
        try:    return datetime.fromisoformat(v.replace('Z', '+00:00'))
        except: return None
    return None

# ══════════════════════════════════════════════════════════════════════
# HELPER: reset de sesión abortada
# ══════════════════════════════════════════════════════════════════════

def reset_session():
    try:
        db.session.execute(text("SELECT 1"))
    except Exception:
        db.session.rollback()

# ══════════════════════════════════════════════════════════════════════
# OBTENER USER ID DESDE JWT
# ══════════════════════════════════════════════════════════════════════

def get_current_user_id():
    try:
        identity = get_jwt_identity()
        if identity is None:
            return None
        if isinstance(identity, dict):
            uid = identity.get('id') or identity.get('user_id') or identity.get('sub')
            return int(uid) if uid and str(uid).isdigit() else None
        if isinstance(identity, int):
            return identity
        if isinstance(identity, str) and identity.isdigit():
            return int(identity)
        if isinstance(identity, str):
            reset_session()
            for col in ('email', 'username'):
                try:
                    res = db.session.execute(
                        text(f"SELECT id FROM usuario WHERE {col} = :v LIMIT 1"),
                        {'v': identity}
                    )
                    row = res.fetchone()
                    if row:
                        return row[0]
                except Exception:
                    db.session.rollback()
        return None
    except Exception as e:
        print(f"❌ get_current_user_id: {e}")
        return None

# ══════════════════════════════════════════════════════════════════════
# FUNCIONES DE DATOS
# ══════════════════════════════════════════════════════════════════════

def obtener_curso_por_id(curso_id):
    reset_session()
    try:
        sql = """
        SELECT id, codigo, nombre, descripcion, modalidad, duracion_horas,
               nivel, instructor, precio, imagen_url, fecha_creacion,
               rating_promedio, total_calificaciones, activo
        FROM curso
        WHERE id = :id AND (activo = true OR activo IS NULL)
        """
        result = db.session.execute(text(sql), {'id': curso_id})
        c = result.fetchone()
        if not c:
            return None, None
        return {
            'id':                  safe_int_convert(c[0]),
            'codigo':              c[1] or '',
            'nombre':              c[2] or 'Curso sin nombre',
            'descripcion':         c[3] or '',
            'modalidad':           c[4] or 'virtual',
            'duracion_horas':      safe_int_convert(c[5]),
            'nivel':               c[6] or 'Principiante',
            'instructor':          c[7] or 'Instructor Uniagraria',
            'precio':              safe_float_convert(c[8]),
            'imagen_url':          c[9] or '/static/images/curso-default.jpg',
            'fecha_creacion':      c[10],
            'rating_promedio':     safe_float_convert(c[11]),
            'total_calificaciones':safe_int_convert(c[12]),
            'activo':              safe_bool_convert(c[13]),
        }, 'curso'
    except Exception as e:
        print(f"❌ obtener_curso_por_id: {e}")
        db.session.rollback()
        return None, None


def verificar_inscripcion(curso_id, usuario_id):
    reset_session()
    try:
        sql = "SELECT id, progreso, completado FROM inscripcion WHERE usuario_id=:uid AND curso_id=:cid"
        r   = db.session.execute(text(sql), {'uid': usuario_id, 'cid': curso_id})
        ins = r.fetchone()
        if ins:
            return {'id': ins[0], 'progreso': safe_float_convert(ins[1]),
                    'completado': safe_bool_convert(ins[2]), 'tabla': 'inscripcion'}
        if usuario_id == 1:
            return {'id': 0, 'progreso': 100.0, 'completado': True, 'tabla': 'admin', 'es_instructor': True}
        return None
    except Exception as e:
        print(f"❌ verificar_inscripcion: {e}")
        db.session.rollback()
        return None


def obtener_modulos_curso(curso_id):
    reset_session()
    try:
        sql = """
        SELECT id, curso_id, titulo, descripcion, orden,
               COALESCE(contenido_url,'')        AS contenido_url,
               COALESCE(video_url,'')            AS video_url,
               COALESCE(duracion_minutos,30)      AS duracion_minutos,
               created_at, updated_at,
               COALESCE(activo,true)             AS activo,
               COALESCE(tipo_contenido,'video')  AS tipo_contenido,
               COALESCE(requiere_suscripcion,false) AS requiere_suscripcion,
               COALESCE(es_gratuito,false)       AS es_gratuito,
               COALESCE(orden_desbloqueo,orden)  AS orden_desbloqueo
        FROM modulos
        WHERE curso_id = :cid AND (activo = true OR activo IS NULL)
        ORDER BY orden ASC
        """
        result = db.session.execute(text(sql), {'cid': curso_id})
        rows   = result.fetchall()
        out    = []
        for m in rows:
            out.append({
                'id':                  safe_int_convert(m[0]),
                'curso_id':            safe_int_convert(m[1]),
                'titulo':              m[2] or 'Módulo sin título',
                'descripcion':         m[3] or '',
                'orden':               safe_int_convert(m[4]),
                'contenido_url':       m[5] or '',
                'video_url':           m[6] or '',
                'duracion_minutos':    safe_int_convert(m[7], 30),
                'created_at':          m[8],
                'updated_at':          m[9],
                'activo':              safe_bool_convert(m[10]),
                'tipo_contenido':      m[11] or 'video',
                'requiere_suscripcion':safe_bool_convert(m[12]),
                'es_gratuito':         safe_bool_convert(m[13]),
                'orden_desbloqueo':    safe_int_convert(m[14]),
                'completado_usuario':  False,
                'fecha_completado':    None,
                'tareas':              [],
                'recursos':            [],
            })
        return out
    except Exception as e:
        print(f"❌ obtener_modulos_curso: {e}")
        db.session.rollback()
        return []


def obtener_progreso_modulos(usuario_id, curso_id):
    reset_session()
    try:
        sql = """
        SELECT modulo_id, completado, fecha_completado
        FROM progreso_modulo
        WHERE usuario_id=:uid AND curso_id=:cid
        """
        result = db.session.execute(text(sql), {'uid': usuario_id, 'cid': curso_id})
        prog   = {}
        for row in result.fetchall():
            prog[safe_int_convert(row[0])] = {
                'completado':      safe_bool_convert(row[1]),
                'fecha_completado':row[2],
            }
        return prog
    except Exception as e:
        print(f"Error obtener_progreso_modulos: {e}")
        db.session.rollback()
        return {}


def obtener_tareas_modulo(modulo_id):
    reset_session()
    try:
        sql = """
        SELECT id, modulo_id, titulo, descripcion, tipo,
               fecha_limite, puntos_maximos, orden, activo, fecha_creacion
        FROM tareas
        WHERE modulo_id=:mid AND (activo = true OR activo IS NULL)
        ORDER BY orden ASC
        """
        result = db.session.execute(text(sql), {'mid': modulo_id})
        out    = []
        for t in result.fetchall():
            out.append({
                'id':            safe_int_convert(t[0]),
                'modulo_id':     safe_int_convert(t[1]),
                'titulo':        t[2] or 'Tarea sin título',
                'descripcion':   t[3] or '',
                'tipo':          t[4] or 'archivo',
                'fecha_limite':  safe_datetime_convert(t[5]),
                'puntos_maximos':safe_int_convert(t[6], 100),
                'orden':         safe_int_convert(t[7], 1),
                'activo':        safe_bool_convert(t[8]),
                'fecha_creacion':t[9],
            })
        return out
    except Exception as e:
        print(f"❌ obtener_tareas_modulo: {e}")
        db.session.rollback()
        return []


def obtener_entregas_usuario(usuario_id, modulo_id=None):
    reset_session()
    try:
        if modulo_id:
            sql = """
            SELECT e.tarea_id, e.archivo_url, e.comentario, e.fecha_entrega,
                   e.calificacion, e.comentario_profesor, e.estado, e.fecha_calificacion
            FROM entrega e
            INNER JOIN tareas t ON e.tarea_id = t.id
            WHERE e.usuario_id=:uid AND t.modulo_id=:mid
            """
            params = {'uid': usuario_id, 'mid': modulo_id}
        else:
            sql = """
            SELECT tarea_id, archivo_url, comentario, fecha_entrega,
                   calificacion, comentario_profesor, estado, fecha_calificacion
            FROM entrega
            WHERE usuario_id=:uid
            """
            params = {'uid': usuario_id}
        result   = db.session.execute(text(sql), params)
        entregas = {}
        for row in result.fetchall():
            entregas[safe_int_convert(row[0])] = {
                'archivo_url':        row[1] or '',
                'comentario':         row[2] or '',
                'fecha_entrega':      row[3],
                'calificacion':       safe_float_convert(row[4]),
                'comentario_profesor':row[5] or '',
                'estado':             row[6] or 'pendiente',
                'fecha_calificacion': row[7],
                'entregada':          True,
            }
        return entregas
    except Exception as e:
        print(f"Error obtener_entregas_usuario: {e}")
        db.session.rollback()
        return {}


def obtener_recursos_modulo(modulo_id):
    reset_session()
    try:
        sql = """
        SELECT id, modulo_id, titulo, descripcion, tipo, archivo_url,
               tamaño_kb, orden, fecha_creacion
        FROM recursos
        WHERE modulo_id=:mid
        ORDER BY orden ASC
        """
        result = db.session.execute(text(sql), {'mid': modulo_id})
        out    = []
        for r in result.fetchall():
            kb   = safe_float_convert(r[6])
            by_  = kb * 1024
            if by_ > 1024*1024:
                tam = f"{by_/(1024*1024):.2f} MB"
            elif by_ > 1024:
                tam = f"{by_/1024:.2f} KB"
            else:
                tam = f"{by_:.0f} bytes"

            tipo   = str(r[4] or '').lower()
            url_l  = str(r[5] or '').lower()
            icono  = 'file'
            if 'pdf' in tipo or '.pdf' in url_l:            icono = 'file-pdf'
            elif 'video' in tipo or any(x in url_l for x in ['.mp4','.avi','.mov']): icono = 'video'
            elif 'audio' in tipo or any(x in url_l for x in ['.mp3','.wav']):         icono = 'audio'
            elif 'image' in tipo or any(x in url_l for x in ['.jpg','.jpeg','.png']): icono = 'image'
            elif 'word'  in tipo or any(x in url_l for x in ['.doc','.docx']):        icono = 'file-word'
            elif 'excel' in tipo or any(x in url_l for x in ['.xls','.xlsx']):        icono = 'file-excel'
            elif 'zip'   in tipo or any(x in url_l for x in ['.zip','.rar','.7z']):   icono = 'file-archive'

            out.append({
                'id':                safe_int_convert(r[0]),
                'modulo_id':         safe_int_convert(r[1]),
                'titulo':            r[2] or 'Recurso',
                'descripcion':       r[3] or '',
                'tipo':              r[4] or 'documento',
                'tipo_icono':        icono,
                'url':               r[5] or '',
                'tamaño_kb':         kb,
                'tamaño_bytes':      by_,
                'tamaño_formateado': tam,
                'orden':             safe_int_convert(r[7], 1),
                'fecha_creacion':    r[8],
            })
        return out
    except Exception as e:
        print(f"Error obtener_recursos_modulo: {e}")
        db.session.rollback()
        return []


def obtener_quizzes_curso(curso_id):
    reset_session()
    try:
        sql = """
        SELECT id, curso_id, titulo, descripcion, instrucciones,
               tiempo_limite, intentos_permitidos, fecha_apertura, fecha_cierre,
               calificacion_minima, mostrar_respuestas, mostrar_calificacion,
               activo, fecha_creacion
        FROM quizzes
        WHERE curso_id=:cid AND (activo = true OR activo IS NULL)
        ORDER BY id ASC
        """
        result = db.session.execute(text(sql), {'cid': curso_id})
        out    = []
        for q in result.fetchall():
            out.append({
                'id':                safe_int_convert(q[0]),
                'curso_id':          safe_int_convert(q[1]),
                'modulo_id':         0,
                'titulo':            q[2] or 'Quiz',
                'descripcion':       q[3] or '',
                'instrucciones':     q[4] or '',
                'tiempo_limite':     safe_int_convert(q[5], 30),
                'intentos_permitidos':safe_int_convert(q[6], 1),
                'fecha_apertura':    safe_datetime_convert(q[7]),
                'fecha_cierre':      safe_datetime_convert(q[8]),
                'calificacion_minima':safe_float_convert(q[9], 60),
                'mostrar_respuestas':safe_bool_convert(q[10]),
                'mostrar_calificacion':safe_bool_convert(q[11]),
                'activo':            safe_bool_convert(q[12]),
                'fecha_creacion':    q[13],
            })
        return out
    except Exception as e:
        print(f"❌ obtener_quizzes_curso: {e}")
        db.session.rollback()
        return []


def obtener_intentos_quiz(usuario_id, quiz_id):
    reset_session()
    try:
        sql = """
        SELECT id, numero_intento, fecha_inicio, fecha_fin,
               tiempo_utilizado, estado, aprobado, respuestas
        FROM intentos_quiz
        WHERE usuario_id=:uid AND quiz_id=:qid
        ORDER BY numero_intento DESC
        """
        result  = db.session.execute(text(sql), {'uid': usuario_id, 'qid': quiz_id})
        intentos = result.fetchall()
        if not intentos:
            return {'total_intentos':0,'mejor_calificacion':0,'aprobado':False,'ultimo_intento':0,'respuestas':None}

        mejor = 0
        aprobado = False
        for i in intentos:
            rj = i[7]
            cal = 0
            if rj:
                try:
                    r = json.loads(rj) if isinstance(rj, str) else rj
                    if isinstance(r, dict):
                        cal = r.get('calificacion', 0)
                    elif isinstance(r, list):
                        tot = len(r)
                        ok  = sum(1 for x in r if x.get('correcta', False))
                        cal = (ok/tot*100) if tot else 0
                except: pass
            if cal > mejor: mejor = cal
            if i[6]: aprobado = True

        return {
            'total_intentos':    len(intentos),
            'mejor_calificacion':mejor,
            'aprobado':          aprobado,
            'ultimo_intento':    safe_int_convert(intentos[0][1]),
            'respuestas':        intentos[0][7],
        }
    except Exception as e:
        print(f"❌ obtener_intentos_quiz: {e}")
        db.session.rollback()
        return {'total_intentos':0,'mejor_calificacion':0,'aprobado':False,'ultimo_intento':0}


def obtener_estudiantes_curso(curso_id):
    reset_session()
    try:
        sql = """
        SELECT u.id, u.nombre, u.email,
               COALESCE(u.rol,'estudiante'),
               COALESCE(i.progreso,0),
               COALESCE(i.completado,false)
        FROM usuario u
        INNER JOIN inscripcion i ON u.id = i.usuario_id
        WHERE i.curso_id=:cid
        ORDER BY u.nombre ASC
        """
        result = db.session.execute(text(sql), {'cid': curso_id})
        out    = []
        modulos      = obtener_modulos_curso(curso_id)
        total_mods   = len(modulos)
        for e in result.fetchall():
            nombre   = e[1] or 'Estudiante'
            iniciales = ''.join(p[0] for p in nombre.split() if p)[:2].upper() or 'US'
            prog_mods = obtener_progreso_modulos(e[0], curso_id)
            completados = sum(1 for m in modulos if m['id'] in prog_mods and prog_mods[m['id']]['completado'])
            out.append({
                'id':                 safe_int_convert(e[0]),
                'nombre':             nombre,
                'email':              e[2] or '',
                'rol':                e[3],
                'avatar_url':         f'https://ui-avatars.com/api/?name={iniciales}&background=0f9d58&color=fff&size=128',
                'progreso':           safe_float_convert(e[4]),
                'modulos_completados':completados,
                'total_modulos':      total_mods,
                'completado':         safe_bool_convert(e[5]),
            })
        return out
    except Exception as e:
        print(f"❌ obtener_estudiantes_curso: {e}")
        db.session.rollback()
        return []


def crear_modulo_completado(usuario_id, modulo_id, curso_id):
    reset_session()
    try:
        check = db.session.execute(
            text("SELECT id FROM progreso_modulo WHERE usuario_id=:uid AND modulo_id=:mid"),
            {'uid': usuario_id, 'mid': modulo_id}
        ).fetchone()
        ahora = datetime.now()
        if check:
            db.session.execute(
                text("UPDATE progreso_modulo SET completado=true, fecha_completado=:f WHERE usuario_id=:uid AND modulo_id=:mid"),
                {'f': ahora, 'uid': usuario_id, 'mid': modulo_id}
            )
        else:
            db.session.execute(
                text("INSERT INTO progreso_modulo (usuario_id,modulo_id,curso_id,completado,fecha_completado) VALUES(:uid,:mid,:cid,true,:f)"),
                {'uid': usuario_id, 'mid': modulo_id, 'cid': curso_id, 'f': ahora}
            )
        db.session.commit()
        return True
    except Exception as e:
        print(f"❌ crear_modulo_completado: {e}")
        db.session.rollback()
        return False


def guardar_entrega(usuario_id, tarea_id, archivo_url=None, comentario=None):
    reset_session()
    try:
        existe = db.session.execute(
            text("SELECT id, calificacion FROM entrega WHERE usuario_id=:uid AND tarea_id=:tid"),
            {'uid': usuario_id, 'tid': tarea_id}
        ).fetchone()
        ahora = datetime.now()
        if existe:
            if existe[1] is not None and existe[1] > 0:
                return False, "Esta tarea ya fue calificada y no se puede modificar"
            db.session.execute(
                text("UPDATE entrega SET archivo_url=:u, comentario=:c, fecha_entrega=:f, estado='entregado' WHERE usuario_id=:uid AND tarea_id=:tid"),
                {'u': archivo_url, 'c': comentario, 'f': ahora, 'uid': usuario_id, 'tid': tarea_id}
            )
        else:
            db.session.execute(
                text("INSERT INTO entrega(usuario_id,tarea_id,archivo_url,comentario,fecha_entrega,estado) VALUES(:uid,:tid,:u,:c,:f,'entregado')"),
                {'uid': usuario_id, 'tid': tarea_id, 'u': archivo_url, 'c': comentario, 'f': ahora}
            )
        db.session.commit()
        return True, "Entrega guardada exitosamente"
    except Exception as e:
        print(f"❌ guardar_entrega: {e}")
        db.session.rollback()
        return False, str(e)


# ══════════════════════════════════════════════════════════════════════
# QUIZ – CÁLCULO DE PUNTUACIÓN (estilo Moodle)
# ══════════════════════════════════════════════════════════════════════

def calcular_puntuacion_quiz(preguntas, respuestas_usuario):
    puntuacion_total   = 0
    puntuacion_obtenida = 0
    detalles           = []

    for p in preguntas:
        pts    = float(p.get('puntuacion', 1.0))
        puntuacion_total += pts
        pid    = p['id']
        resp   = respuestas_usuario.get(str(pid))
        det    = {'id': pid,'texto': p['texto'],'tipo': p['tipo'],
                  'puntuacion_maxima': pts,'puntuacion_obtenida': 0,
                  'respuesta_usuario': resp,'es_correcta': False,'requiere_calificacion': False}

        if p['tipo'] == 'respuesta_corta':
            det['requiere_calificacion'] = True
            det['es_correcta']           = None
        elif p['tipo'] in ('verdadero_falso','opcion_unica'):
            correctas = [o['id'] for o in p['opciones'] if o.get('es_correcta')]
            rid = (resp[0] if isinstance(resp, list) and resp else resp)
            if rid in correctas:
                puntuacion_obtenida += pts
                det['puntuacion_obtenida'] = pts
                det['es_correcta']         = True
        elif p['tipo'] == 'opcion_multiple':
            correctas = [o['id'] for o in p['opciones'] if o.get('es_correcta')]
            if resp and correctas:
                aciertos = [r for r in resp if r in correctas]
                errores  = [r for r in resp if r not in correctas]
                ppunto   = pts / len(correctas)
                final    = max(0, len(aciertos)*ppunto - len(errores)*ppunto)
                puntuacion_obtenida      += final
                det['puntuacion_obtenida'] = final
                det['es_correcta']         = final > pts*0.5
        detalles.append(det)

    cal = round((puntuacion_obtenida/puntuacion_total)*100, 2) if puntuacion_total else 0
    return {'puntuacion_obtenida': puntuacion_obtenida,
            'puntuacion_total':    puntuacion_total,
            'calificacion':        cal,
            'detalles':            detalles}


def guardar_intento_quiz(usuario_id, quiz_id, respuestas, pts_ob, pts_tot, calificacion, aprobado, detalles=None):
    reset_session()
    try:
        num = (db.session.execute(
            text("SELECT COUNT(*) FROM intentos_quiz WHERE usuario_id=:uid AND quiz_id=:qid"),
            {'uid': usuario_id, 'qid': quiz_id}
        ).scalar() or 0) + 1

        rj = json.dumps({'respuestas': respuestas,'detalles': detalles,
                         'puntuacion_obtenida': pts_ob,'puntuacion_total': pts_tot,
                         'calificacion': calificacion,'fecha': datetime.now().isoformat()})
        ahora = datetime.now()
        db.session.execute(
            text("""INSERT INTO intentos_quiz
                    (quiz_id,usuario_id,numero_intento,fecha_inicio,fecha_fin,
                     tiempo_utilizado,estado,aprobado,respuestas)
                    VALUES(:qid,:uid,:num,:fi,:ff,:tu,:est,:ap,CAST(:rj AS json))"""),
            {'qid': quiz_id,'uid': usuario_id,'num': num,
             'fi': ahora-timedelta(minutes=5),'ff': ahora,'tu': 5,
             'est': 'completado','ap': aprobado,'rj': rj}
        )
        db.session.commit()
        return True, "Intento guardado"
    except Exception as e:
        print(f"❌ guardar_intento_quiz: {e}")
        db.session.rollback()
        return False, str(e)


# ══════════════════════════════════════════════════════════════════════
# RUTAS
# ══════════════════════════════════════════════════════════════════════

# ── 1. CONTENIDO COMPLETO (JWT requerido) ──────────────────────────
@curso_template_bp.route('/cursos/<int:curso_id>/contenido-completo', methods=['GET'])
@jwt_required()
def get_contenido_curso_completo(curso_id):
    try:
        reset_session()
        usuario_id = get_current_user_id()
        if not usuario_id:
            return jsonify({'success':False,'error':'Usuario no autenticado','code':'AUTH_REQUIRED'}), 401

        curso, tabla = obtener_curso_por_id(curso_id)
        if not curso:
            return jsonify({'success':False,'error':'Curso no encontrado'}), 404

        inscripcion     = verificar_inscripcion(curso_id, usuario_id)
        todas_entregas  = obtener_entregas_usuario(usuario_id)
        modulos_raw     = obtener_modulos_curso(curso_id)
        progreso_mods   = obtener_progreso_modulos(usuario_id, curso_id)
        quizzes_raw     = obtener_quizzes_curso(curso_id)
        estudiantes_raw = obtener_estudiantes_curso(curso_id)

        modulos_data = []
        for m in modulos_raw:
            mid        = m['id']
            prog_mod   = progreso_mods.get(mid, {})
            completado = prog_mod.get('completado', False)
            f_comp     = prog_mod.get('fecha_completado')

            tareas_raw  = obtener_tareas_modulo(mid)
            tareas_data = []
            for t in tareas_raw:
                tid     = t['id']
                entrega = todas_entregas.get(tid)
                fl      = t.get('fecha_limite')
                vencida = bool(fl and isinstance(fl, datetime) and fl < datetime.now() and not entrega)
                tareas_data.append({
                    'id': tid,'modulo_id': mid,
                    'titulo': t['titulo'],'descripcion': t['descripcion'],
                    'tipo': t['tipo'],'puntos_maximos': t['puntos_maximos'],
                    'fecha_limite': fl.isoformat() if fl else None,
                    'orden': t['orden'],
                    'entregada_usuario':   entrega is not None,
                    'archivo_url':         entrega['archivo_url'] if entrega else None,
                    'comentario_usuario':  entrega['comentario']  if entrega else None,
                    'fecha_entrega':       entrega['fecha_entrega'].isoformat() if entrega and entrega['fecha_entrega'] else None,
                    'calificacion_usuario':entrega['calificacion'] if entrega else 0,
                    'comentario_instructor':entrega['comentario_profesor'] if entrega else None,
                    'estado_entrega':      entrega['estado'] if entrega else 'pendiente',
                    'vencida': vencida,
                })
            recursos = obtener_recursos_modulo(mid)
            modulos_data.append({
                **{k: m[k] for k in m},
                'completado_usuario': completado,
                'fecha_completado':   f_comp.isoformat() if f_comp else None,
                'tareas':   tareas_data,
                'recursos': recursos,
            })

        quizzes_data = []
        ahora = datetime.now()
        for q in quizzes_raw:
            qid      = q['id']
            intentos = obtener_intentos_quiz(usuario_id, qid)
            fa       = q['fecha_apertura']
            fc       = q['fecha_cierre']
            disp     = True
            if fa and isinstance(fa, datetime) and ahora < fa: disp = False
            if fc and isinstance(fc, datetime) and disp and ahora > fc: disp = False
            quizzes_data.append({
                **{k: q[k] for k in q if k not in ('fecha_apertura','fecha_cierre')},
                'fecha_apertura':     fa.isoformat() if fa else None,
                'fecha_cierre':       fc.isoformat() if fc else None,
                'calificacion_usuario':intentos['mejor_calificacion'],
                'completado_usuario':  intentos['aprobado'],
                'total_intentos':      intentos['total_intentos'],
                'ultimo_intento':      intentos['ultimo_intento'],
                'disponible':          disp,
            })

        total_mods  = len(modulos_data)
        mods_comp   = sum(1 for m in modulos_data if m['completado_usuario'])
        porcentaje  = round(mods_comp/total_mods*100, 1) if total_mods else 0
        total_min   = sum(m.get('duracion_minutos',0) or 0 for m in modulos_data)
        dur_horas   = round(total_min/60,1) if total_min else curso.get('duracion_horas',0)

        curso_data = {
            **{k: curso[k] for k in curso},
            'duracion_horas':    dur_horas,
            'total_modulos':     total_mods,
            'total_estudiantes': len(estudiantes_raw),
            'total_minutos':     total_min,
            'es_gratuito':       curso['precio'] == 0,
            'rating':            curso['rating_promedio'],
            'modulos':  modulos_data,
            'quizzes':  quizzes_data,
        }

        return jsonify({
            'success':  True,
            'curso':    curso_data,
            'progreso': {'porcentaje': porcentaje,'modulos_completados': mods_comp,'total_modulos': total_mods},
            'inscripcion': {
                'inscrito':       inscripcion is not None,
                'completado':     inscripcion.get('completado') if inscripcion else False,
                'progreso':       float(inscripcion.get('progreso',0) or 0) if inscripcion else 0,
                'es_instructor':  inscripcion.get('es_instructor',False) if inscripcion else False,
            },
        }), 200

    except Exception as e:
        print(f"❌ get_contenido_curso_completo: {e}")
        traceback.print_exc()
        db.session.rollback()
        return jsonify({'success':False,'error':'Error interno'}), 500


# ── 2. PROGRESO ────────────────────────────────────────────────────
@curso_template_bp.route('/cursos/<int:curso_id>/progreso', methods=['GET'])
@jwt_required()
def get_progreso_curso(curso_id):
    try:
        reset_session()
        usuario_id = get_current_user_id()
        if not usuario_id:
            return jsonify({'success':False,'error':'No autenticado'}), 401
        ins = verificar_inscripcion(curso_id, usuario_id)
        if not ins:
            return jsonify({'success':False,'error':'No inscrito','inscrito':False}), 403
        modulos = obtener_modulos_curso(curso_id)
        prog    = obtener_progreso_modulos(usuario_id, curso_id)
        tot     = len(modulos)
        comp    = sum(1 for m in modulos if m['id'] in prog and prog[m['id']]['completado'])
        pct     = round(comp/tot*100,1) if tot else 0
        return jsonify({'success':True,'progreso':{'porcentaje':pct,'modulos_completados':comp,'total_modulos':tot}}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success':False,'error':'Error al cargar progreso'}), 500


# ── 3. ESTUDIANTES ─────────────────────────────────────────────────
@curso_template_bp.route('/cursos/<int:curso_id>/estudiantes', methods=['GET'])
@jwt_required()
def get_estudiantes_curso(curso_id):
    try:
        reset_session()
        usuario_id = get_current_user_id()
        if not usuario_id:
            return jsonify({'success':False,'error':'No autenticado'}), 401
        ins = verificar_inscripcion(curso_id, usuario_id)
        if not ins:
            return jsonify({'success':False,'error':'No inscrito'}), 403
        est = obtener_estudiantes_curso(curso_id)
        return jsonify({'success':True,'estudiantes':est,'total':len(est)}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success':False,'error':'Error'}), 500


# ── 4. TAREAS ──────────────────────────────────────────────────────
@curso_template_bp.route('/cursos/<int:curso_id>/tareas', methods=['GET'])
@jwt_required()
def get_tareas_curso(curso_id):
    try:
        reset_session()
        usuario_id = get_current_user_id()
        if not usuario_id:
            return jsonify({'success':False,'error':'No autenticado'}), 401
        ins = verificar_inscripcion(curso_id, usuario_id)
        if not ins:
            return jsonify({'success':False,'error':'No inscrito'}), 403
        modulos  = obtener_modulos_curso(curso_id)
        entregas = obtener_entregas_usuario(usuario_id)
        tareas   = []
        for m in modulos:
            for t in obtener_tareas_modulo(m['id']):
                tid     = t['id']
                entrega = entregas.get(tid)
                fl      = t.get('fecha_limite')
                vencida = bool(fl and isinstance(fl,datetime) and fl<datetime.now() and not entrega)
                tareas.append({
                    'id': tid,'modulo_id': m['id'],'titulo': t['titulo'],
                    'descripcion': t['descripcion'],'tipo': t['tipo'],
                    'puntos_maximos': t['puntos_maximos'],
                    'fecha_limite': fl.isoformat() if fl else None,
                    'modulo_titulo': m['titulo'],'modulo_orden': m['orden'],
                    'entregada_usuario':    entrega is not None,
                    'archivo_url':          entrega['archivo_url'] if entrega else None,
                    'calificacion_usuario': entrega['calificacion'] if entrega else 0,
                    'comentario_instructor':entrega['comentario_profesor'] if entrega else None,
                    'estado': entrega['estado'] if entrega else 'pendiente',
                    'vencida': vencida,
                })
        return jsonify({'success':True,'tareas':tareas,'total':len(tareas)}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success':False,'error':'Error'}), 500


# ── 5. QUIZZES ─────────────────────────────────────────────────────
@curso_template_bp.route('/cursos/<int:curso_id>/quizzes', methods=['GET'])
@jwt_required()
def get_quizzes_curso(curso_id):
    try:
        reset_session()
        usuario_id = get_current_user_id()
        if not usuario_id:
            return jsonify({'success':False,'error':'No autenticado'}), 401
        ins = verificar_inscripcion(curso_id, usuario_id)
        if not ins:
            return jsonify({'success':False,'error':'No inscrito'}), 403
        quizzes = obtener_quizzes_curso(curso_id)
        ahora   = datetime.now()
        for q in quizzes:
            intentos = obtener_intentos_quiz(usuario_id, q['id'])
            q['calificacion_usuario'] = intentos['mejor_calificacion']
            q['completado_usuario']   = intentos['aprobado']
            q['total_intentos']       = intentos['total_intentos']
            fa = q.get('fecha_apertura')
            fc = q.get('fecha_cierre')
            disp = True
            if fa and isinstance(fa,datetime) and ahora < fa: disp = False
            if fc and isinstance(fc,datetime) and disp and ahora > fc: disp = False
            q['disponible'] = disp
        return jsonify({'success':True,'quizzes':quizzes,'total':len(quizzes)}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success':False,'error':'Error'}), 500


# ── 6. RECURSOS ────────────────────────────────────────────────────
@curso_template_bp.route('/cursos/<int:curso_id>/recursos', methods=['GET'])
@jwt_required()
def get_recursos_curso(curso_id):
    try:
        reset_session()
        usuario_id = get_current_user_id()
        if not usuario_id:
            return jsonify({'success':False,'error':'No autenticado'}), 401
        modulos  = obtener_modulos_curso(curso_id)
        recursos = []
        for m in modulos:
            for r in obtener_recursos_modulo(m['id']):
                r['modulo_titulo'] = m['titulo']
                r['modulo_orden']  = m['orden']
                recursos.append(r)
        return jsonify({'success':True,'recursos':recursos,'total':len(recursos)}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success':False,'error':'Error'}), 500


# ── 7. COMPLETAR MÓDULO ────────────────────────────────────────────
@curso_template_bp.route('/modulo/<int:modulo_id>/completar', methods=['POST'])
@jwt_required()
def completar_modulo(modulo_id):
    try:
        reset_session()
        usuario_id = get_current_user_id()
        if not usuario_id:
            return jsonify({'success':False,'error':'No autenticado'}), 401
        res = db.session.execute(text("SELECT curso_id FROM modulos WHERE id=:mid"), {'mid':modulo_id})
        row = res.fetchone()
        if not row:
            return jsonify({'success':False,'error':'Módulo no encontrado'}), 404
        curso_id = row[0]
        ins = verificar_inscripcion(curso_id, usuario_id)
        if not ins:
            return jsonify({'success':False,'error':'No inscrito'}), 403
        ok = crear_modulo_completado(usuario_id, modulo_id, curso_id)
        if not ok:
            return jsonify({'success':False,'error':'No se pudo completar'}), 500
        modulos = obtener_modulos_curso(curso_id)
        prog    = obtener_progreso_modulos(usuario_id, curso_id)
        tot     = len(modulos)
        comp    = sum(1 for m in modulos if m['id'] in prog and prog[m['id']]['completado'])
        pct     = round(comp/tot*100,1) if tot else 0
        if ins.get('tabla') == 'inscripcion':
            reset_session()
            db.session.execute(
                text("UPDATE inscripcion SET progreso=:p WHERE usuario_id=:uid AND curso_id=:cid"),
                {'p': pct,'uid': usuario_id,'cid': curso_id}
            )
            db.session.commit()
        return jsonify({'success':True,'message':'¡Módulo completado!','progreso':pct}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success':False,'error':'Error'}), 500


# ── 8. ENTREGAR TAREA (URL) ────────────────────────────────────────
@curso_template_bp.route('/tarea/<int:tarea_id>/entregar', methods=['POST'])
@jwt_required()
def entregar_tarea(tarea_id):
    try:
        reset_session()
        usuario_id = get_current_user_id()
        if not usuario_id:
            return jsonify({'success':False,'error':'No autenticado'}), 401
        data       = request.get_json() or {}
        archivo_url = data.get('archivo_url','')
        if not archivo_url.startswith(('http://','https://')):
            return jsonify({'success':False,'error':'URL inválida'}), 400
        ok, msg = guardar_entrega(usuario_id, tarea_id, archivo_url, data.get('comentario',''))
        if not ok:
            return jsonify({'success':False,'error':msg}), 400
        return jsonify({'success':True,'message':msg}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success':False,'error':'Error'}), 500


# ── 9. ENTREGAR TAREA (ARCHIVO) ────────────────────────────────────
@curso_template_bp.route('/tarea/<int:tarea_id>/entregar-archivo', methods=['POST'])
@jwt_required()
def entregar_tarea_archivo(tarea_id):
    try:
        usuario_id = get_current_user_id()
        if not usuario_id:
            return jsonify({'success':False,'error':'No autenticado'}), 401
        if 'archivo' not in request.files:
            return jsonify({'success':False,'error':'Sin archivo'}), 400
        archivo   = request.files['archivo']
        comentario= request.form.get('comentario','')
        if not archivo.filename:
            return jsonify({'success':False,'error':'Nombre vacío'}), 400
        if not allowed_file(archivo.filename):
            return jsonify({'success':False,'error':'Tipo no permitido'}), 400
        archivo.seek(0, os.SEEK_END)
        size = archivo.tell()
        archivo.seek(0)
        if size > MAX_FILE_SIZE:
            return jsonify({'success':False,'error':'Archivo mayor a 50MB'}), 400
        orig = secure_filename(archivo.filename)
        ext  = orig.rsplit('.',1)[1].lower() if '.' in orig else ''
        uname = f"{uuid.uuid4().hex}_{int(time.time())}.{ext}"
        path  = os.path.join(UPLOAD_FOLDER, uname)
        archivo.save(path)
        url = f"/api/curso/uploads/tareas/{uname}"
        ok, msg = guardar_entrega(usuario_id, tarea_id, url, comentario)
        if not ok:
            if os.path.exists(path): os.remove(path)
            return jsonify({'success':False,'error':msg}), 400
        return jsonify({'success':True,'message':'Archivo subido','archivo_url':url,'nombre_archivo':orig}), 200
    except Exception as e:
        print(f"❌ entregar_tarea_archivo: {e}")
        traceback.print_exc()
        return jsonify({'success':False,'error':'Error al subir'}), 500


# ── 10. SERVIR ARCHIVOS ────────────────────────────────────────────
@curso_template_bp.route('/uploads/tareas/<path:filename>', methods=['GET'])
def serve_tarea_file(filename):
    try:
        return send_file(os.path.join(UPLOAD_FOLDER, filename))
    except Exception:
        return jsonify({'success':False,'error':'Archivo no encontrado'}), 404


# ── 11. INFO USUARIO ───────────────────────────────────────────────
@curso_template_bp.route('/auth/me', methods=['GET'])
@jwt_required()
def get_usuario_info():
    try:
        reset_session()
        usuario_id = get_current_user_id()
        if not usuario_id:
            return jsonify({'success':False,'error':'No autenticado'}), 401
        res = db.session.execute(
            text("SELECT id,nombre,email,username,rol,avatar_url,telefono,fecha_registro,activo FROM usuario WHERE id=:uid"),
            {'uid': usuario_id}
        )
        u = res.fetchone()
        if u:
            return jsonify({'success':True,'usuario':{
                'id':       safe_int_convert(u[0]),
                'nombre':   u[1] or 'Usuario',
                'email':    u[2] or '',
                'username': u[3] or '',
                'rol':      u[4] or 'estudiante',
            }}), 200
        return jsonify({'success':True,'usuario':{'id':usuario_id,'nombre':'Usuario','rol':'estudiante'}}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success':False,'error':'Error'}), 500


# ── 12. TEST ───────────────────────────────────────────────────────
@curso_template_bp.route('/test/<int:curso_id>', methods=['GET'])
def test_curso(curso_id):
    reset_session()
    curso, tabla = obtener_curso_por_id(curso_id)
    if curso:
        return jsonify({'success':True,'curso':{'id':curso['id'],'nombre':curso['nombre'],'tabla':tabla}}), 200
    return jsonify({'success':False,'error':'No encontrado'}), 404


# ── 13. INSCRIBIRSE ────────────────────────────────────────────────
@curso_template_bp.route('/cursos/<int:curso_id>/inscribirse', methods=['POST'])
@jwt_required()
def inscribirse_curso(curso_id):
    try:
        reset_session()
        usuario_id = get_current_user_id()
        if not usuario_id:
            return jsonify({'success':False,'error':'No autenticado'}), 401
        if verificar_inscripcion(curso_id, usuario_id):
            return jsonify({'success':False,'error':'Ya estás inscrito'}), 400
        curso, _ = obtener_curso_por_id(curso_id)
        if not curso:
            return jsonify({'success':False,'error':'Curso no disponible'}), 404
        ahora = datetime.now()
        db.session.execute(
            text("INSERT INTO inscripcion(usuario_id,curso_id,progreso,completado,fecha_inscripcion) VALUES(:uid,:cid,0,false,:f)"),
            {'uid':usuario_id,'cid':curso_id,'f':ahora}
        )
        db.session.commit()
        return jsonify({'success':True,'message':'¡Inscripción exitosa!','curso_nombre':curso['nombre']}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'success':False,'error':'Error al inscribirse'}), 500


# ── 14. INFO PÚBLICA DEL CURSO ─────────────────────────────────────
@curso_template_bp.route('/cursos/<int:curso_id>/info', methods=['GET'])
def get_info_curso(curso_id):
    reset_session()
    curso, _ = obtener_curso_por_id(curso_id)
    if not curso:
        return jsonify({'success':False,'error':'No encontrado'}), 404
    modulos = obtener_modulos_curso(curso_id)
    tot_min = sum(m.get('duracion_minutos',0) or 0 for m in modulos)
    dur     = round(tot_min/60,1) if tot_min else curso.get('duracion_horas',0)
    try:
        res = db.session.execute(text("SELECT COUNT(*) FROM inscripcion WHERE curso_id=:cid"),{'cid':curso_id})
        total_est = res.scalar() or 0
    except Exception:
        db.session.rollback()
        total_est = 0
    return jsonify({'success':True,'curso':{**{k:curso[k] for k in curso},'duracion_horas':dur,'total_modulos':len(modulos),'total_estudiantes':total_est}}), 200


# ── 15. PREGUNTAS DE QUIZ ──────────────────────────────────────────
@curso_template_bp.route('/quiz/<int:quiz_id>/preguntas', methods=['GET'])
@jwt_required()
def get_preguntas_quiz(quiz_id):
    try:
        reset_session()
        usuario_id = get_current_user_id()
        if not usuario_id:
            return jsonify({'success':False,'error':'No autenticado'}), 401
        res = db.session.execute(
            text("SELECT id,curso_id,titulo,tiempo_limite,intentos_permitidos,calificacion_minima,instrucciones,descripcion FROM quizzes WHERE id=:qid AND (activo=true OR activo IS NULL)"),
            {'qid':quiz_id}
        )
        quiz = res.fetchone()
        if not quiz:
            return jsonify({'success':False,'error':'Quiz no encontrado'}), 404
        ins = verificar_inscripcion(quiz[1], usuario_id)
        if not ins:
            return jsonify({'success':False,'error':'No inscrito'}), 403
        reset_session()
        res2 = db.session.execute(text("""
            SELECT p.id,p.texto,p.tipo,p.puntuacion,p.activa,p.orden,p.descripcion,p.retroalimentacion,
                   COALESCE(json_agg(json_build_object('id',o.id,'texto',o.texto,'es_correcta',o.es_correcta,'orden',o.orden)
                   ORDER BY o.orden,o.id) FILTER (WHERE o.id IS NOT NULL),'[]'::json) AS opciones
            FROM preguntas_quiz p
            LEFT JOIN opciones_pregunta o ON p.id=o.pregunta_id
            WHERE p.quiz_id=:qid AND (p.activa=true OR p.activa IS NULL)
            GROUP BY p.id,p.texto,p.tipo,p.puntuacion,p.activa,p.orden,p.descripcion,p.retroalimentacion
            ORDER BY p.orden,p.id
        """), {'qid':quiz_id})
        preguntas = [{'id':r[0],'texto':r[1],'tipo':r[2] or 'opcion_unica','puntuacion':float(r[3] or 1),
                      'activa':r[4],'orden':r[5] or 0,'descripcion':r[6],'retroalimentacion':r[7],'opciones':r[8] or []}
                     for r in res2.fetchall()]
        pts_total = sum(p['puntuacion'] for p in preguntas)
        return jsonify({'success':True,'quiz':{'id':quiz[0],'titulo':quiz[2],'tiempo_limite':quiz[3],
                        'intentos_permitidos':quiz[4],'calificacion_minima':float(quiz[5] or 60),
                        'instrucciones':quiz[6],'descripcion':quiz[7]},
                        'preguntas':preguntas,'total_preguntas':len(preguntas),'puntuacion_total':pts_total}), 200
    except Exception as e:
        print(f"❌ get_preguntas_quiz: {e}")
        traceback.print_exc()
        db.session.rollback()
        return jsonify({'success':False,'error':'Error al cargar quiz'}), 500


# ── 16. ENVIAR QUIZ ────────────────────────────────────────────────
@curso_template_bp.route('/quiz/<int:quiz_id>/enviar', methods=['POST'])
@jwt_required()
def enviar_quiz(quiz_id):
    try:
        usuario_id = get_current_user_id()
        if not usuario_id:
            return jsonify({'success':False,'error':'No autenticado'}), 401
        data       = request.get_json() or {}
        respuestas = data.get('respuestas', {})
        reset_session()
        res  = db.session.execute(
            text("SELECT id,curso_id,titulo,intentos_permitidos,calificacion_minima FROM quizzes WHERE id=:qid"),
            {'qid':quiz_id}
        )
        quiz = res.fetchone()
        if not quiz:
            return jsonify({'success':False,'error':'Quiz no encontrado'}), 404
        curso_id  = quiz[1]
        max_int   = quiz[3] or 1
        cal_min   = float(quiz[4] or 60)
        ins       = verificar_inscripcion(curso_id, usuario_id)
        if not ins:
            return jsonify({'success':False,'error':'No inscrito'}), 403
        reset_session()
        count = db.session.execute(
            text("SELECT COUNT(*) FROM intentos_quiz WHERE usuario_id=:uid AND quiz_id=:qid"),
            {'uid':usuario_id,'qid':quiz_id}
        ).scalar() or 0
        if count >= max_int:
            return jsonify({'success':False,'error':f'Límite de {max_int} intentos alcanzado'}), 400
        reset_session()
        res2 = db.session.execute(text("""
            SELECT p.id,p.texto,p.tipo,p.puntuacion,
                   json_agg(json_build_object('id',o.id,'texto',o.texto,'es_correcta',o.es_correcta)
                   ORDER BY o.orden,o.id) FILTER (WHERE o.id IS NOT NULL) AS opciones
            FROM preguntas_quiz p
            LEFT JOIN opciones_pregunta o ON p.id=o.pregunta_id
            WHERE p.quiz_id=:qid AND (p.activa=true OR p.activa IS NULL)
            GROUP BY p.id,p.texto,p.tipo,p.puntuacion
            ORDER BY p.orden,p.id
        """), {'qid':quiz_id})
        preguntas = []
        for r in res2.fetchall():
            opciones = []
            if r[4] and r[4] != '[null]':
                try:    opciones = json.loads(r[4]) if isinstance(r[4],str) else r[4]
                except: opciones = []
            preguntas.append({'id':r[0],'texto':r[1],'tipo':r[2] or 'opcion_unica','puntuacion':float(r[3] or 1),'opciones':opciones})
        resultado    = calcular_puntuacion_quiz(preguntas, respuestas)
        aprobado     = resultado['calificacion'] >= cal_min
        num_intento  = count + 1
        ok, msg      = guardar_intento_quiz(usuario_id, quiz_id, respuestas,
                                             resultado['puntuacion_obtenida'], resultado['puntuacion_total'],
                                             resultado['calificacion'], aprobado, resultado['detalles'])
        if not ok:
            return jsonify({'success':False,'error':msg}), 500
        return jsonify({
            'success':True,'message':'¡Quiz enviado!',
            'quiz_id':           quiz_id,
            'calificacion':      resultado['calificacion'],
            'puntuacion_obtenida':resultado['puntuacion_obtenida'],
            'puntuacion_total':  resultado['puntuacion_total'],
            'aprobado':          aprobado,
            'calificacion_minima':cal_min,
            'detalles':          resultado['detalles'],
            'intento_numero':    num_intento,
            'intentos_restantes':max_int - num_intento,
        }), 200
    except Exception as e:
        db.session.rollback()
        print(f"❌ enviar_quiz: {e}")
        traceback.print_exc()
        return jsonify({'success':False,'error':'Error al enviar quiz'}), 500


# ══════════════════════════════════════════════════════════════════════
# ENDPOINT PÚBLICO – PREVIEW DEL CURSO (sin JWT)
# GET /api/curso/cursos/<id>/preview
# ══════════════════════════════════════════════════════════════════════
@curso_template_bp.route('/cursos/<int:curso_id>/preview', methods=['GET'])
def get_curso_preview(curso_id):
    """
    Endpoint público para curso_detalle.html.
    Devuelve info del curso + lista de módulos.
    Módulo 1 → video_url real.  Módulos 2+ → video_url vacía (bloqueados).
    """
    try:
        reset_session()
        curso, _ = obtener_curso_por_id(curso_id)
        if not curso:
            return jsonify({'success':False,'error':'Curso no encontrado'}), 404

        modulos_raw   = obtener_modulos_curso(curso_id)
        total_modulos = len(modulos_raw)
        total_min     = sum(safe_int_convert(m.get('duracion_minutos', 30)) for m in modulos_raw)
        duracion_horas= round(total_min/60,1) if total_min else safe_int_convert(curso.get('duracion_horas'))

        total_estudiantes = 0
        try:
            res = db.session.execute(
                text("SELECT COUNT(*) FROM inscripcion WHERE curso_id=:cid"),
                {'cid': curso_id}
            )
            total_estudiantes = res.scalar() or 0
        except Exception:
            db.session.rollback()

        modulos_preview = []
        for idx, m in enumerate(modulos_raw):
            es_primero = (idx == 0)
            modulos_preview.append({
                'id':              m['id'],
                'orden':           m['orden'],
                'nombre':          m['titulo'],
                'descripcion':     m['descripcion'],
                'duracion':        f"{m['duracion_minutos']} min" if m['duracion_minutos'] else '—',
                'duracion_minutos':m['duracion_minutos'],
                'tipo_contenido':  m['tipo_contenido'],
                # Solo primer módulo expone su video_url
                'video_url':       (m['video_url'] or m['contenido_url'] or '') if es_primero else '',
                'es_primer_modulo':es_primero,
                'desbloqueado':    es_primero,
            })

        return jsonify({
            'success': True,
            'curso': {
                'id':                   curso['id'],
                'nombre':               curso['nombre'],
                'descripcion':          curso['descripcion'],
                'instructor':           curso['instructor'],
                'nivel':                curso['nivel'],
                'modalidad':            curso['modalidad'],
                'duracion_horas':       duracion_horas,
                'precio':               safe_float_convert(curso['precio']),
                'es_gratis':            safe_float_convert(curso['precio']) == 0,
                'imagen_url':           curso['imagen_url'],
                'rating_promedio':      safe_float_convert(curso['rating_promedio']),
                'total_calificaciones': safe_int_convert(curso['total_calificaciones']),
                'total_estudiantes':    total_estudiantes,
                'total_modulos':        total_modulos,
                'clases_totales':       total_modulos,
                'fecha_publicacion':    curso['fecha_creacion'].isoformat() if curso.get('fecha_creacion') else None,
            },
            'modulos':       modulos_preview,
            'total_modulos': total_modulos,
        }), 200

    except Exception as e:
        print(f"❌ get_curso_preview: {e}")
        traceback.print_exc()
        db.session.rollback()
        return jsonify({'success':False,'error':'Error interno'}), 500


# ══════════════════════════════════════════════════════════════════════
# ENDPOINT PRIVADO – MÓDULOS CON AUTH (JWT requerido)
# GET /api/curso/cursos/<id>/modulos-auth
# ══════════════════════════════════════════════════════════════════════
@curso_template_bp.route('/cursos/<int:curso_id>/modulos-auth', methods=['GET'])
@jwt_required()
def get_modulos_con_auth(curso_id):
    """
    Devuelve módulos con estado real de desbloqueo según suscripción.
    Usado por curso_detalle.html cuando el usuario tiene sesión activa.
    """
    try:
        reset_session()
        usuario_id = get_current_user_id()
        if not usuario_id:
            return jsonify({'success':False,'error':'No autenticado'}), 401

        # Verificar suscripción activa
        usuario_suscrito = False
        try:
            res = db.session.execute(
                text("SELECT fecha_expiracion, tipo_suscripcion FROM usuario WHERE id=:uid"),
                {'uid': usuario_id}
            )
            row = res.fetchone()
            if row and row[0]:
                usuario_suscrito = row[0] > datetime.utcnow()
        except Exception:
            db.session.rollback()

        ins      = verificar_inscripcion(curso_id, usuario_id)
        inscrito = ins is not None

        modulos_raw  = obtener_modulos_curso(curso_id)
        prog         = obtener_progreso_modulos(usuario_id, curso_id) if inscrito else {}

        modulos_out = []
        for idx, m in enumerate(modulos_raw):
            es_primero   = (idx == 0)
            desbloqueado = es_primero or usuario_suscrito or safe_bool_convert(m.get('es_gratuito'))
            completado   = prog.get(m['id'], {}).get('completado', False)
            modulos_out.append({
                'id':              m['id'],
                'orden':           m['orden'],
                'nombre':          m['titulo'],
                'descripcion':     m['descripcion'],
                'duracion':        f"{m['duracion_minutos']} min" if m['duracion_minutos'] else '—',
                'duracion_minutos':m['duracion_minutos'],
                'tipo_contenido':  m['tipo_contenido'],
                'video_url':       (m['video_url'] or m['contenido_url'] or '') if desbloqueado else '',
                'es_primer_modulo':es_primero,
                'desbloqueado':    desbloqueado,
                'completado':      completado,
            })

        return jsonify({
            'success':            True,
            'modulos':            modulos_out,
            'usuario_suscrito':   usuario_suscrito,
            'usuario_autenticado':True,
            'inscrito_en_curso':  inscrito,
        }), 200

    except Exception as e:
        print(f"❌ get_modulos_con_auth: {e}")
        traceback.print_exc()
        db.session.rollback()
        return jsonify({'success':False,'error':'Error interno'}), 500